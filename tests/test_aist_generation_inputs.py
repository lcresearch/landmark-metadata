"""Synthetic checks for the December classifier command and packaging links."""
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    from generation_inputs import PHASES, check_asset, check_commands, wrapper_dependencies
finally:
    sys.path.pop(0)


class GenerationInputsTest(unittest.TestCase):
    def setUp(self):
        root = Path('/example/focal')
        base = root / 'android'
        variant = base / 'E1/variants/label_deletion'
        build = variant / 'build'
        self.paths = root, base, variant, build
        self.gen = dict(cwd=str(base), exit_code=0, command=[
            str(root / 'hand/.venv/bin/python'), str(base / 'scripts/codegen_one.py'),
            str(variant / 'model.tflite'), str(variant / 'generated'),
            str(variant / 'codegen-status.json')])
        source = str(variant / 'generated/src/main/java/org/example/contract/ContractModel.java')
        self.status = dict(success=True, files=[source])
        self.platform = str(base / 'sdk/platforms/android-30/android.jar')
        self.deps = ('/example/focal/hand/deps/api.jar', '/example/focal/hand/deps/support.jar')
        self.javac = dict(cwd=str(base), exit_code=0, command=[
            str(root / 'hand/toolchains/jdk-17.0.12+7/bin/javac'), '--release', '8',
            '-cp', ':'.join((self.platform, *self.deps)), '-d', str(build / 'classes'), source,
            str(base / 'scripts/ContractInstrumentation.java')])

    def check(self):
        check_commands(*self.paths, self.gen, self.status, self.javac, self.deps)

    def test_saved_variant_reaches_generator_and_its_source_reaches_compiler(self):
        self.check()

    def test_generator_cannot_substitute_a_populated_copy_or_another_variant(self):
        for name in ('/tmp/populated.tflite', '/example/focal/android/E1/variants/original/model.tflite'):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'generator invocation'):
                self.gen['command'][2] = name
                self.check()

    def test_generation_needs_a_successful_command_and_source_record(self):
        self.gen['exit_code'] = 1
        with self.assertRaisesRegex(ValueError, 'generator invocation'):
            self.check()
        self.gen['exit_code'] = 0
        self.status['files'] = []
        with self.assertRaisesRegex(ValueError, 'generated source'):
            self.check()

    def test_unrelated_compilation_is_rejected_even_when_it_succeeds(self):
        self.javac['command'][-2] = '/tmp/copy/ContractModel.java'
        with self.assertRaisesRegex(ValueError, 'compiler inputs'):
            self.check()

    def test_classpath_requires_the_platform_and_every_locked_jar_in_order(self):
        api, support = self.deps
        for entries in (
            (self.platform.replace('android-30', 'android-31'), api, support),
            (self.platform, api, '/other/support.jar'),
            (self.platform, api),
            (self.platform, support, api),
            (self.platform, api, support, '/other.jar'),
            (self.platform, api, support, ''),
        ):
            with self.subTest(entries=entries), self.assertRaisesRegex(ValueError, 'compiler inputs'):
                self.javac['command'][4] = ':'.join(entries)
                self.check()

    def test_wrapper_lock_sets_order_and_must_match_both_build_manifests(self):
        jars = [dict(path=path, sha256=str(i) * 64) for i, path in enumerate(self.deps)]
        pins = {j['path']: j['sha256'] for j in reversed(jars)}
        lock = 'focal/round/P2/dependencies/resolved-lock.json'
        records = {lock: {'wrapper': {'classpaths': jars}}}
        for phase in ('android/E1', 'android/E2'):
            records[f'focal/{phase}/build-results.json'] = [
                dict(variant=v, dependencies=pins.copy()) for v in PHASES[phase]]

        def read(name):
            return json.dumps(records[name]).encode()

        self.assertEqual(wrapper_dependencies(read), self.deps)
        for phase in ('android/E1', 'android/E2'):
            build = records[f'focal/{phase}/build-results.json'][-1]
            build['dependencies'][self.deps[0]] = 'f' * 64
            with self.subTest(phase=phase), self.assertRaisesRegex(ValueError, 'dependency pins'):
                wrapper_dependencies(read)
            build['dependencies'] = pins.copy()
        jars.append(jars[0])
        with self.assertRaisesRegex(ValueError, 'Invalid wrapper classpath'):
            wrapper_dependencies(read)

    def test_apk_comparison_includes_the_appended_resource(self):
        apk = BytesIO()
        with ZipFile(apk, 'w') as archive:
            archive.writestr('assets/model.tflite', b'graph+A+B')
        check_asset(apk.getvalue(), b'graph+A+B', 'wrapper')
        with self.assertRaisesRegex(ValueError, 'APK asset'):
            check_asset(apk.getvalue(), b'graph+A', 'wrapper')
