"""Synthetic archive regressions; these fixtures contain no private observations."""
from copy import deepcopy
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
import json
from pathlib import Path
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
import warnings
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location(
    'reviewer_bundle_verifier', ROOT / 'work/reviewer-package-20261218/verify_bundle.py')
verifier = module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False) + '\n').encode()


def tar_bytes(files, extra=None):
    stream = BytesIO()
    with tarfile.open(fileobj=stream, mode='w', format=tarfile.USTAR_FORMAT) as archive:
        directory = tarfile.TarInfo('.')
        directory.type = tarfile.DIRTYPE
        archive.addfile(directory)
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo('./' + name)
            info.size = len(data)
            archive.addfile(info, BytesIO(data))
        if extra is not None:
            info, data = extra
            archive.addfile(info, BytesIO(data))
    return stream.getvalue()


def seal(payloads, manifest):
    """Recompute every advertised digest so structural tests reach their target."""
    for name in verifier.PAYLOAD_PATHS:
        manifest['files'][name]['sha256'] = digest(payloads[name])
        manifest['files'][name]['bytes'] = len(payloads[name])
    payloads['manifest.json'] = encoded(manifest)
    payloads['SHA256SUMS'] = ''.join(
        digest(payloads[name]) + '  ' + name + '\n'
        for name in sorted([*verifier.PAYLOAD_PATHS, 'manifest.json'])).encode()
    return payloads


def fixture():
    """A coherent container, deliberately without meaningful scientific data."""
    payloads = {name: ('synthetic: ' + name + '\n').encode()
                for name in verifier.PAYLOAD_PATHS}
    manifest = dict(
        format='landmark-table-i-review-v1',
        source_archive=dict(name='focal-20261215.zip', sha256='1' * 64, bytes=1),
        source_revision='2' * 40,
        manuscript=dict(path='work/aist-review-20261215/manuscript/paper.tex',
                        sha256='3' * 64, bytes=1),
        files={name: dict(sha256='', bytes=0, source=deepcopy(verifier.SOURCE_PATHS[name]))
               for name in verifier.PAYLOAD_PATHS},
        collections=[])
    for arm in ('wrapper', 'task'):
        for condition in verifier.CONDITIONS:
            path = f'data/{arm}/{condition}.tar'
            files = {name: ('synthetic: ' + name + '\n').encode()
                     for name in verifier.expected_members(arm, condition)}
            base = f'focal/round/P2/executions/primary/{arm}/{condition}/device/'
            manifest['collections'].append(dict(
                consumer=arm, condition=condition, path=path,
                members={name: dict(sha256=digest(data), bytes=len(data),
                                    source_path=base + name)
                         for name, data in files.items()}))
            payloads[path] = tar_bytes(files)
    return seal(payloads, manifest), manifest


class BundleArchiveTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / 'candidate.zip'
        self.destination = self.root / 'fresh'
        self.payloads, self.manifest = fixture()

    def write_zip(self, payloads=None, extras=(), attrs=None):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(self.archive, 'w', compression=zipfile.ZIP_STORED) as archive:
                for name, data in (self.payloads if payloads is None else payloads).items():
                    info = zipfile.ZipInfo(name)
                    info.create_system = 3
                    info.external_attr = ((attrs or {}).get(name, stat.S_IFREG | 0o600)) << 16
                    archive.writestr(info, data)
                for info, data in extras:
                    archive.writestr(info, data)
        return digest(self.archive.read_bytes())

    def reject_archive(self, **kwargs):
        pin = self.write_zip(**kwargs)
        with self.assertRaises((ValueError, zipfile.BadZipFile, tarfile.TarError)):
            verifier.extract_archive(self.archive, self.destination, pin)
        self.assertFalse(self.destination.exists(), 'Rejected archives must write nothing')

    def test_complete_container_extracts_exact_bytes(self):
        pin = self.write_zip()
        verifier.extract_archive(self.archive, self.destination, pin)
        actual = {p.relative_to(self.destination).as_posix(): p.read_bytes()
                  for p in self.destination.rglob('*') if p.is_file()}
        self.assertEqual(actual, self.payloads)

    def test_wrong_outer_digest_is_rejected_before_writes(self):
        self.write_zip()
        with self.assertRaises(ValueError):
            verifier.extract_archive(self.archive, self.destination, '0' * 64)
        self.assertFalse(self.destination.exists())

    def test_existing_destination_is_never_overwritten(self):
        pin = self.write_zip()
        self.destination.mkdir()
        sentinel = self.destination / 'keep.txt'
        sentinel.write_bytes(b'preserve me')
        with self.assertRaises((ValueError, FileExistsError)):
            verifier.extract_archive(self.archive, self.destination, pin)
        self.assertEqual(list(self.destination.iterdir()), [sentinel])
        self.assertEqual(sentinel.read_bytes(), b'preserve me')

    def test_dangling_destination_symlink_is_rejected(self):
        pin = self.write_zip()
        absent = self.root / 'absent'
        self.destination.symlink_to(absent)
        with self.assertRaises((ValueError, FileExistsError)):
            verifier.extract_archive(self.archive, self.destination, pin)
        self.assertTrue(self.destination.is_symlink())
        self.assertFalse(absent.exists())

    def test_destination_parent_symlink_is_rejected(self):
        pin = self.write_zip()
        outside = self.root / 'outside'
        outside.mkdir()
        linked = self.root / 'linked'
        linked.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            verifier.extract_archive(self.archive, linked / 'fresh', pin)
        self.assertEqual(list(outside.iterdir()), [])

    def test_duplicate_zip_member_is_rejected(self):
        self.reject_archive(extras=[('README.md', self.payloads['README.md'])])

    def test_unsafe_zip_names_are_rejected(self):
        for name in ('../escape', '/absolute', 'data/../../escape', 'data\\escape',
                     'C:/escape', './README.md', 'data//extra', 'data/./extra'):
            with self.subTest(name=name):
                self.reject_archive(extras=[(name, b'unsafe')])
        self.assertFalse((self.root / 'escape').exists())

    def test_directory_zip_member_is_rejected(self):
        self.reject_archive(extras=[('empty/', b'')])

    def test_zip_symlink_is_rejected_even_when_digest_matches(self):
        self.reject_archive(attrs={'README.md': stat.S_IFLNK | 0o777})

    def test_zip_special_file_is_rejected(self):
        self.reject_archive(attrs={'README.md': stat.S_IFIFO | 0o600})

    def test_missing_and_extra_zip_members_are_rejected(self):
        missing = dict(self.payloads)
        del missing['README.md']
        self.reject_archive(payloads=missing)
        self.reject_archive(extras=[('unexpected.txt', b'extra')])

    def test_payload_hash_mismatch_rejects_whole_archive(self):
        self.payloads['data/task/restoration.tar'] += b'corrupt'
        self.reject_archive()

    def test_member_size_mismatch_rejects_whole_archive(self):
        self.manifest['files']['README.md']['bytes'] += 1
        self.payloads['manifest.json'] = encoded(self.manifest)
        self.payloads['SHA256SUMS'] = self.payloads['SHA256SUMS'].replace(
            next(line.split(b'  ')[0] for line in self.payloads['SHA256SUMS'].splitlines()
                 if line.endswith(b'  manifest.json')),
            digest(self.payloads['manifest.json']).encode())
        self.reject_archive()

    def test_checksum_file_must_cover_exact_inventory_once(self):
        original = self.payloads['SHA256SUMS']
        for replacement in (original + original.splitlines(keepends=True)[0],
                            b''.join(original.splitlines(keepends=True)[1:]),
                            original + b'0' * 64 + b'  unexpected.txt\n'):
            with self.subTest(replacement=replacement[-90:]):
                self.payloads['SHA256SUMS'] = replacement
                self.reject_archive()

    def test_checksum_file_must_match_payloads_and_manifest(self):
        self.payloads['SHA256SUMS'] = b'0' * 64 + self.payloads['SHA256SUMS'][64:]
        self.reject_archive()

    def test_zip_crc_corruption_is_rejected_before_writes(self):
        self.write_zip()
        with zipfile.ZipFile(self.archive) as archive:
            member = archive.getinfo('README.md')
            offset = member.header_offset + 30 + len(member.filename.encode()) + len(member.extra)
        corrupt = bytearray(self.archive.read_bytes())
        corrupt[offset] ^= 1
        self.archive.write_bytes(corrupt)
        with self.assertRaises((ValueError, zipfile.BadZipFile)):
            verifier.extract_archive(self.archive, self.destination, digest(corrupt))
        self.assertFalse(self.destination.exists())

    def replace_tar(self, condition='original', arm='wrapper', mutate=None, extra=None):
        collection = next(c for c in self.manifest['collections']
                          if c['consumer'] == arm and c['condition'] == condition)
        files = {name: ('synthetic: ' + name + '\n').encode()
                 for name in verifier.expected_members(arm, condition)}
        if mutate is not None:
            mutate(files)
        self.payloads[collection['path']] = tar_bytes(files, extra=extra)
        seal(self.payloads, self.manifest)

    def test_tar_duplicate_member_is_rejected(self):
        info = tarfile.TarInfo('./result.json')
        info.size = 2
        self.replace_tar(extra=(info, b'{}'))
        self.reject_archive()

    def test_tar_unsafe_paths_and_links_are_rejected(self):
        for name, kind in (('../escape', tarfile.REGTYPE),
                           ('/absolute', tarfile.REGTYPE),
                           ('./nested/file', tarfile.REGTYPE),
                           ('./link', tarfile.SYMTYPE),
                           ('./hardlink', tarfile.LNKTYPE),
                           ('./pipe', tarfile.FIFOTYPE)):
            with self.subTest(name=name, kind=kind):
                self.payloads, self.manifest = fixture()
                info = tarfile.TarInfo(name)
                info.type = kind
                info.linkname = 'result.json' if kind in (tarfile.SYMTYPE, tarfile.LNKTYPE) else ''
                self.replace_tar(extra=(info, b''))
                self.reject_archive()

    def test_tar_hidden_gnu_longname_record_is_rejected(self):
        files = {name: ('synthetic: ' + name + '\n').encode()
                 for name in verifier.expected_members('wrapper', 'original')}
        stream = BytesIO()
        with tarfile.open(fileobj=stream, mode='w', format=tarfile.GNU_FORMAT) as archive:
            root = tarfile.TarInfo('.')
            root.type = tarfile.DIRTYPE
            archive.addfile(root)
            for name, data in sorted(files.items()):
                if name == 'result.json':
                    # tarfile presents only the following regular file to its caller.
                    hidden = tarfile.TarInfo('././@LongLink')
                    hidden.type = tarfile.GNUTYPE_LONGNAME
                    hidden.size = len('./result.json') + 1
                    archive.addfile(hidden, BytesIO(b'./result.json\0'))
                info = tarfile.TarInfo('./' + name)
                info.size = len(data)
                archive.addfile(info, BytesIO(data))
        self.payloads['data/wrapper/original.tar'] = stream.getvalue()
        seal(self.payloads, self.manifest)
        self.reject_archive()

    def test_tar_member_digest_mismatch_is_rejected(self):
        self.replace_tar(mutate=lambda files: files.update({'result.json': b'changed'}))
        self.reject_archive()

    def test_tar_missing_member_is_rejected(self):
        self.replace_tar(mutate=lambda files: files.pop('gray127-decoded.json'))
        self.reject_archive()

    def test_task_deletion_must_not_have_returned_list(self):
        self.replace_tar(condition='label_deletion', arm='task',
                         mutate=lambda files: files.update({'gray127-decoded.json': b'[]'}))
        self.reject_archive()

    def test_wrapper_deletion_must_not_have_returned_list(self):
        self.replace_tar(condition='label_deletion',
                         mutate=lambda files: files.update({'gray127-decoded.json': b'[]'}))
        self.reject_archive()

    def test_collection_manifest_cannot_omit_failed_task(self):
        self.manifest['collections'] = [c for c in self.manifest['collections']
                                        if (c['consumer'], c['condition']) !=
                                        ('task', 'label_deletion')]
        seal(self.payloads, self.manifest)
        self.reject_archive()

    def test_collection_manifest_cannot_relabel_source_path(self):
        self.manifest['collections'][0]['members']['result.json']['source_path'] = 'other/result.json'
        seal(self.payloads, self.manifest)
        self.reject_archive()

    def test_duplicate_json_keys_are_rejected(self):
        self.payloads['manifest.json'] = self.payloads['manifest.json'].replace(
            b'"format": ', b'"format": "unexpected", "format": ', 1)
        self.payloads['SHA256SUMS'] = ''.join(
            digest(self.payloads[name]) + '  ' + name + '\n'
            for name in sorted([*verifier.PAYLOAD_PATHS, 'manifest.json'])).encode()
        self.reject_archive()

    def test_check_rejects_corruption_before_loading_code(self):
        pin = self.write_zip()
        verifier.extract_archive(self.archive, self.destination, pin)
        (self.destination / 'README.md').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            verifier.check_bundle(self.destination)

    def test_check_rejects_payload_symlink_before_loading_code(self):
        pin = self.write_zip()
        verifier.extract_archive(self.archive, self.destination, pin)
        target = self.root / 'outside'
        target.write_bytes(self.payloads['README.md'])
        (self.destination / 'README.md').unlink()
        (self.destination / 'README.md').symlink_to(target)
        with self.assertRaises(ValueError):
            verifier.check_bundle(self.destination)

    def test_check_rejects_extra_file_before_loading_code(self):
        pin = self.write_zip()
        verifier.extract_archive(self.archive, self.destination, pin)
        (self.destination / 'extra.txt').write_bytes(b'extra')
        with self.assertRaises(ValueError):
            verifier.check_bundle(self.destination)


WRAPPER_TRACE = """java.lang.IllegalArgumentException: Label number 999 mismatch the shape on axis 1
    at org.tensorflow.lite.support.common.internal.SupportPreconditions.checkArgument(SupportPreconditions.java:1)
    at org.tensorflow.lite.support.label.TensorLabel.<init>(TensorLabel.java:2)
    at org.tensorflow.lite.support.label.TensorLabel.<init>(TensorLabel.java:3)
    at org.example.contract.ContractModel$Outputs.getProbabilityAsCategoryList(ContractModel.java:4)
    at org.example.contract.ContractInstrumentation.onStart(ContractInstrumentation.java:5)
    at android.app.Instrumentation$InstrumentationThread.run(Instrumentation.java:6)
"""
TASK_TRACE = """java.lang.IllegalStateException: Error getting native address of native library: task_vision_jni
    at org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromLibrary(TaskJniUtils.java:1)
    at org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromFdAndOptions(TaskJniUtils.java:2)
    at org.tensorflow.lite.task.vision.classifier.ImageClassifier.createFromFileAndOptions(ImageClassifier.java:3)
    at org.example.contract.TaskInstrumentation.onStart(TaskInstrumentation.java:4)
    at android.app.Instrumentation$InstrumentationThread.run(Instrumentation.java:5)
Caused by: java.lang.IllegalArgumentException: Error occurred when initializing ImageClassifier: Got 1000 class(es) for output index 0, expected 999 according to the label map.
    at org.tensorflow.lite.task.vision.classifier.ImageClassifier.initJniWithModelFdAndOptions(Native Method)
    at org.tensorflow.lite.task.vision.classifier.ImageClassifier.access$000(ImageClassifier.java:6)
    at org.tensorflow.lite.task.vision.classifier.ImageClassifier$1.createHandle(ImageClassifier.java:7)
    at org.tensorflow.lite.task.vision.classifier.ImageClassifier$1.createHandle(ImageClassifier.java:8)
    at org.tensorflow.lite.task.core.TaskJniUtils$1.createHandle(TaskJniUtils.java:9)
    at org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromLibrary(TaskJniUtils.java:10)
    ... 4 more
"""


def semantic_fixture():
    """Generated, nonhistorical scores and labels with the real RGB formulas."""
    payloads, manifest = fixture()
    names = ['tench', *[f'synthetic-label-{i}' for i in range(1, 1000)]]
    names[11] = names[10]
    payloads['data/reference.txt'] = ('background\n' + '\n'.join(names) + '\n').encode()
    payloads['data/lite-card.md'] = b'Synthetic card: tensorflow/efficientnet/lite0/classification/1\n'
    payloads['data/parent-card.md'] = b'Synthetic card: ImageNetLabels.txt\n'
    rgb = dict(gray127=bytes([127]) * (224 * 224 * 3),
               rgb_pattern=bytes((37 * j + 17) & 255 for j in range(224 * 224 * 3)))
    inventory = dict(model_conditions=[], rgb_inputs=[], p3_reference_prerequisites=[])
    for image, data in rgb.items():
        payloads[f'data/{image}-input.rgb'] = data
        inventory['rgb_inputs'].append(dict(id=image, expected_sha256=digest(data),
                                             bytes=len(data), width=224, height=224,
                                             channels='RGB', dtype_before_wrapper_preprocessing='UINT8'))
    for name, path in (('F11-explicit-class-order', 'data/reference.txt'),
                       ('F07-pinned-lite-card', 'data/lite-card.md'),
                       ('F10-pinned-parent-card', 'data/parent-card.md')):
        inventory['p3_reference_prerequisites'].append(dict(
            id=name, body=dict(expected_sha256=digest(payloads[path]), bytes=len(payloads[path]))))
    values = [float(1000 - i) for i in range(1000)]
    raw = struct.pack('<1000f', *values)
    bits = struct.unpack('<1000i', raw)
    collections = {}
    for condition in verifier.CONDITIONS:
        labels = (names[:-1] if condition == 'label_deletion' else
                  names[1:] + names[:1] if condition == 'label_permutation' else names)
        model = dict(expected_sha256=digest(condition.encode()), bytes=1234)
        resource = ('\n'.join(labels) + '\n').encode()
        inventory['model_conditions'].append(dict(
            id=condition, primary_model=model,
            associated_file=dict(recorded_nonempty_label_count=len(labels),
                                 expected_sha256=digest(resource), bytes=len(resource))))
        for arm in ('wrapper', 'task'):
            result = dict(variant=condition, platform='synthetic-platform', api=30,
                          interface=('ContractModel.newInstance -> process -> Outputs.getProbabilityAsCategoryList'
                                     if arm == 'wrapper' else
                                     'ImageClassifier.createFromFileAndOptions -> classify(TensorImage)'),
                          loaded_asset_name='model.tflite', loaded_asset_sha256=model['expected_sha256'],
                          loaded_asset_bytes=model['bytes'], asset_identity_status='PASS')
            files = {}
            if arm == 'task' and condition == 'label_deletion':
                outer = 'Error getting native address of native library: task_vision_jni'
                cause = ('Error occurred when initializing ImageClassifier: '
                         'Got 1000 class(es) for output index 0, expected 999 according to the label map.')
                result.update(model_initialization_status='FAIL',
                              earliest_failing_stage='model_initialization',
                              exception_type='java.lang.IllegalStateException',
                              exception_message=outer,
                              cause_chain=[dict(type='java.lang.IllegalStateException', message=outer),
                                           dict(type='java.lang.IllegalArgumentException', message=cause)],
                              stack_trace=TASK_TRACE)
            else:
                result['model_loading_status' if arm == 'wrapper' else 'model_initialization_status'] = 'PASS'
                if arm == 'wrapper':
                    result['loaded_label_count'] = len(labels)
                result['observations'] = []
                for image in verifier.IMAGES:
                    files[image + '-input.rgb'] = rgb[image]
                    obs = dict(input=image, input_sha256=digest(rgb[image]), input_preparation_status='PASS')
                    result['observations'].append(obs)
                    if arm == 'wrapper':
                        files[image + '-output-0.f32'] = raw
                        obs.update(inference_status='PASS', raw_output_bytes=len(raw),
                                   raw_output_sha256=digest(raw), raw_output_observation_status='PASS')
                        if condition == 'label_deletion':
                            obs.update(generated_getter_status='FAIL', earliest_failing_stage='generated_getter',
                                       exception_type='java.lang.IllegalArgumentException',
                                       exception_message='Label number 999 mismatch the shape on axis 1',
                                       stack_trace=WRAPPER_TRACE)
                            continue
                        obs.update(generated_getter_status='PASS', category_count=1000)
                        decoded = [dict(list_position=i, category_index_field=-1, label=labels[i],
                                        score=values[i], score_float_bits=bits[i]) for i in range(1000)]
                    else:
                        obs.update(classify_inference_and_decoding_status='PASS', head_count=1)
                        decoded = [dict(head_index=0, categories=[
                            dict(category_index_field=i, display_name='', label=labels[i],
                                 score=values[i], score_float_bits=bits[i]) for i in range(1000)])]
                    files[image + '-decoded.json'] = encoded(decoded)
            files['result.json'] = encoded(result)
            collections[(arm, condition)] = files
    payloads['data/identities.json'] = encoded(inventory)
    for name in ('verify_bundle.py', 'compare_returns.py', 'crosscheck_streams.py', 'score_order.py'):
        directory = 'reviewer-package-20261218' if name == 'verify_bundle.py' else 'aist-review-20261215'
        payloads['code/' + name] = (ROOT / 'work' / directory / name).read_bytes()
    return payloads, manifest, collections


def seal_collections(payloads, manifest, collections):
    for collection in manifest['collections']:
        files = collections[(collection['consumer'], collection['condition'])]
        payloads[collection['path']] = tar_bytes(files)
        base = f"focal/round/P2/executions/primary/{collection['consumer']}/{collection['condition']}/device/"
        collection['members'] = {name: dict(sha256=digest(data), bytes=len(data), source_path=base + name)
                                 for name, data in files.items()}
    return seal(payloads, manifest)


class BundleSemanticTest(unittest.TestCase):
    write_zip = BundleArchiveTest.write_zip

    def setUp(self):
        BundleArchiveTest.setUp(self)
        self.payloads, self.manifest, self.collections = semantic_fixture()

    def check(self):
        seal_collections(self.payloads, self.manifest, self.collections)
        pin = self.write_zip()
        verifier.extract_archive(self.archive, self.destination, pin)
        return verifier.check_bundle(self.destination)

    def update_result(self, arm, condition, mutate):
        files = self.collections[(arm, condition)]
        result = json.loads(files['result.json'])
        mutate(result)
        files['result.json'] = encoded(result)

    def test_semantic_fixture_recomputes_all_eight_pairs(self):
        report = self.check()
        self.assertEqual(len(report['rank']['rows']), 8)
        self.assertFalse(report['rank']['new_inference'])
        self.assertTrue(report['rank']['post_hoc'])
        self.assertEqual({r['sorted_label_differences'] for r in report['rank']['rows']}, {0})

    def test_semantic_check_runs_in_isolated_subprocess(self):
        self.check()
        process = subprocess.run([sys.executable, '-I', '-B',
                                  str(self.destination / 'code/verify_bundle.py'),
                                  'check', str(self.destination)], cwd=self.root,
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn('Using bundled calculation modules', process.stderr)
        self.assertEqual(len(json.loads(process.stdout)['rank']['rows']), 8)
        self.assertEqual(list(self.destination.rglob('__pycache__')), [])

    def test_checkout_uses_its_own_readers_even_when_bundled_code_differs(self):
        for name in ('compare_returns', 'crosscheck_streams', 'score_order'):
            self.payloads['code/' + name + '.py'] = b'raise AssertionError("imported bundled code")'
        self.check()
        process = subprocess.run([sys.executable, '-I', '-B', SPEC.origin,
                                  'check', str(self.destination)], cwd=self.root,
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn('Using checkout calculation modules', process.stderr)
        self.assertEqual(json.loads(process.stdout)['counts']['deletion_failures'], 3)

    def test_semantic_rejects_duplicate_task_category_key(self):
        files = self.collections[('task', 'original')]
        decoded = json.loads(files['gray127-decoded.json'])
        decoded[0]['categories'][1]['category_index_field'] = 0
        files['gray127-decoded.json'] = encoded(decoded)
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_nonfinite_returned_score(self):
        files = self.collections[('wrapper', 'original')]
        decoded = json.loads(files['gray127-decoded.json'])
        decoded[0]['score'] = float('nan')
        files['gray127-decoded.json'] = json.dumps(decoded).encode()
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_overflowing_json_number(self):
        files = self.collections[('wrapper', 'original')]
        decoded = json.loads(files['gray127-decoded.json'])
        files['gray127-decoded.json'] = encoded(decoded).replace(b'"score": 1000.0', b'"score": 1e999', 1)
        with self.assertRaisesRegex(ValueError, 'Nonfinite'):
            self.check()

    def test_semantic_rejects_score_and_float_word_disagreement(self):
        files = self.collections[('wrapper', 'original')]
        decoded = json.loads(files['gray127-decoded.json'])
        decoded[0]['score'] = 2000.0
        files['gray127-decoded.json'] = encoded(decoded)
        with self.assertRaisesRegex(ValueError, 'score, word or raw'):
            self.check()

    def test_semantic_rejects_task_score_word_differing_from_wrapper_raw(self):
        files = self.collections[('task', 'original')]
        decoded = json.loads(files['gray127-decoded.json'])
        decoded[0]['categories'][0].update(score=2000.0,
                                           score_float_bits=struct.unpack('<i', struct.pack('<f', 2000.0))[0])
        files['gray127-decoded.json'] = encoded(decoded)
        with self.assertRaisesRegex(ValueError, 'score, word or raw'):
            self.check()

    def test_semantic_rejects_non_list_decoded_return(self):
        self.collections[('wrapper', 'original')]['gray127-decoded.json'] = b'{}'
        with self.assertRaisesRegex(ValueError, 'Decoded return must be a list'):
            self.check()

    def test_semantic_rejects_raw_mismatch_even_with_updated_hash(self):
        files = self.collections[('wrapper', 'label_deletion')]
        raw = files['gray127-output-0.f32'][:-4] + struct.pack('<f', 0.5)
        files['gray127-output-0.f32'] = raw
        self.update_result('wrapper', 'label_deletion', lambda result:
                           result['observations'][0].update(raw_output_sha256=digest(raw)))
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_observations_on_task_initialization_failure(self):
        self.update_result('task', 'label_deletion', lambda result: result.update(observations=[]))
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_missing_getter_failure_trace(self):
        self.update_result('wrapper', 'label_deletion', lambda result:
                           result['observations'][0].update(stack_trace='unrelated failure'))
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_wrong_getter_exception_with_expected_frames(self):
        wrong = WRAPPER_TRACE.replace('IllegalArgumentException', 'NullPointerException')
        self.update_result('wrapper', 'label_deletion', lambda result:
                           result['observations'][0].update(stack_trace=wrong))
        with self.assertRaisesRegex(ValueError, 'wrapper diagnosis'):
            self.check()

    def test_semantic_rejects_reversed_getter_frames(self):
        stack = WRAPPER_TRACE.splitlines()
        stack[2], stack[4] = stack[4], stack[2]
        self.update_result('wrapper', 'label_deletion', lambda result:
                           result['observations'][1].update(stack_trace='\n'.join(stack)))
        with self.assertRaisesRegex(ValueError, 'wrapper getter frames'):
            self.check()

    def test_semantic_rejects_task_header_disagreeing_with_outer_message(self):
        wrong = TASK_TRACE.replace('task_vision_jni', 'unrelated')
        self.update_result('task', 'label_deletion', lambda result: result.update(stack_trace=wrong))
        with self.assertRaisesRegex(ValueError, 'Task diagnosis'):
            self.check()

    def test_semantic_rejects_wrong_nested_task_exception_with_expected_text(self):
        wrong = TASK_TRACE.replace('IllegalArgumentException', 'NullPointerException')
        self.update_result('task', 'label_deletion', lambda result: result.update(stack_trace=wrong))
        with self.assertRaisesRegex(ValueError, 'Task cause header'):
            self.check()

    def test_semantic_rejects_native_frame_before_cause(self):
        stack = TASK_TRACE.splitlines()
        stack[6], stack[7] = stack[7], stack[6]
        self.update_result('task', 'label_deletion', lambda result: result.update(stack_trace='\n'.join(stack)))
        with self.assertRaisesRegex(ValueError, 'Task construction frames'):
            self.check()

    def test_semantic_rejects_reordered_task_cause_frames(self):
        stack = TASK_TRACE.splitlines()
        stack[7], stack[8] = stack[8], stack[7]
        self.update_result('task', 'label_deletion', lambda result: result.update(stack_trace='\n'.join(stack)))
        with self.assertRaisesRegex(ValueError, 'Task cause frames'):
            self.check()

    def test_semantic_rejects_wrong_consumer_identity(self):
        self.update_result('wrapper', 'original', lambda result:
                           result.update(interface='ImageClassifier.createFromFileAndOptions -> classify(TensorImage)'))
        with self.assertRaisesRegex(ValueError, 'Recorded asset identity'):
            self.check()

    def test_semantic_rejects_missing_initialization_failure_trace(self):
        self.update_result('task', 'label_deletion', lambda result: result.update(stack_trace='unrelated failure'))
        with self.assertRaisesRegex(ValueError, 'Task stage'):
            self.check()

    def test_semantic_rejects_wrong_api_level(self):
        self.update_result('task', 'original', lambda result: result.update(api=29))
        with self.assertRaisesRegex(ValueError, 'Platform'):
            self.check()

    def test_semantic_rejects_wrong_input_formula_even_with_updated_inventory(self):
        rgb = b'\0' * len(self.payloads['data/gray127-input.rgb'])
        self.payloads['data/gray127-input.rgb'] = rgb
        inventory = json.loads(self.payloads['data/identities.json'])
        next(item for item in inventory['rgb_inputs'] if item['id'] == 'gray127')['expected_sha256'] = digest(rgb)
        self.payloads['data/identities.json'] = encoded(inventory)
        for (arm, condition), files in self.collections.items():
            if arm == 'task' and condition == 'label_deletion':
                continue
            files['gray127-input.rgb'] = rgb
            self.update_result(arm, condition, lambda result:
                               result['observations'][0].update(input_sha256=digest(rgb)))
        with self.assertRaisesRegex(ValueError, 'Input formula mismatch'):
            self.check()

    def test_semantic_rejects_asset_identity_disagreement(self):
        self.update_result('task', 'original', lambda result: result.update(loaded_asset_sha256='0' * 64))
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_platform_disagreement(self):
        self.update_result('task', 'original', lambda result: result.update(platform='another platform'))
        with self.assertRaises(ValueError):
            self.check()

    def test_semantic_rejects_wrong_loaded_label_count(self):
        self.update_result('wrapper', 'label_deletion', lambda result: result.update(loaded_label_count=1000))
        with self.assertRaises(ValueError):
            self.check()


if __name__ == '__main__':
    unittest.main()
