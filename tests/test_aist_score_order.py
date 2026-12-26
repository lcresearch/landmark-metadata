"""Synthetic regressions for the stable sort comparison. No private data needed."""
from io import BytesIO
from pathlib import Path
import struct
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import score_order
    from compare_returns import SIZE, score_word
finally:
    sys.path.pop(0)


def fixture(scores, order, labels=None):
    """Pad a specified prefix with descending, distinct lower scores."""
    assert len(order) == len(scores)
    values = list(scores) + [min(scores) - i - 1 for i in range(SIZE - len(scores))]
    names = list(labels or [f'label-{i}' for i in range(len(scores))])
    names.extend(f'other-{i}' for i in range(len(scores), SIZE))
    wrapper = [
        dict(list_position=i, category_index_field=-1, score=v, score_float_bits=score_word(v),
             label=names[i]) for i, v in enumerate(values)
    ]
    task = [
        dict(category_index_field=i, display_name='', score=values[i],
             score_float_bits=score_word(values[i]), label=names[i])
        for i in [*order, *range(len(scores), SIZE)]
    ]
    raw = struct.pack(f'<{SIZE}f', *values)
    return wrapper, [dict(head_index=0, categories=task)], raw, names


class ScoreOrderTest(unittest.TestCase):
    def test_unique_scores_are_sorted_numerically_without_reordering_inputs(self):
        data = fixture([0.25, -1., 0.5], [2, 0, 1])
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['iteration_label_differences'], 3)
        self.assertEqual(result['sorted_label_differences'], 0)
        self.assertEqual(result['sorted_index_differences'], 0)
        self.assertEqual(result['sorted_score_word_differences'], 0)
        self.assertEqual(result['wrapper_ties'], [])
        self.assertEqual(result['distinct_wrapper_score_words'], SIZE)
        self.assertEqual([x['list_position'] for x in data[0][:3]], [0, 1, 2])
        self.assertEqual([x['category_index_field'] for x in data[1][0]['categories'][:3]], [2, 0, 1])

    def test_two_reversed_ties_have_equal_score_words_and_different_labels(self):
        # Tied entries are interleaved in the wrapper. The labels do not sort in key order.
        data = fixture([2, 1, 3, 1, 2], [2, 4, 0, 3, 1], ['z', 'b', 'a', 'c', 'y'])
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['wrapper_ties'], [
            dict(first_rank=1, wrapper_positions=[0, 4], task_indices=[4, 0]),
            dict(first_rank=3, wrapper_positions=[1, 3], task_indices=[3, 1]),
        ])
        self.assertEqual(result['sorted_label_differences'], 4)
        self.assertEqual(result['ranks_with_different_labels'], [1, 2, 3, 4])
        self.assertEqual(result['ranks_with_different_indices'], [1, 2, 3, 4])
        self.assertEqual(result['sorted_score_word_differences'], 0)
        self.assertEqual(result['aligned_label_differences'], 0)
        self.assertEqual(result['aligned_score_word_differences'], 0)
        self.assertTrue(result['score_word_label_multisets_equal'])

    def test_raw_rank_check_rejects_breaking_ties_by_label(self):
        raw = struct.pack('<3f', 5., 4., 5.)
        # A secondary sort by label could incorrectly put position 2 before 0.
        with self.assertRaisesRegex(ValueError, 'raw tensor count'):
            score_order.verify_ranks([{'list_position': i} for i in (2, 0, 1)], raw)

    def test_tie_in_tensor_order_has_no_rank_disagreement(self):
        data = fixture([2, 1, 2, 2], [0, 2, 3, 1])
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['sorted_label_differences'], 0)
        self.assertEqual(result['sorted_index_differences'], 0)
        self.assertEqual(result['wrapper_ties'][0]['wrapper_positions'], [0, 2, 3])

    def test_equal_label_strings_can_hide_reordered_indices(self):
        data = fixture([1, 1, 2], [2, 1, 0], ['same', 'same', 'other'])
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['repeated_wrapper_labels'], {'same': 2})
        self.assertEqual(result['sorted_label_differences'], 0)
        self.assertEqual(result['ranks_with_different_indices'], [1, 2])
        self.assertTrue(result['score_word_label_multisets_equal'])

    def test_equal_sets_can_differ_in_multiplicity(self):
        data = fixture([1, 1, 1], [0, 1, 2], ['a', 'a', 'b'])
        data[1][0]['categories'][1]['label'] = 'b'
        result = score_order.compare_ranks(*data)
        self.assertFalse(result['score_word_label_multisets_equal'])
        self.assertEqual(result['sorted_index_differences'], 0)
        self.assertEqual(result['aligned_label_differences'], 1)

    def test_identical_multisets_can_hide_a_changed_mapping_at_equal_scores(self):
        data = fixture([1, 1], [1, 0], ['a', 'b'])
        first, second = data[1][0]['categories'][:2]
        first['label'], second['label'] = second['label'], first['label']
        result = score_order.compare_ranks(*data)
        self.assertTrue(result['score_word_label_multisets_equal'])
        self.assertEqual(result['sorted_label_differences'], 0)
        self.assertEqual(result['aligned_label_differences'], 2)

    def test_numeric_ties_do_not_imply_equal_words(self):
        data = fixture([-0., 0.], [1, 0])
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['ranks_with_different_score_words'], [0, 1])
        self.assertEqual(result['aligned_score_word_differences'], 0)
        self.assertEqual(result['wrapper_ties'][0]['wrapper_positions'], [0, 1])

    def test_same_float32_word_survives_decimal_rounding(self):
        data = fixture([1., 1.], [1, 0])
        data[0][1]['score'] = 1. + 1e-10
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['sorted_label_differences'], 2)
        self.assertEqual(result['sorted_score_word_differences'], 0)

    def test_top_reference_uses_first_tensor_position_in_a_float32_tie(self):
        data = fixture([0., 1., 1.], [2, 1, 0])
        data[0][2]['score'] = 1. + 1e-10  # Same float32 word as position 1.
        data[3][2] = 'different reference label'
        result = score_order.compare_ranks(*data)
        self.assertEqual(result['top_position'], 1)
        self.assertTrue(result['top_label_matches_reference'])
        self.assertEqual(result['task_first_index'], 2)
        data[3][1] = 'also different'
        self.assertFalse(score_order.compare_ranks(*data)['top_label_matches_reference'])

    def test_out_of_order_task_scores_are_never_silently_sorted(self):
        with self.assertRaisesRegex(ValueError, 'Task return'):
            score_order.compare_ranks(*fixture([1., 2.], [0, 1]))

    def test_invalid_keys_scores_and_raw_buffers_are_rejected_before_sorting(self):
        data = fixture([1., 1.], [1, 1])
        with self.assertRaisesRegex(ValueError, 'Task index'):
            score_order.compare_ranks(*data)
        data = fixture([1., 1.], [1, 0])
        with self.assertRaisesRegex(ValueError, 'wrapper tensor'):
            score_order.compare_ranks(data[0], data[1], data[2][:-4], data[3])
        data[0][0]['score'] = float('nan')
        with self.assertRaisesRegex(ValueError, 'Nonfinite'):
            score_order.compare_ranks(*data)

    def test_mixing_collector_and_device_lists_is_rejected(self):
        stream = BytesIO()
        with tarfile.open(fileobj=stream, mode='w') as archive:
            entry = tarfile.TarInfo('./gray127-decoded.json')
            entry.size = 2
            archive.addfile(entry, BytesIO(b'[]'))
        base = 'focal/round/P2/executions/primary/task/original/'
        files = {base + 'logs/evidence-tar.stdout': stream.getvalue(),
                 base + 'device/gray127-decoded.json': b'[1]'}
        with self.assertRaisesRegex(ValueError, 'collection mismatch'):
            score_order.device_files(files.__getitem__, 'original', 'task')

    def test_unpinned_archive_is_rejected_before_reading_records(self):
        with tempfile.TemporaryDirectory() as root:
            archive = Path(root) / 'other.zip'
            archive.write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError, 'Focal archive hash'):
                score_order.review(archive)


class SyntheticLabelTest(unittest.TestCase):
    """Both APIs use the same artificial names. No model or Android records are needed."""

    reference = tuple(f'name-{i}' for i in range(SIZE))

    def check_mapping(self, names, differences, top_five_differences):
        wrapper, heads, raw, _ = fixture([6, 7, 5, 4, 3, 2, 2], [1, 0, 2, 3, 4, 6, 5])
        task = heads[0]['categories']
        for w, t in zip(wrapper, task, strict=True):
            w['label'] = names[w['list_position']]
            t['label'] = names[t['category_index_field']]

        result = score_order.compare_ranks(wrapper, heads, raw, self.reference)
        self.assertEqual(result['iteration_label_differences'], 4)
        self.assertEqual(result['sorted_label_differences'], 2)
        self.assertEqual(result['ranks_with_different_labels'], [5, 6])
        self.assertEqual(result['ranks_with_different_indices'], [5, 6])
        self.assertEqual(result['aligned_label_differences'], 0)
        self.assertEqual(result['sorted_score_word_differences'], 0)
        self.assertEqual(result['aligned_score_word_differences'], 0)
        self.assertEqual(result['wrapper_reference_differences'], differences)
        self.assertEqual(result['task_reference_differences'], differences)

        ranked = sorted(wrapper, key=score_order.score, reverse=True)
        top_keys = [1, 0, 2, 3, 4]
        self.assertEqual([w['list_position'] for w in ranked], [*top_keys, 5, 6, *range(7, SIZE)])
        self.assertEqual([t['category_index_field'] for t in task],
                         [*top_keys, 6, 5, *range(7, SIZE)])
        for entries in (ranked, task):
            wrong = sum(entries[r]['label'] != self.reference[i] for r, i in enumerate(top_keys))
            self.assertEqual(wrong, top_five_differences)

    def test_shared_rotation_preserves_cross_api_counts(self):
        self.check_mapping(self.reference, differences=0, top_five_differences=0)
        rotated = self.reference[1:] + self.reference[:1]
        self.check_mapping(rotated, differences=SIZE, top_five_differences=5)

    def test_shared_swap_preserves_all_five_expected_names(self):
        self.check_mapping(self.reference, differences=0, top_five_differences=0)
        swapped = list(self.reference)
        swapped[5], swapped[6] = swapped[6], swapped[5]
        self.check_mapping(swapped, differences=2, top_five_differences=0)


class TiedNameTest(unittest.TestCase):
    def test_reversed_ties_can_flag_agreement_and_hide_a_swap(self):
        # Stable wrapper order starts 1, 2, 4, 0, 3, 5. Reverse both ties in Task.
        wrapper, heads, raw, names = fixture([2, 4, 3, 2, 3, 1], [1, 4, 2, 3, 0, 5])
        edited = [dict(entry) for entry in wrapper]
        for i, j in [(2, 4), (0, 3)]:
            edited[i]['label'], edited[j]['label'] = names[j], names[i]

        for entries, by_rank, by_index in [(wrapper, 4, 0), (edited, 0, 4)]:
            with self.subTest(swapped=entries is edited):
                r = score_order.compare_ranks(entries, heads, raw, names)
                self.assertEqual(r['sorted_label_differences'], by_rank)
                self.assertEqual(r['aligned_label_differences'], by_index)
                self.assertEqual(r['wrapper_reference_differences'], by_index)
                self.assertEqual(r['task_reference_differences'], 0)
                self.assertEqual(r['ranks_with_different_indices'], [1, 2, 3, 4])
                self.assertEqual(r['aligned_score_word_differences'], 0)
                self.assertEqual(r['sorted_score_word_differences'], 0)
                self.assertTrue(r['score_word_label_multisets_equal'])


if __name__ == '__main__':
    unittest.main()
