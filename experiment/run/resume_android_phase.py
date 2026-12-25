"""Resume E1/E2 transport collection, preserving interrupted attempts and provenance.

Collector directories are immutable. Publish a copy for the original auditor.
Never retry a complete observation, including an unexpected scientific failure.
"""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[2]


def publish(path, value):
    """A reader sees the old JSON or the complete replacement."""
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', delete=False) as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')
    Path(stream.name).replace(path)


def hashes(folder):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError('Expected a regular collection directory: ' + str(folder))
    result = {}
    for path in folder.rglob('*'):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError('Nonregular attempt entry: ' + str(path))
        if path.is_file():
            result[str(path.relative_to(folder))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def complete(row, folder):
    device = folder / 'device/result.json'
    if row.get('observed') is None:
        stream = folder / 'logs/evidence-tar.stdout'
        if device.exists() or (stream.exists() and stream.stat().st_size):
            raise ValueError('Unresolved collection evidence: ' + str(folder))
        return False
    code = row.get('instrumentation_exit_code')
    if (type(code) is not int or code != 0 or not device.is_file() or
            row['observed'].get('variant') != row['variant'] or
            json.loads(device.read_bytes()) != row['observed']):
        raise ValueError('Collected device record differs from controller or transport incomplete')
    return True


def attempt_row(source, variant, static):
    """Absence of a summary cannot invalidate device evidence saved just before it."""
    results = source / 'results.json'
    if not results.exists():
        complete({}, source / variant)
        return None
    rows = json.loads(results.read_bytes())
    if len(rows) != 1:
        raise ValueError('Expected one condition per collector attempt')
    row = rows[0]
    experiment = source.parents[1].name
    if (row.get('variant') != variant or row.get('experiment_id') != experiment or
            row.get('execution_run') != source.name or
            row.get('variant_sha256') != static['variant_sha256']):
        raise ValueError('Wrong collector condition: ' + str(source))
    if not complete(row, source / variant):
        return None
    expected = f'{experiment}/executions/{source.name}/{variant}'
    if row.get('artifact_paths', {}).get('execution') != expected or row.get('harness_exception'):
        raise ValueError('Wrong collector origin: ' + str(source))
    return row


def prior_attempts(view, expected):
    """Check the whole phase before invoking the collector for any condition."""
    prefix = view.name + '-continuation-'
    collector = view.parents[2] / 'scripts/run_android.py'
    digest = hashlib.sha256(collector.read_bytes()).hexdigest()
    sources = {}
    last = 0
    for path in view.parent.glob(prefix + '*'):
        match = re.fullmatch(r'([1-9][0-9]*)-(\w+)', path.name[len(prefix):])
        if not match or not path.is_dir() or path.is_symlink():
            raise ValueError('Unexpected attempt: ' + str(path))
        number, variant = match.groups()
        last = max(last, int(number))
        if variant == 'provenance':
            continue
        if variant not in expected:
            raise ValueError('Unknown condition: ' + variant)
        origin = view.parent / (prefix + number + '-provenance') / 'continuation.json'
        if (not origin.is_file() or json.loads(origin.read_bytes()).get('collector_sha256') != digest):
            raise ValueError('Missing or changed collector provenance: ' + str(path))
        row = attempt_row(path, variant, expected[variant])
        if row is not None:
            if variant in sources:
                raise ValueError('Conflicting complete attempts for ' + variant)
            sources[variant] = row
    return sources, last + 1


def collect(root, experiment, phase, lock):
    area = root / 'android' / experiment
    executions = area / 'executions'
    view = executions / phase
    view.mkdir(parents=True, exist_ok=True)
    static = json.loads((area / 'static-results.json').read_bytes())
    expected = {r['variant']: r for r in static}
    if (not expected or len(expected) != len(static) or
            any(not re.fullmatch(r'[a-z][a-z0-9_]*', v) or v == 'provenance' for v in expected)):
        raise ValueError('Duplicate or invalid static condition')
    results = view / 'results.json'
    rows = json.loads(results.read_bytes()) if results.exists() else []
    if len({r['variant'] for r in rows}) != len(rows) or any(r['variant'] not in expected for r in rows):
        raise ValueError('Duplicate or unknown collected condition')
    sources, attempt = prior_attempts(view, expected)
    selected = {}
    for row in rows:
        variant = row['variant']
        if not complete(row, view / variant):
            continue
        if variant in sources:
            origin = executions / sources[variant]['execution_run'] / variant
            if row != sources[variant] or hashes(origin) != hashes(view / variant):
                raise ValueError('Conflicting analysis view for ' + variant)
        elif row.get('execution_run', phase) != phase:
            raise ValueError('Missing original collector attempt for ' + variant)
        selected[variant] = row

    # A complete copy without its index can occur after a rename. It must
    # agree with the collector before we repair the index or run anything.
    for variant in expected.keys() - selected.keys():
        folder = view / variant
        if (folder / 'device/result.json').exists():
            if variant not in sources:
                raise ValueError('Unindexed device record without a source: ' + variant)
            origin = executions / sources[variant]['execution_run'] / variant
            if hashes(folder) != hashes(origin):
                raise ValueError('Conflicting unindexed device record: ' + variant)

    run_name = f'{phase}-continuation-{attempt}'
    provenance = executions / f'{run_name}-provenance'
    provenance.mkdir(exist_ok=False)
    if results.exists():
        shutil.copyfile(results, provenance / 'previous-results.json')
    collector = root / 'android/scripts/run_android.py'
    record = {'started_utc': datetime.now(timezone.utc).isoformat(),
              'collector_sha256': hashlib.sha256(collector.read_bytes()).hexdigest(),
              'continuation_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'retained_conditions': list(selected), 'resumed_conditions': [], 'relocated_partial': []}
    manifest = provenance / 'continuation.json'
    publish(manifest, record)
    for variant in expected:
        if variant in selected:
            continue
        destination = view / variant
        recovered = variant in sources
        variant_run = sources[variant]['execution_run'] if recovered else run_name + '-' + variant
        source = executions / variant_run
        command = [str(root / 'hand/.venv/bin/python'), str(collector),
                   '--experiment', experiment, '--run', variant_run, '--variants', variant]
        if not recovered:
            print('START', experiment, phase, variant, flush=True)
            # Keep the lock in the collector if the controller is killed.
            process = subprocess.run(command, pass_fds=(lock,))
            if process.returncode:
                raise SystemExit(process.returncode)
        row = attempt_row(source, variant, expected[variant])
        if row is None:
            record['failed_transport_attempt'] = str(source)
            publish(manifest, record)
            raise ValueError('Collector did not retrieve complete device evidence')

        original = source / variant
        copied = hashes(original)
        if destination.exists() and hashes(destination) != copied:
            partial = provenance / ('interrupted-' + variant)
            record['relocated_partial'].append({'from': str(destination), 'to': str(partial),
                                                'sha256': hashes(destination)})
            publish(manifest, record)
            destination.rename(partial)
        if not destination.exists():
            pending = provenance / ('pending-' + variant)
            shutil.copytree(original, pending)
            if hashes(pending) != copied:
                raise ValueError('Collector copy differs from original: ' + variant)
            pending.rename(destination)
        record['resumed_conditions'].append({'variant': variant, 'source': str(original),
                                             'analysis_view': str(destination), 'sha256': copied,
                                             'recovered': recovered, 'collector_command': command})
        publish(manifest, record)
        selected[variant] = row
        publish(results, [selected[v] for v in expected if v in selected])
        print('RETAINED', experiment, phase, variant, flush=True)
    record['completed_utc'] = datetime.now(timezone.utc).isoformat()
    record['status'] = 'COMPLETE_TRANSPORT_COLLECTION_REQUIRES_SCIENTIFIC_AUDIT'
    publish(manifest, record)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--experiment', choices=['E1', 'E2'], required=True)
    ap.add_argument('--run', choices=['primary', 'replay'], required=True)
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(REPO):
        raise ValueError('Expected external run')
    lock = os.open(root / 'android', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(root, args.experiment, args.run, lock)
    finally:
        os.close(lock)


if __name__ == '__main__':
    main()
