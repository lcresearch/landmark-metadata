"""Readback must verify both the outer receipt and every logical file."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile


SPEC = importlib.util.spec_from_file_location(
    'bundle', Path(__file__).resolve().parents[1] / 'work/rebuild-20261215/bundle.py')
bundle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bundle)


class BundleTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.archive = self.dir / 'bundle.zip'
        self.dest = self.dir / 'moved'

    def test_shared_content_and_exclusions(self):
        source = self.dir / 'source'
        for filename in ['inputs/A', 'inputs/B', 'focal/round/P2/sdk/blob',
                         'focal/round/P2/research.keystore', 'focal/round/P2/build/unsigned.apk']:
            path = source / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'shared')
        report = bundle.create(source, 'focal', self.archive)
        self.assertEqual((report['unique_files'], report['files']), (1, 2))
        with self.assertRaises(ValueError):
            bundle.restore(self.archive, self.dest, '0' * 64)
        self.assertFalse(self.dest.exists())
        bundle.restore(self.archive, self.dest, report['sha256'])
        for name in ['A', 'B']:
            self.assertEqual((self.dest / 'inputs' / name).read_bytes(), b'shared')
        with self.assertRaises(FileExistsError):
            bundle.restore(self.archive, self.dest, report['sha256'])

    def test_bad_member_despite_valid_outer_digest(self):
        key = '0' * 64
        with zipfile.ZipFile(self.archive, 'x') as z:
            z.writestr('index.json', json.dumps({'files': {'input': key}}))
            z.writestr('objects/' + key, b'unexpected')
        with self.assertRaisesRegex(ValueError, 'Member differs'):
            bundle.restore(self.archive, self.dest, bundle.digest(self.archive))

    def test_deep_manifest_checked_and_redirect_record_excluded(self):
        base = self.dir / 'deep'
        (base / 'gradle-download').mkdir(parents=True)
        files = []
        for name in ('model', 'gradle-download/attempt-1.json'):
            (base / name).write_bytes(b'fixture')
            files.append({'path': name, 'sha256': bundle.digest(base / name)})
        manifest = base / 'selected-evidence-manifest.json'
        manifest.write_text(json.dumps({'files': files}))
        self.assertEqual(list(bundle.selection(self.dir, 'deep')), [base / 'model', manifest])
        (base / 'model').write_bytes(b'drift')
        with self.assertRaisesRegex(ValueError, 'Bad sealed entry'):
            list(bundle.selection(self.dir, 'deep'))

    def test_invalid_relative_path(self):
        with zipfile.ZipFile(self.archive, 'x') as z:
            z.writestr('index.json', json.dumps({'files': {'../outside': 'key'}}))
            z.writestr('objects/key', b'unexpected')
        with self.assertRaisesRegex(ValueError, 'Invalid relative path'):
            bundle.restore(self.archive, self.dest, bundle.digest(self.archive))
        self.assertFalse((self.dir / 'outside').exists())


class AssociationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            'associations', Path(SPEC.origin).with_name('associations.py'))
        cls.reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.reader)

    def setUp(self):
        import struct
        self.labels = [f'item-{i}' for i in range(1000)]
        self.labels[111] = self.labels[110]
        self.raw = struct.pack('<1000f', *range(1000))
        self.decoded = [dict(list_position=i, category_index_field=-1, score_float_bits=bits,
                             label=self.labels[i]) for i, bits in enumerate(struct.unpack('<1000I', self.raw))]

    def test_display_comparison_is_by_position_even_for_duplicates(self):
        shifted = self.labels[1:] + self.labels[:1]
        for i, entry in enumerate(self.decoded):
            entry['label'] = shifted[i]
        result = self.reader.review_scores(self.raw, self.decoded, shifted, self.labels)
        self.assertEqual(result['matching_reference_positions'], 1)
        self.assertEqual(result['top5'][0], {'label': 'item-0', 'score': 999, 'position': 999})

    def test_mismatched_index_score_or_resource_rejected_outside_top_five(self):
        for field, value in [('category_index_field', 1), ('list_position', 43),
                             ('label', 'different'), ('score_float_bits', 0)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                decoded = self.decoded.copy()
                decoded[42] = {**decoded[42], field: value}
                self.reader.review_scores(self.raw, decoded, self.labels, self.labels)
