"""Verify E1/E2 commands and collected bytes before evaluating saved outcomes."""
import argparse
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from support.collected_evidence import collected_files, timestamp

VARIANTS = {
    'E1': ('original', 'description_control', 'label_deletion', 'label_restoration'),
    'E2': ('original', 'description_control', 'label_permutation', 'permutation_restoration'),
}


def read(path):
    return json.loads(path.read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_unit(folder, recorded_android, experiment, variant, lower, upper):
    """The collector records start times only. Bound these by the enclosing stage."""
    recorded_android = Path(recorded_android)
    prefix = [str(recorded_android / 'sdk/platform-tools/adb'), '-s', 'emulator-5554']
    package = 'org.example.contract.consumer'
    commands = {
        'install': [*prefix, 'install', '-r', str(recorded_android / experiment /
                    'variants' / variant / 'build/consumer.apk')],
        'instrumentation': [*prefix, 'shell', 'am', 'instrument', '-w', '-e', 'variant',
                            variant, package + '/org.example.contract.ContractInstrumentation'],
        'evidence-tar': [*prefix, 'exec-out', 'run-as', package,
                         'tar', '-C', 'files/evidence', '-cf', '-', '.'],
    }
    times = []
    for stage, command in commands.items():
        record = read(folder / 'logs' / (stage + '.command.json'))
        require(record.get('command') == command and record.get('cwd') == str(recorded_android),
                stage + ' invocation identity')
        require(type(record.get('exit_code')) is int and record['exit_code'] == 0 and
                not record.get('timeout') and 'timeout_seconds' not in record,
                stage + ' transport incomplete')
        times.append(timestamp(record['started_utc']))
    require(lower <= times[0] <= times[1] <= times[2] <= upper, 'Invocation chronology')
    require(b'Success' in (folder / 'logs/install.stdout').read_bytes(), 'Install confirmation')
    require((folder / 'logs/instrumentation.stdout').read_text().splitlines()[-1:] ==
            ['INSTRUMENTATION_CODE: 0'], 'Instrumentation completion')
    return collected_files(folder / 'logs/evidence-tar.stdout', folder / 'device')


def verify(root, recorded):
    focal = root / 'focal'
    source = read(focal / 'provenance/pre-execution-source-freeze.json')
    require(source['model_execution_started'] is False, 'Source freeze after execution')
    frozen = timestamp(source['created_utc'])
    rows = []
    for experiment, variants in VARIANTS.items():
        for phase in ('primary', 'replay'):
            stage = read(focal / 'stages' / (experiment.lower() + '-' + phase) / 'command.json')
            lower, upper = [timestamp(stage[key]) for key in ('started_utc', 'completed_utc')]
            require(frozen <= lower <= upper and stage['status'] == 'COMPLETED' and
                    type(stage['exit_code']) is int and stage['exit_code'] == 0, 'Enclosing stage')
            base = focal / 'android' / experiment / 'executions' / phase
            for variant in variants:
                folder = base / variant
                count = check_unit(folder, recorded / 'focal/android', experiment, variant, lower, upper)
                rows.append(dict(experiment=experiment, phase=phase, variant=variant, files=count))
    return dict(status='PASS', records=rows, model_execution=False,
                scope='Saved command and tar consistency, with original timestamp precision.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('copy', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--recorded-root', type=Path, required=True)
    args = ap.parse_args()
    root, output = args.copy.resolve(), args.output.resolve()
    if output.is_relative_to(root) or output.is_relative_to(REPO) or output.exists():
        ap.error('Choose a new external report')
    if not args.recorded_root.is_absolute() or '..' in args.recorded_root.parts:
        ap.error('Expected absolute recorded root')
    try:
        report = verify(root, args.recorded_root)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        report = dict(status='FAIL', error=str(exc), model_execution=False)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(report['status'])
    raise SystemExit(0 if report['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
