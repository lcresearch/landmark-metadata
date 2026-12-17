"""Trace saved classifier generation commands to the staged variants and APK assets.

Supplement to the December readback. Uses only the pinned focal ZIP.
No populator, generator, build tool or model is run.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

from compare_returns import RECEIPT, require


PHASES = {
    'android/E1': ('original', 'description_control', 'label_deletion', 'label_restoration'),
    'android/E2': ('original', 'description_control', 'label_permutation', 'permutation_restoration'),
    'round/P2': ('original', 'description_control', 'label_deletion', 'label_permutation', 'restoration'),
}
JAVA = 'generated/src/main/java/org/example/contract/ContractModel.java'


def successful(log):
    return (type(log.get('exit_code')) is int and log['exit_code'] == 0
            and not log.get('timeout') and 'timeout_seconds' not in log)


def check_commands(root, base, folder, build, generation, status, compilation):
    """Check the exact recorded script, input, output and compiler handoff."""
    expected = [root / 'hand/.venv/bin/python', base / 'scripts/codegen_one.py',
                folder / 'model.tflite', folder / 'generated', folder / 'codegen-status.json']
    require(successful(generation) and generation['cwd'] == str(base)
            and generation['command'] == list(map(str, expected)), f'{folder}: generator invocation')
    source = str(folder / JAVA)
    require(status['success'] is True and isinstance(status['files'], list)
            and status['files'].count(source) == 1, f'{folder}: generated source')
    args = compilation['command']
    javac = root / 'hand/toolchains/jdk-17.0.12+7/bin/javac'
    require(successful(compilation) and compilation['cwd'] == str(base) and len(args) == 9
            and args[:4] == [str(javac), '--release', '8', '-cp']
            and args[5:] == ['-d', str(build / 'classes'), source,
                             str(base / 'scripts/ContractInstrumentation.java')],
            f'{folder}: compiler inputs')


def check_asset(apk_bytes, model, directory):
    with ZipFile(io.BytesIO(apk_bytes)) as apk:
        require(apk.namelist().count('assets/model.tflite') == 1
                and apk.read('assets/model.tflite') == model, directory + ': APK asset')


def trace(read, recorded):
    frozen = json.loads(read('focal/provenance/pre-execution-source-freeze.json'))
    pins = {entry['path']: entry['sha256'] for entry in frozen['input_files']}
    for name in ('android/scripts/prepare_e1.py', 'android/scripts/prepare_e2.py',
                 'android/scripts/build_android.py', 'android/scripts/codegen_one.py',
                 'round/P2/scripts/prepare.py', 'round/P2/scripts/codegen_one.py',
                 'round/P2/scripts/build.py'):
        require(hashlib.sha256(read('focal/' + name)).hexdigest() == frozen['source_files'][name],
                'Frozen source differs: ' + name)

    rows = []
    for phase, names in PHASES.items():
        p2 = phase == 'round/P2'
        base = 'focal/' + phase
        work = recorded / ('focal/round/P2' if p2 else 'focal/android')
        records = json.loads(read(base + '/static-results.json'))
        require([r['variant'] for r in records] == list(names), phase + ': variant coverage')
        for row in records:
            variant = row['variant']
            name = 'restoration' if variant.endswith('_restoration') else variant
            folder = f'{base}/variants/{variant}'
            build = f'{base}/build/wrapper/{variant}' if p2 else folder + '/build'
            population = row['metadata_population_status' if p2 else 'structural_status']
            require(population == row['generation_status'] == 'PASS', folder + ': operation status')
            check_commands(recorded / 'focal', work, recorded / folder, recorded / build,
                           json.loads(read(folder + '/logs/codegen.command.json')),
                           json.loads(read(folder + '/codegen-status.json')),
                           json.loads(read(build + '/logs/compile.command.json')))
            model = read(folder + '/model.tflite')
            model_id = hashlib.sha256(model).hexdigest()
            source_id = hashlib.sha256(read(folder + '/' + JAVA)).hexdigest()
            require(pins[str(recorded / 'inputs/models' / (name + '.tflite'))]
                    == model_id == row['variant_sha256'], folder + ': model identity')
            require(source_id == row['source_sha256'], folder + ': Java identity')
            builds = [build]
            if p2:
                builds.append(f'{base}/build/task/{variant}')
            for directory in builds:
                check_asset(read(directory + '/consumer.apk'), model, directory)
            rows.append(dict(phase=phase, variant=variant, population=population,
                             generator_input=folder + '/model.tflite', model_sha256=model_id,
                             java_sha256=source_id, matching_apk_assets=len(builds)))
    return rows


def review(archive):
    receipt = json.loads(RECEIPT.read_bytes())
    pin = receipt['portable']['focal-20261215.zip']['sha256']
    with archive.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == pin, 'Focal archive hash mismatch')
        stream.seek(0)
        with ZipFile(stream) as bundle:
            files = json.loads(bundle.read('index.json'))['files']

            def read(path):
                key = files[path]
                payload = bundle.read('objects/' + key)
                require(hashlib.sha256(payload).hexdigest() == key, path)
                return payload

            rows = trace(read, Path(receipt['recorded_root']))
    return dict(archive_sha256=pin, rows=rows,
                scope='Recorded paths and saved bytes. No capture inside the native generator.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    print(json.dumps(review(parser.parse_args().focal_zip), indent=2))
