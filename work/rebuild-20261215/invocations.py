"""Verify E1/E2 commands and collected bytes before evaluating saved outcomes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from experiment.run.adb_completion import require_completion
from experiment.run.stage import phase_history
from experiment.run.resume_android_phase import hashes, prior_attempts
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
        'clear_previous_evidence': [*prefix, 'shell', 'run-as', package, 'rm', '-rf', 'files/evidence'],
        'instrumentation': [*prefix, 'shell', 'am', 'instrument', '-w', '-e', 'variant',
                            variant, package + '/org.example.contract.ContractInstrumentation'],
        'evidence-tar': [*prefix, 'exec-out', 'run-as', package,
                         'tar', '-C', 'files/evidence', '-cf', '-', '.'],
    }
    previous = lower
    for stage, command in commands.items():
        record = read(folder / 'logs' / (stage + '.command.json'))
        require(record.get('command') == command and record.get('cwd') == str(recorded_android),
                stage + ' invocation identity')
        require(type(record.get('exit_code')) is int and record['exit_code'] == 0 and
                not record.get('timeout') and 'timeout_seconds' not in record,
                stage + ' transport incomplete')
        started = timestamp(record['started_utc'])
        require(previous <= started <= upper, 'Invocation chronology')
        previous = started
        if stage != 'evidence-tar':
            require_completion(stage, (folder / 'logs' / (stage + '.stdout')).read_bytes(),
                               (folder / 'logs' / (stage + '.stderr')).read_bytes())
    return collected_files(folder / 'logs/evidence-tar.stdout', folder / 'device')


def continuation_history(executions, phase, variants, windows, next_number, collector_digest):
    """Trace each retained condition to the promotion that published its view."""
    require(1 < next_number <= len(windows) + 1, 'Wrong continuation count')
    bounds = {}
    promotions = {variant: [] for variant in variants}
    previous_stage = -1
    required, possible = set(), set()
    for number in range(1, next_number):
        name = f'{phase}-continuation-{number}'
        path = executions / (name + '-provenance') / 'continuation.json'
        final = number == next_number - 1
        # A stop before the initial publication leaves no collector attempt.
        # prior_attempts has already required a manifest for every collector.
        if not final and not path.exists():
            continue
        record = read(path)
        require(record['collector_sha256'] == collector_digest, 'Wrong continuation collector')
        started = timestamp(record['started_utc'])
        matches = [i for i, (lo, hi) in enumerate(windows) if lo <= started <= hi]
        require(len(matches) == 1 and previous_stage < matches[0], 'Wrong continuation stage')
        previous_stage = matches[0]
        upper = windows[previous_stage][1]
        end = timestamp(record['completed_utc']) if 'completed_utc' in record else upper
        require(started <= end <= upper, 'Wrong continuation end')
        bounds[name] = (started, end)

        retained, resumed = record['retained_conditions'], record['resumed_conditions']
        require(isinstance(retained, list) and isinstance(resumed, list), 'Wrong continuation lists')
        added = [item['variant'] for item in resumed]
        coverage = set(retained + added)
        require(len(coverage) == len(retained) + len(added) and coverage <= set(variants),
                'Duplicate or unknown continuation condition')
        require(required <= set(retained) <= possible, 'Unverified retained condition')
        for item in resumed:
            promotions[item['variant']].append((name, item))
        # The controller publishes each promotion before updating results.json.
        # An interruption between those writes may leave the last one unindexed.
        possible = coverage
        required = coverage if 'completed_utc' in record else set(retained + added[:-1])
        if final:
            require(previous_stage == len(windows) - 1 and 'completed_utc' in record and
                    record['status'] == 'COMPLETE_TRANSPORT_COLLECTION_REQUIRES_SCIENTIFIC_AUDIT' and
                    'failed_transport_attempt' not in record and coverage == set(variants),
                    'Incomplete or misplaced final continuation')
    return bounds, promotions


def phase_records(focal, recorded, experiment, phase, variants, frozen):
    """Bind each selected row to its own collection window, including before a retry."""
    label = experiment.lower() + '-' + phase
    stages = focal / 'stages'
    command = read(stages / label / 'command.json')['command']
    windows = phase_history(stages, label, recorded, command, finished=True)
    require(windows and frozen <= windows[0][0], 'Enclosing stage')
    executions = focal / 'android' / experiment / 'executions'
    static = read(executions.parent / 'static-results.json')
    expected = {row['variant']: row for row in static}
    require(len(static) == len(variants) and set(expected) == set(variants), 'Wrong static conditions')
    attempts, next_number = prior_attempts(executions / phase, expected)
    collector = focal / 'android/scripts/run_android.py'
    bounds, promotions = continuation_history(executions, phase, variants, windows, next_number,
                                               hashlib.sha256(collector.read_bytes()).hexdigest())
    rows = read(executions / phase / 'results.json')
    require(len(rows) == len(variants) and {r['variant'] for r in rows} == set(variants),
            'Wrong phase conditions')
    records = {}
    for row in rows:
        variant, run = row['variant'], row['execution_run']
        require(attempts.get(variant) == row, 'Wrong selected attempt')
        continuation = run.removesuffix('-' + variant)
        started, end = bounds[continuation]
        folder = executions / phase / variant
        original = executions / run / variant
        files = hashes(original)
        require(files == hashes(folder), 'Collection and analysis view differ')
        command = [str(recorded / 'hand/.venv/bin/python'), str(recorded / 'android/scripts/run_android.py'),
                   '--experiment', experiment, '--run', run, '--variants', variant]
        for name, item in promotions[variant]:
            recovered = name != continuation
            require(not recovered or end <= bounds[name][0], 'Promotion precedes collection')
            require(item['collector_command'] == command and item['sha256'] == files and
                    item['source'] == str(recorded / original.relative_to(focal)) and
                    item['analysis_view'] == str(recorded / folder.relative_to(focal)) and
                    item.get('recovered', False) is recovered, 'Wrong continuation selection')
        records[variant] = check_unit(folder, recorded / 'android', experiment, variant, started, end)
    return records


def verify(root, recorded):
    focal = root / 'focal'
    source = read(focal / 'provenance/pre-execution-source-freeze.json')
    require(source['model_execution_started'] is False, 'Source freeze after execution')
    frozen = timestamp(source['created_utc'])
    rows = []
    for experiment, variants in VARIANTS.items():
        for phase in ('primary', 'replay'):
            counts = phase_records(focal, recorded / 'focal', experiment, phase, variants, frozen)
            for variant in variants:
                rows.append(dict(experiment=experiment, phase=phase, variant=variant, files=counts[variant]))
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
