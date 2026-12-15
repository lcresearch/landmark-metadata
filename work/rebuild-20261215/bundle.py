"""Make or restore a verified, deduplicated selection of run files, outside Git."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

REPO = Path(__file__).resolve().parents[2]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def selection(root, phase):
    # Keep final packages and actual invocations, not duplicate APK build intermediates.
    common = ['focal/PROTOCOL.md', 'focal/corpus/scripts/**', 'sourcecheck/*',
              'focal/android/prerequisites/android-getprop.*', 'refs2/reference-recovery.json',
              'refs/reference-recovery.json', 'refs/I06-tfhub-lite-model/acquisition.json',
              'refs/I06-tfhub-lite-model/curl.stderr', 'refs2/*/acquisition.json',
              'focal/android/*.md', 'focal/android/SOURCE_PROVENANCE.json', 'focal/provenance/**', 'inputs/**', 'refs2/*/body',
              'focal/p3-core/**', 'focal/android/scripts/**',
              'focal/android/prerequisites/*.json', 'focal/android/prerequisites/functional*',
              'focal/stages/**']
    for exp in (['E1'] if phase == 'E1' else ['E1', 'E2']):
        common.append('focal/android/' + exp + '/**')
    if phase == 'focal':
        common += ['focal/android/commands-executed.sh', 'focal/round/**', 'focal/readback/**', 'focal/android/*audit*.json']
    if phase == 'deep':
        # Use the sealed selection, omitting the acquisition record with a signed URL.
        base = root / 'deep'
        manifest = base / 'selected-evidence-manifest.json'
        for row in json.loads(manifest.read_bytes())['files']:
            path = base / row['path']
            if not path.resolve().is_relative_to(base) or path.resolve() != path or digest(path) != row['sha256']:
                raise ValueError('Bad sealed entry: ' + str(path))
            if not row['path'].startswith('gradle-download/'):
                yield path
        yield manifest
        return
    paths = set()
    for pattern in common:
        pattern = pattern + '/*' if pattern.endswith('/**') else pattern
        for path in root.glob(pattern):
            rel = path.relative_to(root)
            if phase == 'E1' and len(rel.parts) >= 3 and rel.parts[:2] == ('focal', 'stages'):
                if rel.parts[2].startswith(('p2-', 'e2-')):
                    continue
            if (path.is_symlink() or not path.is_file() or path.resolve() != path or
                    'sdk' in rel.parts or '__pycache__' in rel.parts or
                    path.name in {'aligned.apk', 'unsigned.apk'} or
                    path.suffix in {'.keystore', '.idsig'}):
                continue
            paths.add(path)
    yield from sorted(paths)


def create(root, phase, archive):
    rows = {}
    seen = set()
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for path in selection(root, phase):
            key = digest(path)
            rows[path.relative_to(root).as_posix()] = key
            if key not in seen:
                z.write(path, 'objects/' + key)
                if digest(path) != key:
                    raise ValueError('File changed during packaging: ' + str(path))
                seen.add(key)
        z.writestr('index.json', json.dumps({'stage': phase, 'root': str(root),
                   'files': rows}, sort_keys=True, indent=2))
    return {'sha256': digest(archive), 'bytes': archive.stat().st_size,
            'files': len(rows), 'unique_files': len(seen), 'stage': phase}


def restore(archive, target, expected):
    if digest(archive) != expected:
        raise ValueError('Archive digest differs from receipt')
    with zipfile.ZipFile(archive) as z:
        index = json.loads(z.read('index.json'))
        files = index['files']
        members = {'index.json'} | {'objects/' + key for key in files.values()}
        if len(z.namelist()) != len(members) or set(z.namelist()) != members:
            raise ValueError('Missing, duplicate or extra member')
        target.mkdir(parents=True, exist_ok=False)
        for name, key in files.items():
            relative = Path(name)
            if relative.is_absolute() or '..' in relative.parts or str(relative) != name:
                raise ValueError('Invalid relative path')
            path = target / relative
            path.parent.mkdir(exist_ok=True, parents=True)
            with z.open('objects/' + key) as src, path.open('xb') as out:
                shutil.copyfileobj(src, out)
            if digest(path) != key:
                raise ValueError('Member differs: ' + name)
        return {'stage': index['stage'], 'recorded_root': index['root'],
                'files_verified': len(files), 'sha256': expected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['E1', 'focal', 'deep', 'restore'])
    parser.add_argument('root', type=Path, help='Run root for creation, fresh destination for restore')
    parser.add_argument('archive', type=Path)
    parser.add_argument('--sha256', help='Required receipt digest for restore')
    args = parser.parse_args()
    root, archive = args.root.resolve(), args.archive.resolve()
    if root.is_relative_to(REPO) or archive.is_relative_to(REPO) or archive.is_relative_to(root):
        parser.error('Use separate external locations')
    if args.mode == 'restore':
        result = restore(archive, root, args.sha256)
    else:
        if args.mode != 'deep':
            for exp in ['E1'] if args.mode == 'E1' else ['E1', 'E2']:
                for phase in ('primary', 'replay'):
                    rows = root / 'focal/android' / exp / 'executions' / phase / 'results.json'
                    if not rows.is_file() or len(json.loads(rows.read_bytes())) != 4:
                        parser.error('Missing or incomplete phase: ' + str(rows))
            if args.mode == 'focal' and not (root / 'focal/readback/p2.json').is_file():
                parser.error('Missing P2 readback')
        result = create(root, args.mode, archive)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
