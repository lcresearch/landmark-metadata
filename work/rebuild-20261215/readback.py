"""Recompute focal observations after restoring a bundle into a different directory."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
PINS = {
    'audit_android_results.py': 'b78a7a2084fd87b7dd53311028e7577dc2e07d10185b6e7b8f2551e9b7f7f107',
    'audit_model_preservation.py': 'bd8d22a979c429d147ad2d7e0ddbd91bf879a57087cef2289d6c87011ee00808',
}


def adapt(name, root, output, recorded):
    # Historical audit sources write beside inputs and compare absolute install paths.
    # Keep those sources pinned. Only redirect reads/writes and the recorded path anchor.
    original = (REPO / 'experiment/android' / name).read_bytes()
    if hashlib.sha256(original).hexdigest() != PINS[name]:
        raise ValueError('Unexpected reader revision: ' + name)
    before = original.decode()
    changes = {
        'ROOT=pathlib.Path(__file__).resolve().parents[1]': f'ROOT=pathlib.Path({str(root)!r})',
        "ROOT/'model-preservation-audit.json'": f"pathlib.Path({str(output / 'model-preservation-audit.json')!r})",
    }
    if name == 'audit_android_results.py':
        changes.update({
            "ROOT/'audit-results.json'": f"pathlib.Path({str(output / 'audit-results.json')!r})",
            "ROOT/'scripts/audit_model_preservation.py'": f"pathlib.Path({str(output / 'audit_model_preservation.py')!r})",
            "pathlib.Path(install_command['command'][-1]).resolve()==apk.resolve()":
                f"install_command['command'][-1]==str(pathlib.Path({str(recorded)!r})/apk.relative_to(ROOT))",
        })
    after = before
    for old, replacement in changes.items():
        if old not in after:
            raise ValueError('Unmatched adaptation in ' + name)
        after = after.replace(old, replacement)
    (output / name).write_text(after)
    (output / (name + '.patch')).write_text(''.join(difflib.unified_diff(
        before.splitlines(True), after.splitlines(True), fromfile=name, tofile='review/' + name)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('copy', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--recorded-root', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.copy.resolve(), args.output.resolve()
    if output.is_relative_to(root) or output.is_relative_to(REPO):
        ap.error('Use a fresh external report location')
    if not args.recorded_root.is_absolute() or '..' in args.recorded_root.parts:
        ap.error('Supply the absolute path from the archive receipt')
    output.mkdir(exist_ok=False, parents=True)
    for name in PINS:
        adapt(name, root / 'focal/android', output, args.recorded_root / 'focal/android')
    p2 = root / 'focal/round/P2'
    freeze = json.loads((p2 / 'EXECUTION_INPUT_FREEZE.json').read_bytes())
    for row in freeze['files']:
        path = (p2 / row['path']).resolve()
        if not path.is_relative_to(p2) or hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('P2 freeze mismatch: ' + row['path'])
    print(len(freeze['files']), 'P2 frozen files match')
    for label, command in [
        ('invocations', [Path(__file__).with_name('invocations.py'), root,
                         output / 'invocations.json', '--recorded-root', args.recorded_root]),
        ('android', [output / 'audit_android_results.py']),
        ('p2', [REPO / 'work/review-fixes-20261021/verify_p2_records.py',
                '--round-root', root / 'focal/round', '--models', root / 'inputs/models',
                '--output', output / 'p2.json']),
        ('p3', [REPO / 'experiment/run/analyze_p3_core.py', '--inputs', root / 'inputs',
                '--references', root / 'refs2', '--output', output / 'p3']),
        ('associations', [Path(__file__).with_name('associations.py'), root,
                          output / 'associations.json', '--comparison', output / 'p3/display-order-comparison.json']),
    ]:
        result = subprocess.run([sys.executable, '-B', *command], capture_output=True)
        for stream in ('stdout', 'stderr'):
            (output / (label + '.' + stream)).write_bytes(getattr(result, stream))
        result.check_returncode()
        print(label, 'readback PASS')


if __name__ == '__main__':
    main()
