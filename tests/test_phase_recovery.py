"""Synthetic collector and interruption tests. No Android or inference."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiment.run import resume_android_phase as resume, stage

SCRIPT = Path(__file__).resolve().parents[1] / 'work/rebuild-20261215/invocations.py'
SPEC = importlib.util.spec_from_file_location('invocations', SCRIPT)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


class PhaseRecovery(unittest.TestCase):
    def prepare(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.executions = self.root / 'android/E1/executions'
        self.executions.mkdir(parents=True)
        self.view = self.executions / 'primary'
        self.static = dict(variant='original', experiment_id='E1', variant_sha256='fixed')
        (self.executions.parent / 'static-results.json').write_text(json.dumps([self.static]))
        script = self.root / 'android/scripts/run_android.py'
        script.parent.mkdir()
        script.touch()
        (self.root / 'PROTOCOL.md').touch()
        self.calls = []
        self.args = ['python3', str(Path(resume.__file__)), '--root', str(self.root),
                     '--experiment', 'E1', '--run', 'primary']

    def collector(self, command, **kwargs):
        run = command[command.index('--run') + 1]
        self.calls.append(run)
        original = self.executions / run / 'original'
        (original / 'device').mkdir(parents=True)
        observation = dict(variant='original', model_loading_status='FAIL')
        (original / 'device/result.json').write_text(json.dumps(observation))
        row = dict(self.static, execution_run=run, observed=observation, instrumentation_exit_code=0,
                   artifact_paths=dict(execution=f'E1/executions/{run}/original'))
        (original.parent / 'results.json').write_text(json.dumps([row]))
        return subprocess.CompletedProcess(command, 0)

    def invoke(self):
        with patch.object(sys, 'argv', self.args[1:]), patch.object(resume.subprocess, 'run', self.collector), \
                patch('builtins.print'):
            resume.main()

    def test_interrupt_before_and_after_every_promotion_step(self):
        for method, owner, calls in [('copytree', resume.shutil, 1), ('rename', Path, 1), ('replace', Path, 4)]:
            for step in range(1, calls + 1):
                for after in (True, False):
                    with self.subTest(method=method, step=step, after=after):
                        self.prepare()
                        action = getattr(owner, method)
                        count = 0

                        def interrupt(*args, **kwargs):
                            nonlocal count
                            count += 1
                            if count != step:
                                return action(*args, **kwargs)
                            if after:
                                action(*args, **kwargs)
                            raise InterruptedError('simulated interruption')

                        with patch.object(owner, method, interrupt), self.assertRaises(InterruptedError):
                            self.invoke()
                        previous = list(self.calls)
                        self.invoke()
                        self.assertEqual(len(self.calls), 1)
                        if previous:
                            self.assertEqual(self.calls, previous)
                        rows = json.loads((self.view / 'results.json').read_bytes())
                        self.assertEqual(rows, json.loads((self.executions / self.calls[0] /
                                                          'results.json').read_bytes()))
                        self.assertEqual(rows[0]['observed']['model_loading_status'], 'FAIL')
                        self.assertEqual(resume.hashes(self.view / 'original'),
                                         resume.hashes(self.executions / self.calls[0] / 'original'))

    def test_orphaned_device_or_wrong_identity_never_relaunches(self):
        for change in (None, {'execution_run': 'replay'}, {'experiment_id': 'E2'},
                       {'variant_sha256': 'other'}, {'artifact_paths': {}}, {'instrumentation_exit_code': False}):
            with self.subTest(change=change):
                self.prepare()
                with patch.object(resume.shutil, 'copytree', side_effect=InterruptedError), \
                        self.assertRaises(InterruptedError):
                    self.invoke()
                results = self.executions / self.calls[0] / 'results.json'
                if change is None:
                    results.unlink()
                else:
                    row, = json.loads(results.read_bytes())
                    results.write_text(json.dumps([{**row, **change}]))
                with self.assertRaises(ValueError):
                    self.invoke()
                self.assertEqual(len(self.calls), 1)

    def test_partial_copy_survives_but_is_never_selected(self):
        self.prepare()

        def interrupted_copy(source, target):
            target.mkdir()
            (target / 'incomplete').touch()
            raise InterruptedError

        with patch.object(resume.shutil, 'copytree', interrupted_copy), self.assertRaises(InterruptedError):
            self.invoke()
        self.invoke()
        partial = self.executions / 'primary-continuation-1-provenance/pending-original/incomplete'
        self.assertTrue(partial.is_file())
        self.assertFalse((self.view / 'original/incomplete').exists())
        self.assertEqual(len(self.calls), 1)
        (self.view / 'original/device/unexpected').touch()
        with self.assertRaisesRegex(ValueError, 'Conflicting analysis'):
            self.invoke()
        self.assertEqual(len(self.calls), 1)

    def test_competing_controller_cannot_open_an_attempt(self):
        self.prepare()
        collector = self.collector

        def concurrent(*args, **kwargs):
            with self.assertRaises(BlockingIOError):
                self.invoke()
            return collector(*args, **kwargs)

        with patch.object(self, 'collector', concurrent):
            self.invoke()
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(len(list(self.executions.glob('*-provenance'))), 1)

    def test_duplicate_complete_records_stop_before_selection(self):
        self.prepare()
        self.invoke()
        second = self.executions / 'primary-continuation-2-provenance'
        second.mkdir()
        first = self.executions / 'primary-continuation-1-provenance/continuation.json'
        (second / 'continuation.json').write_bytes(first.read_bytes())
        self.collector(['--run', 'primary-continuation-2-original'])
        with self.assertRaisesRegex(ValueError, 'Conflicting complete'):
            self.invoke()
        self.assertEqual(len(self.calls), 2)

    def test_prior_transport_gap_is_retried_under_a_new_name(self):
        self.prepare()
        with patch.object(resume.shutil, 'copytree', side_effect=InterruptedError), \
                self.assertRaises(InterruptedError):
            self.invoke()
        source = self.executions / self.calls[0]
        (source / 'original/device/result.json').unlink()
        (source / 'results.json').unlink()
        self.invoke()
        self.assertEqual(self.calls, ['primary-continuation-1-original', 'primary-continuation-2-original'])
        self.assertTrue(source.is_dir())

    def run_stage(self, label, process):
        args = [stage.__file__, '--root', str(self.root), '--label', label, '--', *self.args]
        with patch.object(sys, 'argv', args), patch.object(stage.subprocess, 'run', side_effect=process), \
                patch('builtins.print'):
            return stage.main()

    def run_controller(self, *args, **kwargs):
        self.invoke()
        return subprocess.CompletedProcess(args, 0)

    def interrupt_at_index(self, *, after):
        publish = resume.publish

        def interrupted(path, value):
            if path != self.view / 'results.json':
                return publish(path, value)
            if after:
                publish(path, value)
            raise KeyboardInterrupt

        def process(*args, **kwargs):
            with patch.object(resume, 'publish', interrupted):
                self.invoke()
        return process

    def test_retry_keeps_original_stage_window_and_refuses_overlap(self):
        self.prepare()
        with patch.object(resume.shutil, 'copytree', side_effect=KeyboardInterrupt):
            def first(*args, **kwargs):
                self.invoke()
            self.assertEqual(self.run_stage('e1-primary', first), 1)
        prior = self.root / 'stages/e1-primary/command.json'
        previous = prior.read_bytes()
        record = json.loads(previous)
        self.assertEqual(record['status'], 'INTERRUPTED')
        with self.assertRaises(ValueError):
            self.run_stage('e1-primary', first)
        with self.assertRaises(ValueError):
            self.run_stage('e1-primary-attempt3', first)

        self.assertEqual(self.run_stage('e1-primary-attempt2', self.run_controller), 0)
        self.assertEqual(prior.read_bytes(), previous)
        self.assertEqual(len(self.calls), 1)
        frozen = reader.timestamp(record['started_utc'])

        def verify():
            return reader.phase_records(self.root, self.root, 'E1', 'primary', ('original',), frozen)
        with patch.object(reader, 'check_unit', return_value=1) as check:
            self.assertEqual(verify(), {'original': 1})
            self.assertEqual(check.call_args.args[-1], reader.timestamp(record['completed_utc']))
        second = self.root / 'stages/e1-primary-attempt2/command.json'
        row = json.loads(second.read_bytes())
        for bad in ({'started_utc': '2020-01-01T00:00:00+00:00'}, {'exit_code': False},
                    {'command': self.args[:-1] + ['replay']}, {'status': 'RUNNING'}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                second.write_text(json.dumps({**row, **bad}))
                verify()

    def test_timeout_drains_live_collector_before_closing_window(self):
        self.prepare()
        python = self.root / 'hand/.venv/bin/python'
        python.parent.mkdir(parents=True)
        python.symlink_to(sys.executable)
        (self.root / 'android/scripts/run_android.py').write_text("""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time

run = sys.argv[sys.argv.index('--run') + 1]
folder = Path('android/E1/executions') / run / 'original'
(folder / 'device').mkdir(parents=True)
time.sleep(1.4)
(folder / 'install-start').write_text(datetime.now(timezone.utc).isoformat())
observed = {'variant': 'original', 'model_loading_status': 'FAIL'}
(folder / 'device/result.json').write_text(json.dumps(observed))
row = dict(variant='original', experiment_id='E1', variant_sha256='fixed',
           execution_run=run, observed=observed, instrumentation_exit_code=0,
           artifact_paths={'execution': str(folder.relative_to('android'))})
(folder.parent / 'results.json').write_text(json.dumps([row]))
""")
        self.args[0] = sys.executable

        def launch(label, timeout):
            command = [sys.executable, '-B', stage.__file__, '--root', str(self.root),
                       '--label', label, '--timeout', str(timeout), '--', *self.args]
            return subprocess.run(command, capture_output=True, timeout=15)

        failed = launch('e1-primary', 1)
        self.assertEqual(failed.returncode, 1, failed.stderr)
        record = json.loads(failed.stdout)
        self.assertEqual(record['status'], 'EXECUTION_ERROR')
        first = self.executions / 'primary-continuation-1-original/original'
        install = reader.timestamp((first / 'install-start').read_text())
        self.assertLess(reader.timestamp(record['controller_failed_utc']), install)
        self.assertLessEqual(install, reader.timestamp(record['completed_utc']))
        retry = launch('e1-primary-attempt2', 10)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertFalse((self.executions / 'primary-continuation-2-original').exists())
        frozen = reader.timestamp(record['started_utc'])
        with patch.object(reader, 'check_unit', return_value=1) as check:
            reader.phase_records(self.root, self.root, 'E1', 'primary', ('original',), frozen)
            lower, upper = check.call_args.args[-2:]
            self.assertLessEqual(lower, install)
            self.assertLessEqual(install, upper)
            self.assertEqual(upper, reader.timestamp(record['completed_utc']))

    def test_completed_retry_needs_its_own_final_manifest(self):
        self.prepare()

        self.assertEqual(self.run_stage('e1-primary', self.interrupt_at_index(after=True)), 1)
        self.assertEqual(self.run_stage('e1-primary-attempt2', self.run_controller), 0)
        self.assertEqual(len(self.calls), 1)
        final = self.executions / 'primary-continuation-2-provenance/continuation.json'
        valid = json.loads(final.read_bytes())
        self.assertEqual(valid['retained_conditions'], ['original'])
        frozen = reader.timestamp('2000-01-01T00:00:00+00:00')

        def verify():
            return reader.phase_records(self.root, self.root, 'E1', 'primary', ('original',), frozen)
        with patch.object(reader, 'check_unit', return_value=1):
            self.assertEqual(verify(), {'original': 1})
            first = self.executions / 'primary-continuation-1-provenance/continuation.json'
            previous = json.loads(first.read_bytes())
            promotion, = previous['resumed_conditions']
            for change in (None, {'collector_command': ['wrong']}, {'sha256': {}},
                           {'analysis_view': '/other'}, {'source': '/other'}, {'recovered': True}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    items = [] if change is None else [{**promotion, **change}]
                    first.write_text(json.dumps({**previous, 'resumed_conditions': items}))
                    verify()
            first.write_text(json.dumps(previous))
            for bad in ({'retained_conditions': []}, {'retained_conditions': ['original', 'original']},
                        {'status': 'INTERRUPTED'}, {'failed_transport_attempt': 'lost'},
                        {'collector_sha256': 'changed'}, {'started_utc': '2000-01-01T00:00:00+00:00'}):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    final.write_text(json.dumps({**valid, **bad}))
                    verify()
            final.unlink()
            with self.assertRaises(FileNotFoundError):
                verify()
            final.parent.rename(self.root / 'missing-provenance')
            with self.assertRaises((ValueError, KeyError)):
                verify()

    def test_retention_checks_intermediate_promotions_and_original_window(self):
        self.prepare()

        def verify():
            frozen = reader.timestamp('2000-01-01T00:00:00+00:00')
            return reader.phase_records(self.root, self.root, 'E1', 'primary', ('original',), frozen)

        # The first stage collects. Only the second stage promotes the result.
        with patch.object(resume.shutil, 'copytree', side_effect=KeyboardInterrupt):
            self.assertEqual(self.run_stage('e1-primary', self.run_controller), 1)
        self.assertEqual(self.run_stage('e1-primary-attempt2', self.interrupt_at_index(after=True)), 1)
        self.assertEqual(self.run_stage('e1-primary-attempt3', self.run_controller), 0)
        self.assertEqual(len(self.calls), 1)
        first = self.executions / 'primary-continuation-1-provenance/continuation.json'
        second = self.executions / 'primary-continuation-2-provenance/continuation.json'
        origin = json.loads(first.read_bytes())
        middle = json.loads(second.read_bytes())
        item, = middle['resumed_conditions']
        self.assertTrue(item['recovered'])
        with patch.object(reader, 'check_unit', return_value=1) as check:
            self.assertEqual(verify(), {'original': 1})
            stage_record = json.loads((self.root / 'stages/e1-primary/command.json').read_bytes())
            self.assertEqual(check.call_args.args[-2:], (reader.timestamp(origin['started_utc']),
                                                         reader.timestamp(stage_record['completed_utc'])))
            for change in ({'resumed_conditions': []}, {'resumed_conditions': [item, item]},
                           {'resumed_conditions': [{**item, 'sha256': {}}]},
                           {'resumed_conditions': [{**item, 'recovered': False}]},
                           {'started_utc': origin['started_utc']},
                           {'completed_utc': '2100-01-01T00:00:00+00:00'}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    second.write_text(json.dumps({**middle, **change}))
                    verify()
            second.unlink()
            with self.assertRaisesRegex(ValueError, 'retained condition'):
                verify()

    def test_retry_can_republish_a_promotion_interrupted_before_index(self):
        self.prepare()
        with patch.object(resume, 'publish', side_effect=KeyboardInterrupt):
            self.assertEqual(self.run_stage('e1-primary', self.run_controller), 1)
        self.assertEqual(self.run_stage('e1-primary-attempt2', self.interrupt_at_index(after=False)), 1)
        self.assertEqual(self.run_stage('e1-primary-attempt3', self.run_controller), 0)
        self.assertEqual(len(self.calls), 1)
        frozen = reader.timestamp('2000-01-01T00:00:00+00:00')
        with patch.object(reader, 'check_unit', return_value=1):
            records = reader.phase_records(self.root, self.root, 'E1', 'primary', ('original',), frozen)
            self.assertEqual(records, {'original': 1})

    def test_phase_rejects_mismatched_cwd_before_log_creation(self):
        self.prepare()
        args = [stage.__file__, '--root', str(self.root), '--label', 'e1-primary',
                '--cwd', str(self.root / 'android'), '--', *self.args]
        with patch.object(sys, 'argv', args), self.assertRaisesRegex(ValueError, 'cwd'):
            stage.main()
        self.assertFalse((self.root / 'stages/e1-primary').exists())

    def test_active_phase_blocks_retry(self):
        self.prepare()
        prior = self.root / 'stages/e1-primary/command.json'
        prior.parent.mkdir(parents=True)
        prior.write_text(json.dumps(dict(status='RUNNING', command=self.args, cwd=str(self.root))))
        with self.assertRaisesRegex(ValueError, 'unfinished'):
            self.run_stage('e1-primary-attempt2', AssertionError)
        self.assertFalse((prior.parent.parent / 'e1-primary-attempt2').exists())


if __name__ == '__main__':
    unittest.main()
