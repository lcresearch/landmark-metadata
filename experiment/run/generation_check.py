"""Generation boundary shared by the staged E1/E2 and P2 producers."""
import hashlib
import json
from pathlib import Path
import subprocess


JAVA = Path('src/main/java/org/example/contract/ContractModel.java')
CONDITIONS = {
    'E1': ('original', 'description_control', 'label_deletion', 'label_restoration'),
    'E2': ('original', 'description_control', 'label_permutation', 'permutation_restoration'),
    'P2': ('original', 'description_control', 'label_deletion', 'label_permutation', 'restoration'),
}


def source_digest(destination, files):
    """Bind the report to the one expected source on disk, including its bytes."""
    source = destination / JAVA
    if (not isinstance(files, list) or any(not isinstance(p, str) for p in files)
            or files.count(str(source)) != 1
            or [p for p in files if Path(p).name == JAVA.name] != [str(source)]):
        raise ValueError('Expected one reported ContractModel.java at ' + str(source))
    if source.resolve() != source or not source.is_file():
        raise ValueError('Missing or redirected generated Java source')
    data = source.read_bytes()
    if not data.strip():
        raise ValueError('Empty generated Java source')
    return hashlib.sha256(data).hexdigest()


def save_generation(destination, status, files, diagnostics):
    """Always retain the native generator's file list and diagnostics."""
    report = dict(files=files, diagnostics=diagnostics, success=False)
    try:
        source_digest(destination, files)
        report['success'] = True
    except (ValueError, OSError) as exc:
        report['generation_error'] = str(exc)
    with status.open('x') as output:
        json.dump(report, output, indent=2)
    if not report['success']:
        raise SystemExit(report['generation_error'])


def checked_source(folder):
    report = json.loads((folder / 'codegen-status.json').read_bytes())
    if not isinstance(report, dict) or report.get('success') is not True:
        raise ValueError('Unsuccessful generation status')
    return source_digest(folder / 'generated', report.get('files'))


def generate(row, folder, root, python, run):
    """Capture a failed generator in static-results even if the child aborted."""
    command = [python, root / 'scripts/codegen_one.py', folder / 'model.tflite',
               folder / 'generated', folder / 'codegen-status.json']
    try:
        result = run(command, folder / 'logs/codegen')
        if result.returncode != 0:
            raise ValueError(f'Generator exited {result.returncode}')
        row['source_sha256'] = checked_source(folder)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        row.update(generation_status='FAIL', generation_error=str(exc),
                   earliest_failing_stage='generation')
        return
    row['generation_status'] = 'PASS'
    if 'artifact_paths' in row:
        row['artifact_paths']['source'] = str((folder / 'generated' / JAVA).relative_to(root))


def finish_generation(rows, target, save, *, paired=False):
    """Persist failures before stopping the stage. Leave unavailable comparisons unknown."""
    baseline = rows[0].get('source_sha256')
    for row in rows:
        current = row.get('source_sha256')
        equal = current == baseline if current and baseline else None
        if paired:
            row['generated_source_equal_original'] = equal
        else:
            row['preservation_check']['generated_source_equal'] = equal
            if row.get('structural_status') != 'PASS':
                row.update(generation_status='NOT_REACHED', earliest_failing_stage='structural')
    save(target, rows)
    if any(r['generation_status'] != 'PASS' for r in rows):
        raise SystemExit('Preparation incomplete. Inspect ' + str(target))


def require_build_inputs(rows, variants):
    """Check again if a build is started separately or a prepared file changed."""
    expected = CONDITIONS.get(variants.parent.name)
    if expected is None or tuple(row.get('variant') for row in rows) != expected:
        raise ValueError('Incomplete or unordered prepared variants')
    for row in rows:
        if (row.get('generation_status') != 'PASS'
                or checked_source(variants / row['variant']) != row.get('source_sha256')):
            raise ValueError('Unverified generation for ' + row['variant'])
