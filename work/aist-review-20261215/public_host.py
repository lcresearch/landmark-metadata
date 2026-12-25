"""Verify five public Lite0 packages, regenerate Java and probe the JVM decoder.

Run with a fresh external directory on Linux x86_64, Python 3.11 and JDK 17.
See PUBLIC_CHECKS.md for the pinned wheels. No Android runtime or inference.
"""
import argparse
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen
from zipfile import ZipFile

from crosscheck_streams import check
from generation_inputs import JAVA, RECEIPT
import package_checks

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = ROOT / 'experiment/model'
JARS = ('tensorflow-lite-api-2.13.0.jar', 'tensorflow-lite-support-api-0.4.4.jar')


def download(url, digest, target):
    with urlopen(url, timeout=120) as response:
        data = response.read()
    check(sha256(data).hexdigest() == digest, f'Digest mismatch for {url}')
    target.write_bytes(data)
    return data


def compile_probe(out):
    lock = json.loads((ROOT / 'experiment/toolchain/android-prerequisites.lock.json').read_bytes())
    jars = []
    for name in JARS:
        pin, = [item for item in lock['java_dependencies'] if item['jar_filename'] == name]
        aar = download(pin['url'], pin['sha256'], out / Path(pin['url']).name)
        with ZipFile(BytesIO(aar)) as archive:
            jar = archive.read('classes.jar')
        check(sha256(jar).hexdigest() == pin['jar_sha256'], f'Different classes.jar in {name}')
        (out / name).write_bytes(jar)
        jars.append(str(out / name))
    subprocess.run(['javac', '--release', '8', '-cp', os.pathsep.join(jars), '-d', out,
                    HERE / 'PublicDecoder.java'], check=True)
    return os.pathsep.join([str(out), *jars])


def check_source(folder, pin):
    status = json.loads((folder / 'status.json').read_bytes())
    source = folder / JAVA
    check(status['success'] is True and isinstance(status['files'], list)
          and status['files'].count(str(source)) == 1, 'Missing generated wrapper in status')
    data = source.read_bytes()
    check(data and len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['sha256'],
          'Generated source differs from the December wrapper')
    return sha256(data).hexdigest()


def generate(folder, model, pin):
    folder.mkdir()
    # The generator receives the saved variant, never the populator's temporary copy.
    subprocess.run([sys.executable, '-B', MODEL / 'codegen_one.py', model, folder / 'generated',
                    folder / 'status.json'], check=True, timeout=60)
    return check_source(folder, pin)


def inspect_model(data, original, case):
    from suite_static import canonical, md_bytes, parse
    from tflite_support import metadata

    model = parse(data)
    base = parse(original)
    slot, payload = md_bytes(data)
    check(slot == md_bytes(original)[0] and slot is not None, 'Metadata buffer changed position')
    check(sha256(payload).hexdigest() == case['embedded_metadata_sha256_recorded'], 'Metadata')
    graph = sha256(canonical(data)).hexdigest()
    check(graph == case['canonical_graph_sha256_recorded'], 'Canonical graph')
    count = model.BuffersLength()
    check(count == base.BuffersLength() == 166, 'Buffer count')
    for i in range(count):
        if i != slot:
            a, b = model.Buffers(i), base.Buffers(i)
            check(a.DataLength() == b.DataLength() and
                  (not a.DataLength() or a.DataAsNumpy().tobytes() == b.DataAsNumpy().tobytes()),
                  f'Non-metadata buffer {i} differs')
    sg = model.Subgraphs(0)
    shape = sg.Tensors(sg.Outputs(0)).ShapeAsNumpy().tolist()
    check(sg.OutputsLength() == 1 and shape == [1, 1000], 'Unexpected output shape')
    pop = metadata.MetadataPopulator.with_model_buffer(data)
    pop.load_metadata_buffer(payload)
    pop.populate()
    return dict(canonical_graph_sha256=graph, equal_nonmetadata_buffers=count - 1,
                metadata_sha256=sha256(payload).hexdigest(), shape=shape, population='PASS')


def check_decoder(result, package):
    deleted = package['condition'] == 'label_deletion'
    expected = dict(labels=package['label_count'],
                    stage='TensorLabel' if deleted else 'getCategoryList',
                    outcome='IllegalArgumentException' if deleted else 'returned',
                    reference_mismatches=None if deleted else package['unequal_present_positions'])
    check(result == expected and type(result['labels']) is int
          and (deleted or type(result['reference_mismatches']) is int),
          f"Unexpected decoder result for {package['condition']}: {result}")


def run(out):
    out = out.absolute()
    check(not out.resolve().is_relative_to(ROOT) and os.pathsep not in str(out),
          'Choose a fresh external directory without a classpath separator')
    out.mkdir(mode=0o700)
    for line in (ROOT / 'experiment/toolchain/requirements.lock').read_text().splitlines():
        name, expected = line.split('==')
        check(version(name) == expected, f'Expected {line}')
    sys.path[:0] = [str(ROOT / 'experiment/inputs'), str(MODEL)]
    import recover_inputs
    inventory = recover_inputs.inventory()
    cases = inventory['model_conditions']
    ref, = [r for r in inventory['p3_reference_prerequisites'] if r['id'] == package_checks.REFERENCE]
    reference = out / 'ImageNetLabels.txt'
    download(ref['acquisition_url'], ref['body']['expected_sha256'], reference)
    source = out / 'efficientnet_lite0.tflite'
    original = download(cases[0]['acquisition_url'], cases[0]['primary_model']['expected_sha256'], source)
    recover_inputs.reconstruct(source, out / 'inputs')
    models = out / 'inputs/models'
    static = package_checks.review(models, reference)
    pin = json.loads(RECEIPT.read_bytes())['selected_portable_members'][
        'focal/android/E1/variants/original/' + JAVA]
    cp = compile_probe(out)
    rows = []
    for case, package in zip(cases, static['rows'], strict=True):
        name = case['id']
        print(f'Checking {name}', file=sys.stderr)
        path = models / (name + '.tflite')
        model = inspect_model(path.read_bytes(), original, case)
        java = generate(out / name, path, pin)
        result = subprocess.run(['java', '-cp', cp, 'PublicDecoder', path, reference],
                                stdout=subprocess.PIPE, check=True, timeout=60)
        decoder = json.loads(result.stdout)
        check_decoder(decoder, package)
        rows.append(dict(**package, **model, generated_java_sha256=java, synthetic_jvm=decoder))
    check(len({r['canonical_graph_sha256'] for r in rows}) == 1, 'Graphs differ')
    report = dict(scope='Public host checks and isolated decoder with synthetic scores',
                  android=False, inference=False, reference_sha256=static['reference_sha256'],
                  rows=rows)
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New external directory for downloads and results')
    report = run(parser.parse_args().output)
    for row in report['rows']:
        print(row['condition'], row['population'], row['synthetic_jvm'])
