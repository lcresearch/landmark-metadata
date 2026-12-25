"""Validate, safely extract and recompute the minimal saved Table I evidence.

Python 3.11 standard library only. No inference, network or full archive needed.
Use an independently supplied ZIP digest for extraction. Internal hashes establish
saved-byte consistency, not authorship, execution provenance or model identity.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tarfile
import zipfile

sys.dont_write_bytecode = True
FORMAT = 'landmark-table-i-review-v1'
CONDITIONS = ('original', 'description_control', 'label_deletion',
              'label_permutation', 'restoration')
IMAGES = ('gray127', 'rgb_pattern')
ARMS = ('wrapper', 'task')
MAX_FILE = 4 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
P2 = 'focal/round/P2/executions/primary'
SOURCE_PATHS = {
    'README.md': {'kind': 'repository',
                  'path': 'work/reviewer-package-20261218/BUNDLE_README.md'},
    'code/verify_bundle.py': {'kind': 'repository',
                              'path': 'work/reviewer-package-20261218/verify_bundle.py'},
    'data/identities.json': {'kind': 'repository', 'path': 'docs/reproduction/inputs.json'},
}
for _name in ('compare_returns', 'crosscheck_streams', 'score_order'):
    SOURCE_PATHS[f'code/{_name}.py'] = {
        'kind': 'repository', 'path': f'work/aist-review-20261215/{_name}.py'}
for _name, _reference in [('reference.txt', 'F11-explicit-class-order'),
                           ('lite-card.md', 'F07-pinned-lite-card'),
                           ('parent-card.md', 'F10-pinned-parent-card')]:
    SOURCE_PATHS[f'data/{_name}'] = {'kind': 'focal', 'path': f'refs2/{_reference}/body'}
for _image in IMAGES:
    SOURCE_PATHS[f'data/{_image}-input.rgb'] = {
        'kind': 'focal', 'path': f'inputs/inputs/{_image}-input.rgb'}
for _arm in ARMS:
    for _condition in CONDITIONS:
        SOURCE_PATHS[f'data/{_arm}/{_condition}.tar'] = {
            'kind': 'focal',
            'path': f'{P2}/{_arm}/{_condition}/logs/evidence-tar.stdout'}
PAYLOAD_PATHS = frozenset(SOURCE_PATHS)
ALL_PATHS = PAYLOAD_PATHS | {'manifest.json', 'SHA256SUMS'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def loads(data):
    def reject(value):
        raise ValueError(f'Nonfinite JSON number: {value}')
    def number(value):
        parsed = float(value)
        require(math.isfinite(parsed), 'Nonfinite JSON number')
        return parsed
    return json.loads(data, object_pairs_hook=_object, parse_constant=reject,
                      parse_float=number)


def safe_path(name):
    require(isinstance(name, str) and 0 < len(name) < 256
            and '\\' not in name and ':' not in name
            and all(32 <= ord(c) < 127 for c in name), 'Unsafe path')
    path = PurePosixPath(name)
    require(not path.is_absolute() and str(path) == name
            and all(part not in ('', '.', '..') for part in name.split('/')), 'Unsafe path')
    return name


def _keys(value, expected, label):
    require(type(value) is dict and set(value) == set(expected), f'{label}: fields')


def _hash_record(record, data=None):
    require(isinstance(record.get('sha256'), str)
            and re.fullmatch('[0-9a-f]{64}', record['sha256']) is not None,
            'Invalid SHA-256')
    require(type(record.get('bytes')) is int and record['bytes'] >= 0, 'Invalid byte count')
    if data is not None:
        require(len(data) == record['bytes'] and digest(data) == record['sha256'],
                'Size or SHA-256 mismatch')


def expected_members(consumer, condition):
    require(consumer in ARMS and condition in CONDITIONS, 'Unknown collection')
    names = {'result.json'}
    if consumer == 'task' and condition == 'label_deletion':
        return names
    for image in IMAGES:
        names.add(image + '-input.rgb')
        if consumer == 'wrapper':
            names.add(image + '-output-0.f32')
        if condition != 'label_deletion':
            names.add(image + '-decoded.json')
    return names


def collected(data, expected):
    """Read only bounded, original regular tar members, without extracting."""
    result, roots = {}, 0
    require(len(data) <= MAX_FILE and len(data) % 512 == 0, 'Tar size')
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
        for member in archive:
            require(not member.pax_headers and member.offset_data == member.offset + 512,
                    'Unexpected tar extension')
            if member.isdir() and member.name == '.':
                roots += 1
                require(roots == 1 and member.size == 0, 'Duplicate tar root')
                continue
            name = member.name.removeprefix('./')
            require(member.name == './' + name and member.type == tarfile.REGTYPE
                    and not member.issparse() and 0 <= member.size <= MAX_FILE,
                    'Unsafe tar member')
            safe_path(name)
            require('/' not in name and name in expected and name not in result,
                    'Unexpected or duplicate tar member')
            result[name] = archive.extractfile(member).read()
            require(len(result[name]) == member.size, 'Truncated tar member')
        # tarfile stops at the first end record; reject a concealed second archive.
        require(not any(data[archive.offset:]), 'Nonzero trailing tar data')
    require(roots == 1 and set(result) == set(expected), 'Incomplete tar collection')
    return result


def validate_payloads(payloads):
    """Validate all archive bytes and return manifest and collected device files.

    This performs no imports of bundled executable code and no filesystem writes.
    The returned manifest records declarations about omitted source artifacts.
    """
    require(type(payloads) is dict and set(payloads) == ALL_PATHS, 'Incomplete or extra payloads')
    require(all(type(v) is bytes and len(v) <= MAX_FILE for v in payloads.values())
            and sum(map(len, payloads.values())) <= MAX_TOTAL, 'Payload size bound')
    manifest = loads(payloads['manifest.json'])
    _keys(manifest, ('format', 'source_archive', 'source_revision', 'manuscript',
                     'files', 'collections'), 'Manifest')
    require(manifest['format'] == FORMAT, 'Unknown bundle format')
    _keys(manifest['source_archive'], ('name', 'sha256', 'bytes'), 'Source archive')
    require(manifest['source_archive']['name'] == 'focal-20261215.zip', 'Source archive name')
    _hash_record(manifest['source_archive'])
    require(isinstance(manifest['source_revision'], str)
            and re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}', manifest['source_revision']) is not None,
            'Source revision')
    _keys(manifest['manuscript'], ('path', 'sha256', 'bytes'), 'Manuscript')
    require(manifest['manuscript']['path'] == 'work/aist-review-20261215/manuscript/paper.tex',
            'Manuscript path')
    _hash_record(manifest['manuscript'])
    _keys(manifest['files'], PAYLOAD_PATHS, 'Payload manifest')
    for name, meta in manifest['files'].items():
        safe_path(name)
        _keys(meta, ('sha256', 'bytes', 'source'), name)
        require(meta['source'] == SOURCE_PATHS[name], f'{name}: source mapping')
        _hash_record(meta, payloads[name])
    expected_sums = ''.join(f'{digest(payloads[name])}  {name}\n'
                            for name in sorted(ALL_PATHS - {'SHA256SUMS'})).encode('ascii')
    require(payloads['SHA256SUMS'] == expected_sums, 'SHA256SUMS mismatch')
    records = manifest['collections']
    require(type(records) is list and len(records) == len(ARMS) * len(CONDITIONS),
            'Collection count')
    collections = {}
    for record in records:
        _keys(record, ('consumer', 'condition', 'path', 'members'), 'Collection')
        arm, condition = record['consumer'], record['condition']
        expected = expected_members(arm, condition)
        key = (arm, condition)
        require(key not in collections, 'Duplicate collection')
        path = f'data/{arm}/{condition}.tar'
        require(record['path'] == path, 'Collection path')
        _keys(record['members'], expected, 'Collection manifest')
        files = collected(payloads[path], expected)
        for name, data in files.items():
            meta = record['members'][name]
            _keys(meta, ('sha256', 'bytes', 'source_path'), name)
            require(meta['source_path'] == f'{P2}/{arm}/{condition}/device/{name}',
                    'Device source mapping')
            _hash_record(meta, data)
        collections[key] = files
    return manifest, collections


def _no_symlink_ancestors(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), 'Symlink path')


def extract_archive(archive_path, destination, sha256):
    """Require absent destination and externally pinned ZIP; validate before writes."""
    archive_path, destination = Path(archive_path), Path(destination)
    _no_symlink_ancestors(destination)
    require(not destination.exists() and destination.parent.is_dir(),
            'Destination must be absent with an existing parent')
    require(isinstance(sha256, str) and re.fullmatch('[0-9a-f]{64}', sha256) is not None,
            'Expected SHA-256 required')
    require(archive_path.is_file() and archive_path.stat().st_size <= MAX_TOTAL, 'ZIP size bound')
    archive_bytes = archive_path.read_bytes()
    require(digest(archive_bytes) == sha256, 'ZIP SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        members = archive.infolist()
        require(len(members) == len(ALL_PATHS), 'ZIP member count')
        seen, total = set(), 0
        for member in members:
            name = safe_path(member.filename)
            require(name == member.orig_filename and name in ALL_PATHS and name not in seen,
                    'Unexpected or duplicate ZIP member')
            mode = member.external_attr >> 16
            require(not member.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
                    and not member.external_attr & 0x10 and not member.flag_bits & 1,
                    'ZIP member must be an unencrypted regular file')
            require(member.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    and 0 <= member.file_size <= MAX_FILE, 'ZIP size or compression')
            seen.add(name)
            total += member.file_size
        require(seen == ALL_PATHS and total <= MAX_TOTAL, 'ZIP payload set or size')
        payloads = {member.filename: archive.read(member) for member in members}
    validate_payloads(payloads)
    destination.mkdir(mode=0o700)
    try:
        for name in sorted(payloads):
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(payloads[name])
    except BaseException:
        shutil.rmtree(destination)
        raise
    return {'archive_sha256': sha256, 'files': len(payloads), 'destination': str(destination)}


def read_directory(directory):
    directory = Path(directory)
    _no_symlink_ancestors(directory)
    require(directory.is_dir(), 'Bundle directory required')
    expected_dirs = {str(p) for name in ALL_PATHS for p in PurePosixPath(name).parents
                     if str(p) != '.'}
    files, dirs = {}, set()
    for current, dirnames, filenames in os.walk(directory, followlinks=False):
        for name in dirnames + filenames:
            path = Path(current) / name
            relative = path.relative_to(directory).as_posix()
            info = path.lstat()
            require(not stat.S_ISLNK(info.st_mode), 'Symlink in bundle')
            if stat.S_ISDIR(info.st_mode):
                require(relative in expected_dirs, 'Unexpected directory')
                dirs.add(relative)
            else:
                require(stat.S_ISREG(info.st_mode) and relative in ALL_PATHS,
                        'Unexpected or nonregular file')
                require(info.st_size <= MAX_FILE, 'File size bound')
                files[relative] = path.read_bytes()
    require(dirs == expected_dirs, 'Directory set mismatch')
    return files


def calculations(code_dir):
    """Load the three readers from one directory, with dependencies first."""
    result = {}
    names = ('compare_returns', 'crosscheck_streams', 'score_order')
    previous = {name: sys.modules.get(name) for name in names}
    try:
        for name in names:
            spec = importlib.util.spec_from_file_location(name, Path(code_dir) / (name + '.py'))
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            result[name] = module
    finally:
        for name, module in previous.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module
    return result


def _indexed(items, expected, label):
    require(type(items) is list and len(items) == len(expected), label + ' count')
    result = {}
    for item in items:
        require(type(item) is dict and item.get('id') in expected and item['id'] not in result,
                label + ' identity')
        result[item['id']] = item
    return result


def review_payloads(payloads, manifest, collections, code_dir):
    modules = calculations(code_dir)
    streams, ranks = modules['crosscheck_streams'], modules['score_order']
    inventory = loads(payloads['data/identities.json'])
    models = _indexed(inventory['model_conditions'], CONDITIONS, 'Model inventory')
    inputs = _indexed(inventory['rgb_inputs'], IMAGES, 'Input inventory')
    refs = {r['id']: r['body'] for r in inventory['p3_reference_prerequisites']}
    for filename, ref in [('reference.txt', 'F11-explicit-class-order'),
                           ('lite-card.md', 'F07-pinned-lite-card'),
                           ('parent-card.md', 'F10-pinned-parent-card')]:
        item = refs[ref]
        _hash_record({'sha256': item['expected_sha256'], 'bytes': item['bytes']},
                     payloads['data/' + filename])
    background, *reference = streams.lines(payloads['data/reference.txt'])
    require(background == 'background' and len(reference) == 1000 and reference[0] == 'tench',
            'External reference background or length')
    for image in IMAGES:
        item = inputs[image]
        require(item['width'] == item['height'] == 224 and item['channels'] == 'RGB'
                and item['dtype_before_wrapper_preprocessing'] == 'UINT8', 'RGB format')
        expected = (bytes([127]) * (224 * 224 * 3) if image == 'gray127' else
                    bytes((37 * j + 17) & 255 for j in range(224 * 224 * 3)))
        actual = payloads[f'data/{image}-input.rgb']
        require(actual == expected, 'Input formula mismatch')
        _hash_record({'sha256': item['expected_sha256'], 'bytes': item['bytes']}, actual)
    devices, raw_original, decoded = set(), {}, {}
    deletion, outcomes = [], []
    for condition in CONDITIONS:
        names = reference[1:] + reference[:1] if condition == 'label_permutation' else reference
        for arm in ARMS:
            task = arm == 'task'
            files = collections[arm, condition]
            result = loads(files['result.json'])
            model = models[condition]['primary_model']
            require(result['variant'] == condition and result['interface'] == streams.INTERFACES[arm]
                    and result['loaded_asset_name'] == 'model.tflite'
                    and result['loaded_asset_sha256'] == model['expected_sha256']
                    and type(result['loaded_asset_bytes']) is int
                    and result['loaded_asset_bytes'] == model['bytes']
                    and result['asset_identity_status'] == 'PASS', 'Recorded asset identity')
            require(type(result['api']) is int and result['api'] == 30
                    and isinstance(result['platform'], str) and result['platform'], 'Platform')
            devices.add((result['platform'], result['api']))
            if task and condition == 'label_deletion':
                streams.check_failure(result, True)
                require(result['exception_message'] == result['cause_chain'][0]['message'],
                        'Task public exception message')
                require('categories' not in result and 'heads' not in result, 'Unexpected deletion return')
                deletion.append(dict(consumer=arm, input=None,
                                     earliest_failing_stage=result['earliest_failing_stage'],
                                     exception_type=result['exception_type'],
                                     exception_message=result['exception_message'],
                                     cause_chain=result['cause_chain'], stack_trace=result['stack_trace']))
                outcomes.append(dict(consumer=arm, condition=condition, observations=0, decoded_lists=0))
                continue
            status = 'model_initialization_status' if task else 'model_loading_status'
            require(result[status] == 'PASS' and type(result['observations']) is list
                    and [o['input'] for o in result['observations']] == list(IMAGES),
                    'Initialization or input coverage')
            if not task:
                count = 999 if condition == 'label_deletion' else 1000
                require(type(result['loaded_label_count']) is int
                        and result['loaded_label_count'] == count, 'Loaded label count')
            for obs in result['observations']:
                image = obs['input']
                rgb = files[image + '-input.rgb']
                require(rgb == payloads[f'data/{image}-input.rgb']
                        and digest(rgb) == obs['input_sha256']
                        and obs['input_preparation_status'] == 'PASS', 'Recorded input identity')
                if task:
                    require(obs['classify_inference_and_decoding_status'] == 'PASS'
                            and type(obs['head_count']) is int and obs['head_count'] == 1,
                            'Task classification')
                    raw = collections['wrapper', condition][image + '-output-0.f32']
                else:
                    raw = files[image + '-output-0.f32']
                    require(len(raw) == 4000 and obs['raw_output_bytes'] == 4000
                            and digest(raw) == obs['raw_output_sha256']
                            and obs['inference_status'] == obs['raw_output_observation_status'] == 'PASS',
                            'Wrapper raw output')
                    require(raw_original.setdefault(image, raw) == raw,
                            'Raw output differs from original')
                    if condition == 'label_deletion':
                        streams.check_failure(obs, False)
                        require(not any(key in obs for key in ('categories', 'heads', 'category_count')),
                                'Unexpected deletion return')
                        deletion.append(dict(consumer=arm, input=image,
                                             earliest_failing_stage=obs['earliest_failing_stage'],
                                             exception_type=obs['exception_type'],
                                             exception_message=obs['exception_message'],
                                             stack_trace=obs['stack_trace']))
                        continue
                    require(obs['generated_getter_status'] == 'PASS'
                            and type(obs['category_count']) is int and obs['category_count'] == 1000,
                            'Wrapper getter')
                entries = loads(files[image + '-decoded.json'])
                require(type(entries) is list, 'Decoded return must be a list')
                streams.decode(entries, raw, names, task)
                decoded[arm, condition, image] = entries
            outcomes.append(dict(consumer=arm, condition=condition, observations=2,
                                 decoded_lists=0 if condition == 'label_deletion' else 2))
    require(len(devices) == 1 and len(decoded) == 16 and len(deletion) == 3, 'Coverage or platform')
    rows = []
    for condition in ranks.CONDITIONS:
        for image in IMAGES:
            comparison = ranks.compare_ranks(decoded['wrapper', condition, image],
                                              decoded['task', condition, image],
                                              collections['wrapper', condition][image + '-output-0.f32'],
                                              reference)
            rows.append(dict(condition=condition, image=image,
                             model_sha256=models[condition]['primary_model']['expected_sha256'],
                             input_sha256=inputs[image]['expected_sha256'], **comparison))
    rank = dict(archive_sha256=manifest['source_archive']['sha256'], new_inference=False,
                post_hoc=True, scope='Successful P2 pairs only. Deletion yielded no pair.',
                order='Wrapper stable descending float32. Task as returned. Zero-based ranks.', rows=rows)
    platform, api = next(iter(devices))
    return dict(format=FORMAT, new_inference=False, post_hoc=True,
                scope='Saved-byte consistency only. No APK/model bytes, graph/build authentication, '
                      'execution-provenance authentication or human verification.',
                counts=dict(collections=len(collections), decoded_lists=len(decoded),
                            wrapper_raw_tensors=10, successful_pairs=len(rows), deletion_failures=len(deletion)),
                platform=dict(platform=platform, api=api), collections=outcomes, deletion=deletion,
                raw_outputs=dict(all_ten_match_original_per_input=True,
                                 sha256={image: digest(raw_original[image]) for image in IMAGES}), rank=rank)


def check_bundle(directory, *, announce=False):
    directory = Path(directory)
    payloads = read_directory(directory)
    manifest, collections = validate_payloads(payloads)
    # Choose readers by the verifier's own location, never by a bundle's manifest.
    # The checkout must run its maintained checks even on a historical selection.
    here = Path(__file__).resolve().parent
    if here == directory.resolve() / 'code':
        source, code_dir = 'bundled', here
    else:
        require(here.name == 'reviewer-package-20261218',
                'Run check from the source checkout or the selected bundle/code')
        source, code_dir = 'checkout', here.parent / 'aist-review-20261215'
    if announce:
        print(f'Using {source} calculation modules', file=sys.stderr)
    return review_payloads(payloads, manifest, collections, code_dir)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    extract = commands.add_parser('extract', help='Validate all bytes, then extract into absent destination')
    extract.add_argument('zip', type=Path)
    extract.add_argument('destination', type=Path)
    extract.add_argument('--sha256', required=True)
    check = commands.add_parser('check', help='Recompute the saved Table I comparisons')
    check.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        result = (extract_archive(args.zip, args.destination, args.sha256) if args.command == 'extract'
                  else check_bundle(args.directory, announce=True))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError,
            tarfile.TarError, zipfile.BadZipFile) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
