"""Regression tests for the post hoc paired-list comparison."""
import importlib.util
from pathlib import Path
import struct
import unittest


SPEC = importlib.util.spec_from_file_location(
    'returns', Path(__file__).resolve().parents[1] / 'work/aist-review-20261215/compare_returns.py')
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


class PairedReturnsTest(unittest.TestCase):
    def setUp(self):
        self.reference = [f'label-{i}' for i in range(reader.SIZE)]
        self.wrapper = [
            dict(label=label, list_position=i, category_index_field=-1, score=0., score_float_bits=0)
            for i, label in enumerate(self.reference)
        ]
        self.task = [
            dict(label=self.reference[i], category_index_field=i, score=0., score_float_bits=0,
                 display_name='') for i in reversed(range(reader.SIZE))
        ]
        self.raw = bytes(4 * reader.SIZE)

    def compare(self):
        return reader.compare(self.wrapper, [dict(head_index=0, categories=self.task)],
                              self.raw, self.reference)

    def test_shared_change_and_unrelated_list_order(self):
        self.wrapper[2]['label'] = self.task[-3]['label'] = 'changed'
        result = self.compare()
        self.assertEqual(result['iteration_label_differences'], reader.SIZE)
        self.assertEqual(result['aligned_label_differences'], 0)
        self.assertEqual(result['wrapper_reference_differences'], 1)
        self.assertEqual(result['task_reference_differences'], 1)
        self.assertTrue(result['top_label_matches_reference'])

    def test_task_only_change_and_signed_zero(self):
        self.task[0].update(label='other', score=-0., score_float_bits=-(1 << 31))
        result = self.compare()
        self.assertEqual(result['aligned_score_word_differences'], 1)
        self.assertEqual(result['aligned_label_differences'], 1)
        self.assertEqual(result['wrapper_reference_differences'], 0)
        self.assertEqual(result['task_reference_differences'], 1)

    def test_duplicate_and_truncated_keys(self):
        self.task[0]['category_index_field'] = 0
        with self.assertRaisesRegex(ValueError, 'Invalid Task index'):
            self.compare()
        self.task.pop(0)
        with self.assertRaisesRegex(ValueError, 'Incomplete category coverage'):
            self.compare()

    def test_wrapper_raw_and_category_words_must_agree(self):
        self.raw = struct.pack('<f', 1.) + self.raw[4:]
        with self.assertRaisesRegex(ValueError, 'Wrapper raw'):
            self.compare()

    def test_score_and_word_must_agree(self):
        self.task[18]['score'] = 1.
        with self.assertRaisesRegex(ValueError, 'Inconsistent score'):
            self.compare()
