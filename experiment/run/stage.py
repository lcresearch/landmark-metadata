"""Run one authorized stage with exclusive external logs and explicit exit status."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import time

REPO = Path(__file__).resolve().parents[2]


def phase_history(directory, phase, cwd, command, *, finished=False):
    """Validate exclusive, ordered stage logs. Only the final audit expects success."""
    experiment, run = phase.split('-')
    if (len(command) != 8 or Path(command[1]).name != 'resume_android_phase.py' or
            command[2:] != ['--root', str(cwd), '--experiment', experiment.upper(), '--run', run]):
        raise ValueError('Wrong phase command: ' + phase)
    count = len(list(directory.glob(phase + '-attempt*'))) + int((directory / phase).exists())
    windows = []
    for index in range(1, count + 1):
        name = phase if index == 1 else f'{phase}-attempt{index}'
        record = json.loads((directory / name / 'command.json').read_bytes())
        if record['command'] != command or record['cwd'] != str(cwd):
            raise ValueError('Changed phase command: ' + name)
        code = record.get('exit_code')
        if finished and index == count:
            valid = record['status'] == 'COMPLETED' and type(code) is int and code == 0
        else:
            valid = ((record['status'] == 'COMPLETED' and type(code) is int and code != 0) or
                     (record['status'] in ('INTERRUPTED', 'EXECUTION_ERROR') and code is None))
        if not valid:
            raise ValueError('Unexpected or unfinished stage: ' + name)
        start, end = [datetime.fromisoformat(record[key]) for key in ('started_utc', 'completed_utc')]
        if (not start.tzinfo or not end.tzinfo or start > end or
                (windows and windows[-1][1] > start)):
            raise ValueError('Invalid phase chronology: ' + name)
        windows.append((start, end))
    return windows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', required=True, type=Path)
    ap.add_argument('--label', required=True)
    ap.add_argument('--cwd', type=Path)
    ap.add_argument('--timeout', type=int, default=3600)
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(REPO) or not (root / 'PROTOCOL.md').is_file():
        raise ValueError('Expected an initialized external run')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.label):
        raise ValueError('Invalid stage name')
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command:
        raise ValueError('Missing command')
    phase = re.fullmatch(r'(e[12]-(?:primary|replay))(?:-attempt([1-9][0-9]*))?', args.label)
    if phase:
        if args.cwd and args.cwd.resolve() != root:
            raise ValueError('Phase cwd must be the external run root')
        completed = len(phase_history(root / 'stages', phase[1], root, command))
        expected = phase[1] if not completed else f'{phase[1]}-attempt{completed + 1}'
        if args.label != expected:
            raise ValueError('Expected next exclusive stage: ' + expected)
    logs = root / 'stages' / args.label
    logs.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONOPTIMIZE='0',
               OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    record = {'command': command, 'cwd': str((args.cwd or root).resolve()),
              'started_utc': datetime.now(timezone.utc).isoformat(), 'timeout': args.timeout,
              'status': 'RUNNING'}
    path = logs / 'command.json'
    path.write_text(json.dumps(record, indent=2) + '\n')
    started = time.monotonic()
    try:
        with (logs / 'stdout').open('xb') as out, (logs / 'stderr').open('xb') as err:
            result = subprocess.run(command, cwd=record['cwd'], env=env, stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=err, timeout=args.timeout)
        record.update(status='COMPLETED', exit_code=result.returncode)
    except KeyboardInterrupt:
        record.update(status='INTERRUPTED', exit_code=None, error='KeyboardInterrupt')
    except (OSError, subprocess.TimeoutExpired) as error:
        record.update(status='EXECUTION_ERROR', exit_code=None, error=str(error))
    if phase and record.get('exit_code') != 0:
        # subprocess.run can kill the controller while its collector still
        # writes evidence. The collector inherits the Android lock. Keep the
        # unsuccessful stage open until that process has released its copy.
        record['controller_failed_utc'] = datetime.now(timezone.utc).isoformat()
        lock = os.open(root / 'android', os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
        finally:
            os.close(lock)
    record.update(completed_utc=datetime.now(timezone.utc).isoformat(),
                  elapsed_seconds=round(time.monotonic() - started, 3))
    pending = logs / 'completed.json.partial'
    pending.write_text(json.dumps(record, indent=2) + '\n')
    pending.replace(path)
    print(json.dumps(record, indent=2))
    return 0 if record.get('exit_code') == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
