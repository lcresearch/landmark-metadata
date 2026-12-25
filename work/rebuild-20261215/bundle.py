"""Make or restore a verified, deduplicated selection of run files, outside Git."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

REPO = Path(__file__).resolve().parents[2]

EXCLUDED_DIRS = {'sdk', '__pycache__', '.venv', 'venv', '.gradle', '.android',
                 '.ssh', '.aws', 'node_modules', 'system-images', 'toolchains'}
EXCLUDED_SUFFIXES = {'.keystore', '.jks', '.pem', '.key', '.p12', '.pfx', '.ppk',
                     '.keytab', '.idsig'}


def excluded(relative):
    """Apply the same credential and installation exclusions to every selection."""
    parts = tuple(p.lower() for p in relative.parts)
    name = relative.name.lower()
    return (bool(EXCLUDED_DIRS.intersection(parts)) or
            name in {'aligned.apk', 'unsigned.apk', '.env', 'id_rsa', 'id_dsa',
                     'id_ecdsa', 'id_ed25519', 'credentials'} or
            name.startswith(('.env.', 'adbkey')) or relative.suffix.lower() in EXCLUDED_SUFFIXES)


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
        if manifest.resolve() != manifest or not manifest.is_file():
            raise ValueError('Expected a regular DeepLab manifest')
        seen = set()
        for row in json.loads(manifest.read_bytes())['files']:
            name = row['path']
            rel = Path(name)
            if (not rel.parts or rel.is_absolute() or '..' in rel.parts or '\\' in name
                    or rel.as_posix() != name or rel in seen):
                raise ValueError('Invalid or duplicate sealed path')
            seen.add(rel)
            path = base / rel
            if path == manifest or path.resolve() != path or not path.is_file() or digest(path) != row['sha256']:
                raise ValueError('Bad sealed entry: ' + str(path))
            if rel.parts[0].lower() != 'gradle-download' and not excluded(path.relative_to(root)):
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
                    excluded(rel)):
                continue
            paths.add(path)
    yield from sorted(paths)


def create(root, phase, archive):
    rows = {}
    seen = set()
    # Reject an invalid selection before writing any part of an archive.
    paths = list(selection(root, phase))
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for path in paths:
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
            if args.mode == 'focal' and not any((root / 'focal/readback' / report).is_file()
                                                for report in ('p2-current.json', 'p2.json')):
                parser.error('Missing P2 readback')
        result = create(root, args.mode, archive)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
