"""Small synthetic ZIP fixtures for the Table II comparisons. No downloads."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import package_checks as checks
finally:
    sys.path.pop(0)


def package(payload=b'a\nb\nb\n', prefix=b'model', stamp=(2023, 4, 26, 3, 26, 58)):
    stream = BytesIO(prefix)
    with ZipFile(stream, 'a') as archive:
        archive.writestr(ZipInfo(checks.LABELS, stamp), payload)
    return stream.getvalue()


class PackageChecksTest(unittest.TestCase):
    def setUp(self):
        self.original = package()
        self.digest = sha256(self.original).hexdigest()
        self.reference = ['a', 'b', 'b']

    def compare(self, data):
        return checks.compare(data, self.digest, self.reference)

    def test_identity_and_order_answer_different_questions(self):
        original = self.compare(self.original)
        self.assertTrue(original['package_matches_original'])
        self.assertTrue(original['ordered_labels_match'])
        edited = self.compare(package(prefix=b'Model'))
        self.assertFalse(edited['package_matches_original'])
        self.assertTrue(edited['ordered_labels_match'])
        self.assertEqual(original['label_sha256'], edited['label_sha256'])

    def test_missing_or_extra_final_name_fails_even_when_all_shared_indices_match(self):
        for text, missing, extra in ((b'a\nb\n', 1, 0), (b'a\nb\nb\nb\n', 0, 1)):
            with self.subTest(text=text):
                result = self.compare(package(text))
                self.assertFalse(result['ordered_labels_match'])
                self.assertEqual(result['unequal_present_positions'], 0)
                self.assertEqual(result['missing_positions'], missing)
                self.assertEqual(result['extra_positions'], extra)

    def test_same_multiset_can_change_two_positions_but_leave_one_duplicate(self):
        result = self.compare(package(b'b\nb\na\n'))
        self.assertFalse(result['package_matches_original'])
        self.assertFalse(result['ordered_labels_match'])
        self.assertEqual(result['unequal_present_positions'], 2)
        self.assertEqual(result['label_count'], len(self.reference))

    def test_reference_is_supplied_separately(self):
        result = checks.compare(self.original, self.digest, ['a', 'b', 'c'])
        self.assertTrue(result['package_matches_original'])
        self.assertFalse(result['ordered_labels_match'])

    def test_timestamp_changes_are_counted_in_the_digest(self):
        repacked = package(stamp=(1980, 1, 1, 0, 0, 0))
        result = self.compare(repacked)
        self.assertFalse(result['package_matches_original'])
        self.assertTrue(result['ordered_labels_match'])
        delta = checks.restoration_diff(self.original, repacked)
        positions = [i for i, (x, y) in enumerate(zip(self.original, repacked)) if x != y]
        self.assertEqual(len(positions), 8)
        self.assertEqual(delta['changed_byte_offsets'], positions)

    def test_restoration_cannot_hide_prefix_payload_or_single_header_edits(self):
        with self.assertRaisesRegex(ValueError, 'prefix changed'):
            checks.restoration_diff(self.original, package(prefix=b'Model'))
        with self.assertRaisesRegex(ValueError, 'Non-timestamp'):
            checks.restoration_diff(self.original, package(b'a\nb\nc\n'))
        damaged = bytearray(self.original)
        damaged[len(b'model') + 10] ^= 1
        with self.assertRaisesRegex(ValueError, 'Inconsistent timestamp'):
            checks.restoration_diff(self.original, bytes(damaged))

    def test_unpinned_bytes_stop_before_the_comparison(self):
        pin = {'bytes': len(self.original), 'expected_sha256': self.digest}
        with self.assertRaisesRegex(ValueError, 'pinned bytes'):
            checks.verify(package(prefix=b'Model'), pin, 'original')

    def test_unexpected_resource_or_unsupported_text_is_rejected(self):
        stream = BytesIO(self.original)
        with ZipFile(stream, 'a') as archive:
            archive.writestr('unused.txt', 'unused')
        with self.assertRaisesRegex(ValueError, 'resources'):
            self.compare(stream.getvalue())
        for payload in (b'a\nb\n\n', b'a\rb\n', b'a\nb', b'\xff\n'):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.compare(package(payload))
