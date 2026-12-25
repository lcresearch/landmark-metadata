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
    final_name = f'{phase}-continuation-{next_number - 1}'
    final = read(executions / (final_name + '-provenance') / 'continuation.json')
    last_start, last_end = windows[-1]
    require(final['status'] == 'COMPLETE_TRANSPORT_COLLECTION_REQUIRES_SCIENTIFIC_AUDIT' and
            'failed_transport_attempt' not in final and
            last_start <= timestamp(final['started_utc']) <= timestamp(final['completed_utc']) <= last_end,
            'Incomplete or misplaced final continuation')
    collector = focal / 'android/scripts/run_android.py'
    require(final['collector_sha256'] == hashlib.sha256(collector.read_bytes()).hexdigest(),
            'Wrong final collector')
    retained = final['retained_conditions']
    promoted = final['resumed_conditions']
    require(isinstance(retained, list) and isinstance(promoted, list) and
            sorted(retained + [item['variant'] for item in promoted]) == sorted(variants),
            'Wrong final continuation coverage')
    promotions = {item['variant']: item for item in promoted}
    rows = read(executions / phase / 'results.json')
    require(len(rows) == len(variants) and {r['variant'] for r in rows} == set(variants),
            'Wrong phase conditions')
    records = {}
    for row in rows:
        variant, run = row['variant'], row['execution_run']
        require(attempts.get(variant) == row, 'Wrong selected attempt')
        continuation = run.removesuffix('-' + variant)
        provenance = executions / (continuation + '-provenance') / 'continuation.json'
        origin = read(provenance)
        started = timestamp(origin['started_utc'])
        bounds = [(lo, hi) for lo, hi in windows if lo <= started <= hi]
        require(len(bounds) == 1, 'No unique enclosing attempt')
        folder = executions / phase / variant
        original = executions / run / variant
        files = hashes(original)
        require(files == hashes(folder), 'Collection and analysis view differ')
        recovered = continuation != final_name
        if variant in promotions:
            item = promotions[variant]
            command = [str(recorded / 'hand/.venv/bin/python'), str(recorded / 'android/scripts/run_android.py'),
                       '--experiment', experiment, '--run', run, '--variants', variant]
            require(item['collector_command'] == command and item['sha256'] == files and
                    item['source'] == str(recorded / original.relative_to(focal)) and
                    item['analysis_view'] == str(recorded / folder.relative_to(focal)) and
                    item.get('recovered', False) is recovered, 'Wrong final continuation selection')
        else:
            require(recovered, 'New attempt marked retained')
        require((bounds[0] != windows[-1]) == recovered, 'Wrong continuation stage')
        end = timestamp(origin['completed_utc']) if 'completed_utc' in origin else bounds[0][1]
        require(started <= end <= bounds[0][1], 'Wrong continuation end')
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
