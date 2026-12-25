"""Offline checks of the public replay gates. No JDK, wheels or models required."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import public_host as host
finally:
    sys.path.pop(0)


class PublicHostTest(unittest.TestCase):
    def test_no_output_inside_checkout_or_existing_workspace(self):
        with self.assertRaisesRegex(ValueError, 'fresh external'):
            host.run(host.ROOT / 'temporary-test')
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileExistsError):
                host.run(Path(root))

    def test_bad_dependency_does_not_reach_disk(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(host, 'urlopen') as fetch:
            dest = Path(tmp) / 'support.aar'
            fetch.return_value.__enter__.return_value.read.return_value = b'drift'
            with self.assertRaisesRegex(ValueError, 'Digest mismatch'):
                host.download('https://example.invalid/', sha256(b'expected').hexdigest(), dest)
            self.assertFalse(dest.exists())

    def test_reject_failed_unlisted_duplicate_or_changed_java(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / host.JAVA
            source.parent.mkdir(parents=True)
            source.write_bytes(b'java')
            digest = sha256(b'java').hexdigest()
            pin = dict(bytes=4, sha256=digest)
            status = root / 'status.json'
            files = [str(source)]
            for ok, names in ((False, files), (True, []), (True, files * 2)):
                status.write_text(json.dumps(dict(success=ok, files=names)))
                with self.assertRaisesRegex(ValueError, 'wrapper in status'):
                    host.check_source(root, pin)
            status.write_text(json.dumps(dict(success=True, files=files)))
            self.assertEqual(host.check_source(root, pin), digest)
            for data in (b'', b'Java'):
                source.write_bytes(data)
                with self.assertRaisesRegex(ValueError, 'source differs'):
                    host.check_source(root, pin)

    def test_only_deletion_expects_the_constructor_exception(self):
        deletion = dict(condition='label_deletion', label_count=999, unequal_present_positions=0)
        failure = dict(labels=999, stage='TensorLabel', outcome='IllegalArgumentException',
                       reference_mismatches=None)
        host.check_decoder(failure, deletion)
        for change in [dict(stage='getCategoryList'), dict(outcome='returned'), dict(labels=1000),
                       dict(reference_mismatches=0)]:
            with self.assertRaisesRegex(ValueError, 'decoder result'):
                host.check_decoder({**failure, **change}, deletion)
        with self.assertRaisesRegex(ValueError, 'decoder result'):
            host.check_decoder(failure, {**deletion, 'condition': 'original'})

    def test_host_reference_result_must_match_the_file_check(self):
        rotated = dict(condition='label_permutation', label_count=1000, unequal_present_positions=999)
        result = dict(labels=1000, stage='getCategoryList', outcome='returned', reference_mismatches=999)
        host.check_decoder(result, rotated)
        for n in (0, 1000, None, 999.0):
            with self.assertRaisesRegex(ValueError, 'decoder result'):
                host.check_decoder({**result, 'reference_mismatches': n}, rotated)


if __name__ == '__main__':
    unittest.main()
