"""Public readback regressions with invented returns. No archive required."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

from test_aist_score_order import fixture

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import check_h5 as h5
finally:
    sys.path.pop(0)


def sample():
    return fixture([2, 4, 3, 2, 3, 1], [1, 4, 2, 3, 0, 5])


def returns():
    pairs = {}
    for condition in h5.CONDITIONS:
        for image in h5.IMAGES:
            wrapper, task, raw, reference = (sample() if image == 'gray127'
                                             else fixture([1, 2, 0, -1, -2, -3], [1, 0, 2, 3, 4, 5]))
            if condition == 'label_permutation':
                for row in wrapper:
                    row['label'] = reference[(row['list_position'] + 1) % len(reference)]
                for row in task[0]['categories']:
                    row['label'] = reference[(row['category_index_field'] + 1) % len(reference)]
            pairs[condition, image, 'wrapper'] = wrapper
            pairs[condition, image, 'task'] = task
            pairs[condition, image, 'raw'] = raw
    return pairs, reference


class H5Test(unittest.TestCase):
    def test_identical_candidate_apis_can_both_differ_from_original(self):
        pairs, reference = returns()
        reference[0] = reference[1]  # Synthetic reference deliberately differs from release.
        self.assertEqual(list(h5.table_rows(pairs, reference)), [
            'Original & 3 / 2 & 4 / 0 & 0 & 0 & 1',
            'Description & 3 / 2 & 4 / 0 & 0 & 0 & 1',
            'Rotation & 3 / 2 & 4 / 0 & 0 & 1000 & 999',
            'Restoration & 3 / 2 & 4 / 0 & 0 & 0 & 1'])

    def test_check_both_fixed_directions(self):
        pairs, reference = returns()
        pairs['original', 'rgb_pattern', 'wrapper'][0]['label'] = reference[1]
        with self.assertRaisesRegex(ValueError, 'Fixed directions'):
            h5.counts(pairs, reference, 'label_permutation', 'rgb_pattern')

    def test_fixed_pair_rejects_changed_score_word(self):
        pairs, reference = returns()
        pairs['original', 'gray127', 'task'][0]['categories'][0].update(
            score=0, score_float_bits=0)
        with self.assertRaisesRegex(ValueError, 'Score change'):
            h5.counts(pairs, reference, 'restoration', 'gray127')

    def test_last_columns_must_hold_on_both_inputs(self):
        pairs, reference = returns()
        for k in ('wrapper', 'task'):
            pairs['label_permutation', 'gray127', k] = pairs['original', 'gray127', k]
        with self.assertRaisesRegex(ValueError, 'Inputs'):
            list(h5.table_rows(pairs, reference))

    def test_pattern_must_be_untied(self):
        pairs, reference = returns()
        for k in ('wrapper', 'task', 'raw'):
            pairs['original', 'rgb_pattern', k] = pairs['original', 'gray127', k]
        with self.assertRaisesRegex(ValueError, 'Tied scores on pattern'):
            list(h5.table_rows(pairs, reference))

    def test_tie_indices_and_ranks_match_quoted_lines(self):
        ties = h5.check_copy(*sample())
        tex = r"""Ranks\ \ \quad Wrapper\quad Task\\
        1,2\quad 2,4\quad 4,2\\
        3,4\quad 0,3\quad 3,0
        \end{quote}"""
        h5.check_quoted_ties(tex, ties)
        for token in ('1,2', '2,4', '3,0'):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, 'Printed gray ties'):
                h5.check_quoted_ties(tex.replace(token, '0,1'), ties)

    def test_swap_changes_only_copy(self):
        data = sample()
        before = deepcopy(data)
        self.assertEqual([t['wrapper_positions'] for t in h5.check_copy(*data)], [[2, 4], [0, 3]])
        self.assertEqual(data, before)

    def test_cannot_swap_when_ties_have_matching_order(self):
        with self.assertRaisesRegex(ValueError, 'Tie order'):
            h5.check_copy(*fixture([2, 2, 1, 1], [0, 1, 3, 2]))

    def test_table_cell_and_group_headings_must_match(self):
        rows = ['Original & 3 / 3 & 4 / 4 & 0 & 0 & 0']
        tex = r"""\caption{List and rank show gray / pattern.}
        \label{tab:pairs}
        & \multicolumn{3}{c}{Both on candidate} & One on & Each vs.\\
        Candidate & List & Rank & Index & original & reference\\
        \midrule
        Original    & 3 / 3 & 4 / 4 & 0 & 0 & 0\\
        \bottomrule
        \end{table}"""
        h5.check_table(tex, rows)
        for token in ('gray / pattern', 'One on', 'Rank', '4 / 4', 'Original'):
            with self.subTest(token=token), self.assertRaises(ValueError):
                h5.check_table(tex.replace(token, 'changed'), rows)

    def test_wrong_archive_rejected_before_opening_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.zip'
            path.write_bytes(b'not the sealed file')
            with self.assertRaisesRegex(ValueError, 'Focal archive mismatch'):
                h5.review(path)


if __name__ == '__main__':
    unittest.main()
