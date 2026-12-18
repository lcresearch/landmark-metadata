"""Select the Table I reviewer candidate from the pinned December archive.

The exporter needs a repository checkout and the original sealed focal ZIP.
The delivered verifier needs only the selected files and Python's standard library.
"""
import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import tarfile

from verify_bundle import CONDITIONS, IMAGES, expected_members, validate_payloads

ROOT = Path(__file__).resolve().parents[2]
AREA = 'work/reviewer-package-20261218'
CALCULATIONS = 'work/aist-review-20261215'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def git_bytes(revision, path):
    return subprocess.check_output(['git', 'show', f'{revision}:{path}'], cwd=ROOT)


def collect(stream):
    """Read the original collection without extracting any path to disk."""
    files = {}
    with tarfile.open(fileobj=BytesIO(stream), mode='r:') as archive:
        for entry in archive:
            if entry.isdir() and entry.name == '.':
                continue
            name = entry.name.removeprefix('./')
            require(entry.isfile() and name and '/' not in name and '\\' not in name
                    and name not in files, 'Invalid collection member')
            files[name] = archive.extractfile(entry).read()
    return files


def build(source, output, revision='HEAD'):
    require(not output.exists(), 'Output already exists')
    revision = subprocess.check_output(
        ['git', 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}'],
        cwd=ROOT, text=True).strip()
    receipt = json.loads(git_bytes(revision, 'work/rebuild-20261215/evidence-index.json'))
    pin = receipt['portable']['focal-20261215.zip']
    require(source.stat().st_size == pin['bytes'], 'Source archive size differs')
    with source.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == pin['sha256'],
                'Source archive digest differs')

    payloads, provenance, configurations = {}, {}, []

    def add(path, data, kind, origin):
        require(path not in payloads, 'Duplicate selected path')
        payloads[path] = data
        provenance[path] = dict(sha256=sha256(data).hexdigest(), bytes=len(data),
                                source=dict(kind=kind, path=origin))

    def add_code(target, path):
        add(target, git_bytes(revision, path), 'repository', path)

    add_code('README.md', AREA + '/BUNDLE_README.md')
    add_code('code/verify_bundle.py', AREA + '/verify_bundle.py')
    for name in ('compare_returns.py', 'crosscheck_streams.py', 'score_order.py'):
        add_code('code/' + name, CALCULATIONS + '/' + name)
    add_code('data/identities.json', 'docs/reproduction/inputs.json')
    paper_path = CALCULATIONS + '/manuscript/paper.tex'
    paper = git_bytes(revision, paper_path)

    with ZipFile(source) as archive:
        index = json.loads(archive.read('index.json'))['files']

        def read(name):
            digest = index[name]
            data = archive.read('objects/' + digest)
            require(sha256(data).hexdigest() == digest, 'Source object digest differs')
            if name in receipt['selected_portable_members']:
                require(digest == receipt['selected_portable_members'][name]['sha256'],
                        'Selected source receipt differs')
            return data

        references = {'reference.txt': 'F11-explicit-class-order',
                      'lite-card.md': 'F07-pinned-lite-card',
                      'parent-card.md': 'F10-pinned-parent-card'}
        for target, identifier in references.items():
            origin = f'refs2/{identifier}/body'
            add('data/' + target, read(origin), 'focal', origin)
        for name in IMAGES:
            origin = f'inputs/inputs/{name}-input.rgb'
            add('data/' + name + '-input.rgb', read(origin), 'focal', origin)
        for consumer in ('wrapper', 'task'):
            for condition in CONDITIONS:
                base = f'focal/round/P2/executions/primary/{consumer}/{condition}/'
                origin = base + 'logs/evidence-tar.stdout'
                data = read(origin)
                members = collect(data)
                require(set(members) == set(expected_members(consumer, condition)),
                        'Unexpected device file coverage')
                identities = {}
                for name, body in sorted(members.items()):
                    device_path = base + 'device/' + name
                    require(body == read(device_path), 'Collection and device copies differ')
                    identities[name] = dict(sha256=index[device_path], bytes=len(body),
                                            source_path=device_path)
                target = f'data/{consumer}/{condition}.tar'
                add(target, data, 'focal', origin)
                configurations.append(dict(consumer=consumer, condition=condition,
                                            path=target, members=identities))

    builder_path = AREA + '/build_bundle.py'
    builder_bytes = Path(__file__).read_bytes()
    require(builder_bytes == git_bytes(revision, builder_path),
            'Exporter bytes differ from the recorded source revision')
    manifest = dict(
        format='landmark-table-i-review-v1',
        source_archive=dict(name='focal-20261215.zip', sha256=pin['sha256'], bytes=pin['bytes']),
        source_revision=revision,
        manuscript=dict(path=paper_path, sha256=sha256(paper).hexdigest(), bytes=len(paper)),
        files=provenance, collections=configurations,
    )
    payloads['manifest.json'] = encoded(manifest)
    payloads['SHA256SUMS'] = ''.join(
        f'{sha256(body).hexdigest()}  {name}\n'
        for name, body in sorted(payloads.items())).encode()
    validate_payloads(payloads)

    with output.open('xb') as sink:
        output.chmod(0o600)
        with ZipFile(sink, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for name, body in sorted(payloads.items()):
                entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100600 << 16
                entry.compress_type = ZIP_DEFLATED
                archive.writestr(entry, body, compress_type=ZIP_DEFLATED, compresslevel=9)
    with output.open('rb') as stream:
        digest = file_digest(stream, 'sha256').hexdigest()
    return dict(archive=output.name, sha256=digest, bytes=output.stat().st_size,
                payload_files=len(payloads), uncompressed_bytes=sum(map(len, payloads.values())),
                manifest_sha256=sha256(payloads['manifest.json']).hexdigest(),
                source_revision=revision, source_archive_sha256=pin['sha256'],
                new_inference=False, publication_status='PRIVATE_CANDIDATE',
                reviewer_access='PENDING', human_verification='PENDING')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--revision', default='HEAD', help='Frozen repository source revision')
    args = parser.parse_args()
    print(json.dumps(build(args.focal_zip, args.output, args.revision), indent=2, allow_nan=False))
