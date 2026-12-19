"""Synthetic T15 regressions. No private archive is required."""
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch


AREA = Path(__file__).resolve().parents[1] / 'work/reviewer-package-20261218'
with patch.object(sys, 'path', [str(AREA), *sys.path]):
    import inspect_candidate as inspect


class ReviewerPrivacyTests(unittest.TestCase):
    def test_reject_before_parsing_unpinned_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'example'
            path.write_bytes(b'not a candidate')
            with patch.object(inspect, 'ZipFile') as reader:
                with self.assertRaisesRegex(ValueError, 'frozen T12'):
                    inspect.load_candidate(path)
                reader.assert_not_called()

    def test_text_markers_report_only_counts(self):
        texts = ['/home/example/notes /workspace/example/log example@example.org',
                 'https://example.org/?X-Amz-Signature=example',
                 'https://example.org/?format=example']
        self.assertEqual(inspect.text_counts(texts),
                         dict(local_path_prefix=2, email_like=1,
                              url_with_query=2, credential_marker=1))

    def test_nested_labels_keep_multiplicity_and_count_stacks_at_both_levels(self):
        def rows(names):
            return [{'label': name} for name in names]

        def device(arm, names):
            result = dict(platform='synthetic-device')
            decoded = rows(names)
            failure = dict(stack_trace='/home/example/trace')
            if arm == 'wrapper':
                result['observations'] = [failure]
            else:
                result.update(failure)
                decoded = [dict(categories=decoded)]
            return {'result.json': json.dumps(result).encode(),
                    'input-decoded.json': json.dumps(decoded).encode()}

        streams = {('wrapper', 'example'): device('wrapper', 'abb'),
                   ('task', 'example'): device('task', 'baa')}
        payloads = {'data/reference.txt': b'background\na\na\nb\n'}
        for (arm, _), stream in streams.items():
            buf = BytesIO()
            with tarfile.open(fileobj=buf, mode='w') as archive:
                for name, body in stream.items():
                    item = tarfile.TarInfo(name)
                    item.uname = arm
                    item.size = len(body)
                    archive.addfile(item, BytesIO(body))
            payloads[arm + '.tar'] = buf.getvalue()
        report = inspect.inventory(payloads, streams)
        self.assertEqual(report['tar_headers'], 4)
        self.assertEqual(report['owner_pairs'], 2)
        self.assertEqual(report['device_matches']['local_path_prefix'], 2)
        self.assertEqual(report['stack_traces'], 2)
        self.assertEqual(report['label_fields'], 6)
        self.assertEqual(report['lists_matching_reference_multiset'], 1)
        self.assertNotIn('synthetic-device', json.dumps(report))
        self.assertNotIn('example', json.dumps(report))
