"""Synthetic checks of P2 coverage, wrapper label counts and Task float32 score order."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/aist-review-20261215'))
try:
    import crosscheck_streams as streams
    import score_order
finally:
    sys.path.pop(0)


class StreamCoverageTest(unittest.TestCase):
    def test_bad_inventory_fails_before_archive_read(self):
        paired = ['original', 'description_control', 'label_permutation', 'restoration']
        for ids in (paired, paired + ['original'], paired + ['another_condition'],
                    paired + ['label_deletion', 'label_deletion']):
            with self.subTest(ids=ids), self.assertRaisesRegex(ValueError, 'model condition coverage'):
                inventory = {'model_conditions': [{'id': name} for name in ids]}
                streams.check_archive(None, 'synthetic', inventory)

    def test_wrapper_count_includes_repeated_names_and_tracks_deletion(self):
        for count, wrong in ((1000, 999), (999, 1000)):
            with self.subTest(count=count):
                labels = ['same'] * count
                streams.check_loaded_label_count({'loaded_label_count': count}, labels)
                with self.assertRaisesRegex(ValueError, 'wrapper loaded label count'):
                    streams.check_loaded_label_count({'loaded_label_count': wrong}, labels)

    def test_missing_or_noninteger_wrapper_count_fails(self):
        labels = ['same'] * 999
        for record in ({}, {'loaded_label_count': 999.0}, {'loaded_label_count': '999'}):
            with self.subTest(record=record):
                with self.assertRaisesRegex(ValueError, 'wrapper loaded label count'):
                    streams.check_loaded_label_count(record, labels)


class StreamOrderingTest(unittest.TestCase):
    @staticmethod
    def records(second):
        scores = [0.5, second] + [0.] * 998
        raw = struct.pack('<1000f', *scores)
        labels = [str(i) for i in range(1000)]
        wrapper, task = [], []
        for i, bits in enumerate(struct.unpack('<1000i', raw)):
            record = dict(label=labels[i], score=scores[i], score_float_bits=bits)
            wrapper.append(dict(record, list_position=i, category_index_field=-1))
            task.append(dict(record, display_name='', category_index_field=i))
        return wrapper, [dict(head_index=0, categories=task)], raw, labels

    def test_ascending_decimals_matching_one_word_are_a_tie(self):
        wrapper, heads, raw, labels = self.records(0.500000001)
        self.assertEqual(struct.unpack_from('<ii', raw), (1056964608, 1056964608))
        self.assertEqual(streams.decode(heads, raw, labels, True), (labels, labels))
        result = score_order.compare_ranks(wrapper, heads, raw, labels)
        self.assertEqual(result['sorted_score_word_differences'], 0)

    def test_one_word_increase_is_rejected_by_both_readers(self):
        wrapper, heads, raw, labels = self.records(0.50000006)
        self.assertEqual(struct.unpack_from('<ii', raw), (1056964608, 1056964609))
        with self.assertRaisesRegex(ValueError, 'Task score order'):
            streams.decode(heads, raw, labels, True)
        with self.assertRaisesRegex(ValueError, 'Task return'):
            score_order.compare_ranks(wrapper, heads, raw, labels)

    def test_tie_still_requires_decimal_word_and_raw_agreement(self):
        _, heads, raw, labels = self.records(0.500000001)
        heads[0]['categories'][1]['score_float_bits'] += 1
        with self.assertRaisesRegex(ValueError, 'score, word or raw'):
            streams.decode(heads, raw, labels, True)


if __name__ == '__main__':
    unittest.main()
