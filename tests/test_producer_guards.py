"""Exercise the adapted scripts with synthetic generator and transport responses."""
import ast
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from experiment.run import generation_check as guard, initialize, stage_guards
from scripts import initialize_android_run


REPO = Path(__file__).resolve().parents[1]


class GeneratedInputs(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base = Path(t.name).resolve()

    def fixture(self, folder):
        source = folder / 'generated' / guard.JAVA
        source.parent.mkdir(parents=True)
        source.write_bytes(b'class ContractModel {}')
        status = folder / 'codegen-status.json'
        status.write_text(json.dumps(dict(files=[str(source)], success=True)))
        return source, status

    def test_generator_requires_actual_nonempty_unique_source(self):
        for case in ('missing', 'empty', 'metadata-only', 'duplicate', 'redirect', 'success'):
            with self.subTest(case=case):
                folder = self.base / case
                source, status = self.fixture(folder)
                status.unlink()
                files = [str(source)]
                if case == 'missing':
                    source.unlink()
                elif case == 'empty':
                    source.write_bytes(b'  \n')
                elif case == 'metadata-only':
                    files = ['build.gradle']
                elif case == 'duplicate':
                    files *= 2
                elif case == 'redirect':
                    target = source.rename(folder / 'other.java')
                    source.symlink_to(target)
                if case == 'success':
                    guard.save_generation(folder / 'generated', status, files, 'text')
                else:
                    with self.assertRaises(SystemExit):
                        guard.save_generation(folder / 'generated', status, files, 'text')
                saved = json.loads(status.read_bytes())
                self.assertEqual(saved['diagnostics'], 'text')
                self.assertIs(saved['success'], case == 'success')

    def test_parent_rechecks_process_and_status_before_hashing(self):
        for case in ('exit', 'timeout', 'no-report', 'bad-report', 'false', 'wrong-type', 'missing'):
            with self.subTest(case=case):
                folder = self.base / case
                source, status = self.fixture(folder)
                process = Mock(return_value=SimpleNamespace(returncode=int(case == 'exit')))
                if case == 'timeout':
                    process.side_effect = subprocess.TimeoutExpired(['generator'], 1)
                elif case == 'no-report':
                    status.unlink()
                elif case == 'bad-report':
                    status.write_bytes(b'{')
                elif case in ('false', 'wrong-type'):
                    status.write_text(json.dumps(dict(files=[str(source)], success=False if case == 'false' else 1)))
                elif case == 'missing':
                    source.unlink()
                row = {}
                guard.generate(row, folder, self.base, 'python', process)
                self.assertEqual(row['generation_status'], 'FAIL')
                self.assertEqual(row['earliest_failing_stage'], 'generation')
                self.assertNotIn('source_sha256', row)

    def test_absent_or_unreached_sources_never_compare_equal(self):
        for paired in (False, True):
            rows = [dict(preservation_check={}, generation_status='FAIL', structural_status=status)
                    for status in ('PASS', 'FAIL')]
            save = Mock()
            with self.assertRaises(SystemExit):
                guard.finish_generation(rows, self.base / 'static-results.json', save, paired=paired)
            save.assert_called_once()
            for row in rows:
                same = (row['generated_source_equal_original'] if paired
                        else row['preservation_check']['generated_source_equal'])
                self.assertIsNone(same)
            if not paired:
                self.assertEqual(rows[1]['generation_status'], 'NOT_REACHED')

    def test_restarted_build_rejects_omissions_duplicates_and_drift(self):
        for phase, conditions in guard.CONDITIONS.items():
            variants = self.base / phase / 'variants'
            rows = []
            for variant in conditions:
                source, _ = self.fixture(variants / variant)
                rows.append(dict(variant=variant, generation_status='PASS',
                                 source_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
            guard.require_build_inputs(rows, variants)
            for bad in (rows[:1], rows[:-1] + rows[:1], list(reversed(rows))):
                with self.assertRaisesRegex(ValueError, 'prepared variants'):
                    guard.require_build_inputs(bad, variants)
            source.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Unverified generation'):
                guard.require_build_inputs(rows, variants)


class ProducerStaging(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name).resolve() / "O'Neil with spaces"
        self.android = self.root / 'android'
        self.p2 = self.root / 'round/P2'
        initialize.stage_sources(REPO, self.root)
        initialize_android_run.initialize(REPO, self.android)
        (self.root / 'provenance').mkdir()
        initialize.adapt_sources(self.root)

    def test_literal_paths_and_sorted_wrapper_classpaths(self):
        for folder in (self.android, self.p2):
            common = runpy.run_path(str(folder / 'scripts/common.py'))
            self.assertEqual(common['HAND'], self.root / 'hand')
        for name, value in [('round/P2/scripts/prepare.py', self.root / 'corpus/scripts'),
                            ('android/scripts/prepare_e1.py', self.root / 'corpus'),
                            ('round/P2/scripts/build.py', self.android)]:
            tree = ast.parse((self.root / name).read_text())
            self.assertIn(str(value), [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)])
        for path in [self.android / 'scripts/build_android.py', self.p2 / 'scripts/build.py']:
            tree = ast.parse(path.read_text())
            calls = [ast.unparse(n) for n in ast.walk(tree)
                     if isinstance(n, ast.Call) and ast.unparse(n.func) == 'sorted']
            self.assertTrue(any('extra-jars' in c or 'extra.glob' in c for c in calls))
            self.assertIn('require_build_inputs(rows,', path.read_text())
        self.assertNotIn('shutil.copyfile(', (self.android / 'scripts/prepare_e1.py').read_text())

    def test_invalid_classpath_root_fails_before_staging(self):
        for suffix in ('a:b', 'a\nb'):
            bad = self.root / suffix
            with self.assertRaisesRegex(ValueError, 'classpath'):
                initialize.initialize(bad, self.root, self.root)
            self.assertFalse(bad.exists())

    def test_changed_adapter_anchor_stops_staging(self):
        with self.assertRaisesRegex(ValueError, 'producer anchor'):
            stage_guards.adapt('codegen_one.py', 'different upstream script')

    def test_staged_generator_exits_nonzero_and_preserves_empty_report(self):
        generator = SimpleNamespace(generate=lambda *args: SimpleNamespace(files=[]),
                                    get_error_message=lambda: 'empty response')
        api = SimpleNamespace(AndroidJavaGenerator=lambda destination: generator)
        package = SimpleNamespace(_pywrap_codegen=api)
        model = self.root / 'placeholder'
        model.write_bytes(b'')
        for folder in (self.android, self.p2):
            script = folder / 'scripts/codegen_one.py'
            status = folder / 'codegen-status.json'
            with patch.dict(sys.modules, {'tensorflow_lite_support.codegen.python': package,
                                          'generation_check': guard}), \
                    patch.object(sys, 'argv', [str(script), str(model), str(folder / 'generated'), str(status)]), \
                    self.assertRaises(SystemExit) as stopped:
                runpy.run_path(str(script), run_name='__main__')
            self.assertTrue(stopped.exception.code)
            report = json.loads(status.read_bytes())
            self.assertIs(report['success'], False)
            self.assertEqual(report['diagnostics'], 'empty response')

    def test_collector_stops_before_using_files_after_failed_cleanup(self):
        from experiment.run import adb_completion
        for folder, name in ((self.android, 'run_android.py'), (self.p2, 'run.py')):
            phase = self.android / 'E1' if folder == self.android else self.p2
            phase.mkdir(exist_ok=True)
            row = dict(variant='original', consumer='wrapper', package='org.example.contract.consumer',
                       stages={}, package_status='PASS')
            for target in ('static-results.json', 'build-results.json'):
                (phase / target).write_text(json.dumps([row]))
            run = Mock(side_effect=[SimpleNamespace(returncode=0, stdout=b'Success\n', stderr=b''),
                                    SimpleNamespace(returncode=1, stdout=b'', stderr=b'')])
            save = Mock()
            modules = {'common': SimpleNamespace(ROOT=folder, run=run, save=save, sha=None),
                       'adb_completion': adb_completion}
            script = folder / 'scripts' / name
            with patch.dict(sys.modules, modules), patch('builtins.print'), \
                    patch.object(sys, 'argv', [str(script), '--experiment', 'E1', '--run', 'primary']):
                if folder == self.p2:
                    with self.assertRaisesRegex(SystemExit, 'Incomplete P2'):
                        runpy.run_path(str(script))
                else:
                    runpy.run_path(str(script))
            self.assertEqual(run.call_count, 2)
            record = save.call_args.args[1][0]
            self.assertEqual(record['earliest_failing_stage'], 'clear_previous_evidence')
            self.assertNotIn('observed', record)
