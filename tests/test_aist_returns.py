"""Regression tests for the post hoc paired-list comparison."""
import importlib.util
from io import BytesIO
from pathlib import Path
import struct
import tarfile
import unittest


SPEC = importlib.util.spec_from_file_location(
    'returns', Path(__file__).resolve().parents[1] / 'work/aist-review-20261215/compare_returns.py')
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)
STREAMS = importlib.util.spec_from_file_location(
    'streams', Path(SPEC.origin).with_name('crosscheck_streams.py'))
streams = importlib.util.module_from_spec(STREAMS)
STREAMS.loader.exec_module(streams)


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

    def test_head_and_wrapper_indices_require_integers(self):
        for head in (False, 0.0):
            with self.subTest(head=head), self.assertRaisesRegex(ValueError, 'head zero'):
                reader.compare(self.wrapper, [dict(head_index=head, categories=self.task)],
                               self.raw, self.reference)
        self.wrapper[0]['category_index_field'] = -1.0
        with self.assertRaisesRegex(ValueError, 'wrapper order'):
            self.compare()

    def test_invalid_scores_even_with_matching_bits(self):
        for value in (True, False, float('inf'), float('-inf'), float('nan')):
            bits = struct.unpack('<i', struct.pack('<f', value))[0]
            self.task[0].update(score=value, score_float_bits=bits)
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'score'):
                self.compare()
        for value in (1e100, 10**400):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'float32'):
                reader.score_word(value)

    def test_wrong_raw_length(self):
        self.raw = self.raw[:-4]
        with self.assertRaisesRegex(ValueError, 'Incomplete wrapper tensor'):
            self.compare()

    def test_stream_scatter_and_duplicate_with_equal_labels(self):
        self.reference[0] = self.reference[1]
        self.task[-1]['label'] = self.reference[0]
        heads = [dict(head_index=0, categories=self.task)]
        observed, keyed = streams.decode(heads, self.raw, self.reference, True)
        self.assertEqual(observed, self.reference[::-1])
        self.assertEqual(keyed, self.reference)
        self.task[-1]['category_index_field'] = 1
        with self.assertRaisesRegex(ValueError, 'duplicate key'):
            streams.decode(heads, self.raw, self.reference, True)

    def test_stream_wrong_score_for_position(self):
        self.wrapper[12].update(score=1., score_float_bits=1065353216)
        with self.assertRaisesRegex(ValueError, 'raw output'):
            streams.decode(self.wrapper, self.raw, self.reference, False)

    def test_stream_rejects_ambiguous_result(self):
        data = BytesIO()
        with tarfile.open(fileobj=data, mode='w') as archive:
            for name in ('result.json', './result.json'):
                archive.addfile(tarfile.TarInfo(name))
        with self.assertRaisesRegex(ValueError, 'tar member'):
            streams.collected(data.getvalue())

    def test_outer_task_error_is_insufficient(self):
        data = dict(stack_trace='ImageClassifier.createFromFileAndOptions(',
                    earliest_failing_stage='model_initialization',
                    model_initialization_status='FAIL', exception_type='java.lang.IllegalStateException',
                    cause_chain=[dict(type='java.lang.IllegalStateException', message='native address'),
                                 dict(type='java.lang.IllegalArgumentException', message='other cause')])
        with self.assertRaisesRegex(ValueError, 'Task diagnosis'):
            streams.check_failure(data, True)
