"""Synthetic command/collection failures must invalidate retained device results."""
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from support.collected_evidence import collected_files, timestamp

SCRIPT = Path(__file__).resolve().parents[1] / 'work/rebuild-20261215/invocations.py'
SPEC = importlib.util.spec_from_file_location('invocations', SCRIPT)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


class CollectedInvocationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'logs').mkdir()
        (self.root / 'device').mkdir()
        (self.root / 'device/result.json').write_bytes(b'{"scientific_status":"FAIL"}')
        self.recorded = Path('/original/focal/android')
        adb = [str(self.recorded / 'sdk/platform-tools/adb'), '-s', 'emulator-5554']
        package = 'org.example.contract.consumer'
        commands = {
            'install': [*adb, 'install', '-r', str(self.recorded / 'E1/variants/label_deletion/build/consumer.apk')],
            'clear_previous_evidence': [*adb, 'shell', 'run-as', package, 'rm', '-rf', 'files/evidence'],
            'instrumentation': [*adb, 'shell', 'am', 'instrument', '-w', '-e', 'variant', 'label_deletion',
                                package + '/org.example.contract.ContractInstrumentation'],
            'evidence-tar': [*adb, 'exec-out', 'run-as', package, 'tar', '-C', 'files/evidence', '-cf', '-', '.'],
        }
        for n, (stage, command) in enumerate(commands.items(), 1):
            (self.root / 'logs' / (stage + '.stderr')).write_bytes(b'')
            self.path(stage).write_text(json.dumps(dict(command=command, cwd=str(self.recorded),
                exit_code=0, started_utc=f'2026-12-15T00:00:0{n}+00:00')))
        (self.root / 'logs/install.stdout').write_bytes(b'Success\n')
        (self.root / 'logs/clear_previous_evidence.stdout').write_bytes(b'')
        (self.root / 'logs/instrumentation.stdout').write_bytes(
            b'INSTRUMENTATION_RESULT: evidence=files/evidence/result.json\nINSTRUMENTATION_CODE: 0\n')
        self.tar()

    def path(self, stage):
        return self.root / 'logs' / (stage + '.command.json')

    def tar(self, name='./result.json', kind=None, duplicate=False):
        with tarfile.open(self.root / 'logs/evidence-tar.stdout', 'w') as archive:
            info = tarfile.TarInfo(name)
            data = (self.root / 'device/result.json').read_bytes()
            info.size = len(data)
            if kind is not None:
                info.type, info.linkname = kind, 'result.json'
            archive.addfile(info, io.BytesIO(data))
            if duplicate:
                archive.addfile(info, io.BytesIO(data))

    def verify(self):
        return reader.check_unit(self.root, self.recorded, 'E1', 'label_deletion',
            timestamp('2026-12-15T00:00:00+00:00'), timestamp('2026-12-15T00:00:04+00:00'))

    def test_completed_collection_is_valid_even_when_scientific_result_is_failure(self):
        self.assertEqual(self.verify(), 1)

    def test_instrumentation_failure_cannot_be_hidden_by_saved_results(self):
        path = self.path('instrumentation')
        original = json.loads(path.read_text())
        changes = [{'exit_code': 9}, {'exit_code': False}, {'timeout': True}, {'timeout_seconds': 90},
                   {'command': ['/bin/true']}, {'cwd': '/other'},
                   {'started_utc': '2026-12-14T00:00:00+00:00'},
                   {'started_utc': '2026-12-15T00:00:05+00:00'},
                   {'started_utc': '2026-12-15T00:00:02'}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                path.write_text(json.dumps({**original, **change}))
                self.verify()

    def test_missing_command_and_noncompletion_are_rejected(self):
        path = self.path('evidence-tar')
        before = path.read_bytes()
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.verify()
        path.write_bytes(before)
        (self.root / 'logs/instrumentation.stdout').write_bytes(b'INSTRUMENTATION_CODE: -1\n')
        with self.assertRaisesRegex(ValueError, 'completion output for instrumentation'):
            self.verify()

    def test_stale_or_contradictory_evidence_cannot_pass_completion(self):
        for name, data in [('clear_previous_evidence.stderr', b'Permission denied\n'),
                           ('install.stdout', b'Failure\nSuccess\n'),
                           ('instrumentation.stdout', b'Aborted\nINSTRUMENTATION_CODE: 0\n')]:
            path = self.root / 'logs' / name
            before = path.read_bytes()
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'completion output'):
                path.write_bytes(data)
                self.verify()
            path.write_bytes(before)
        path = self.path('clear_previous_evidence')
        path.write_text(json.dumps({**json.loads(path.read_text()), 'exit_code': 1}))
        with self.assertRaisesRegex(ValueError, 'clear_previous_evidence transport incomplete'):
            self.verify()

    def test_empty_or_malformed_tar_cannot_reuse_valid_device_output(self):
        for content in (b'', b'not a tar'):
            with self.subTest(content=content), self.assertRaises(ValueError):
                (self.root / 'logs/evidence-tar.stdout').write_bytes(content)
                self.verify()

    def test_collected_bytes_and_exact_member_set_are_required(self):
        (self.root / 'device/result.json').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'bytes differ'):
            self.verify()
        self.tar()
        (self.root / 'device/extra').write_bytes(b'extra')
        with self.assertRaisesRegex(ValueError, 'member set differs'):
            self.verify()

    def test_unsafe_paths_duplicates_and_link_members_are_rejected(self):
        for name, kind, duplicate in [('../escape', None, False), ('/absolute', None, False),
                                     ('result.json', None, True), ('result.json', tarfile.SYMTYPE, False)]:
            with self.subTest(name=name, kind=kind), self.assertRaises(ValueError):
                self.tar(name, kind, duplicate)
                self.verify()

    def test_symlink_in_device_directory_is_rejected(self):
        (self.root / 'device/link').symlink_to('result.json')
        with self.assertRaisesRegex(ValueError, 'Non-regular'):
            collected_files(self.root / 'logs/evidence-tar.stdout', self.root / 'device')


if __name__ == '__main__':
    unittest.main()
