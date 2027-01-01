"""Invented H5 inputs for the host Category equality check."""
from pathlib import Path
import sys
import tempfile
import unittest

from test_aist_h5 import returns

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import check_categories as categories
finally:
    sys.path.pop(0)


class CategoryRowsTest(unittest.TestCase):
    def test_task_order_and_rotated_names(self):
        pairs, reference = returns()
        rows = list(categories.rows(pairs, reference))
        self.assertEqual(len(rows), 8000)
        self.assertEqual(rows[0], 'label-0\t1073741824\tlabel-0\t\t1073741824\t0\n')
        self.assertEqual(rows[4000], 'label-1\t1073741824\tlabel-1\t\t1073741824\t0\n')
        self.assertEqual(rows[-1].split('\t')[-1], '999\n')

    def test_rejects_changed_label_and_one_bit_score_change(self):
        for change in [{'label': 'different'}, {'score': 4 + 2**-21, 'score_float_bits': 1082130433}]:
            with self.subTest(change=change):
                pairs, reference = returns()
                pairs['original', 'gray127', 'task'][0]['categories'][0].update(change)
                with self.assertRaisesRegex(ValueError, 'recorded labels or score bits'):
                    next(categories.rows(pairs, reference))

    def test_rejects_ambiguous_rows(self):
        pairs, reference = returns()
        pairs['original', 'gray127', 'wrapper'][0]['label'] = 'two\tfields'
        pairs['original', 'gray127', 'task'][0]['categories'][4]['label'] = 'two\tfields'
        with self.assertRaisesRegex(ValueError, 'Invalid TSV field'):
            next(categories.rows(pairs, reference))

    def test_fails_closed_before_reading_unpinned_jar(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'focal.zip'
            path.write_bytes(b'other')
            with self.assertRaisesRegex(ValueError, 'Focal archive mismatch'):
                categories.review(path)
