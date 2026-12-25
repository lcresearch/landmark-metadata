"""Cross-check the December Table I from the collector streams and APKs.

Run after the complete focal readback. This separate calculation is specific to
the sealed inputs. It uses neither the P3 position table nor extracted device
JSON nor the paired-list reader. It performs no inference.
"""
import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import struct
import tarfile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PIN = HERE.parent / 'rebuild-20261215/evidence-index.json'
INPUTS = HERE.parents[1] / 'docs/reproduction/inputs.json'
LABELS = 'labels_without_background.txt'
IMAGES = ('gray127', 'rgb_pattern')
DELETION = 'label_deletion'
ROTATION = 'label_permutation'
CONDITIONS = ('original', 'description_control', DELETION, ROTATION, 'restoration')
INTERFACES = {
    'wrapper': 'ContractModel.newInstance -> process -> Outputs.getProbabilityAsCategoryList',
    'task': 'ImageClassifier.createFromFileAndOptions -> classify(TensorImage)',
}


def check(ok, name):
    if not ok:
        raise ValueError(name)


def resource(model):
    with ZipFile(BytesIO(model)) as z:
        check(z.namelist() == [LABELS], 'unexpected model resources')
        return z.read(LABELS), model[:z.getinfo(LABELS).header_offset]


def lines(payload):
    # The pinned text files use UTF-8, nonempty records and a final LF.
    check(payload.endswith(b'\n') and b'\r' not in payload, 'line endings')
    names = payload[:-1].decode('utf-8').split('\n')
    check(all(s and s.strip() == s for s in names), 'label whitespace')
    return names


def reference(refs):
    external = refs['F11-explicit-class-order']
    check(external == refs['F01-publisher-labels'], 'publisher list')
    background, *names = lines(external)
    check(background == 'background' and len(names) == 1000 and names[0] == 'tench',
          'background offset')
    a, b = refs['I01-publisher-model'], refs['I06-tfhub-lite-model']
    left, x = resource(a)
    right, y = resource(b)
    check(left == right == external.split(b'\n', 1)[1], 'embedded orders')

    # Additional byte-level check of these two pinned FlatBuffers only.
    # The metadata vector begins at 784. Its longer payload relocates the
    # subsequent graph. The signed vtable pointer at 772 shifts oppositely.
    lens = [struct.unpack_from('<I', buf, 780)[0] for buf in (x, y)]
    check(lens == [1088, 1068], 'metadata sizes')
    delta = lens[0] - lens[1]
    header = bytearray(x[:784])
    for offset in (40, 44, 48, *range(108, 768, 4), 772, 780):
        n = struct.unpack_from('<i', header, offset)[0]
        struct.pack_into('<i', header, offset, n + (delta if offset == 772 else -delta))
    check(header == y[:784] and x[784 + lens[0]:] == y[784 + lens[1]:],
          'unexpected differences beyond metadata and offset adjustments')
    return names


def collected(stream):
    result = {}
    with tarfile.open(fileobj=BytesIO(stream), mode='r:') as archive:
        for item in archive:
            if item.isdir() and item.name == '.':
                continue
            name = item.name.removeprefix('./')
            check(item.isfile() and '/' not in name and name not in result, 'tar member')
            result[name] = archive.extractfile(item).read()
    return result


def check_loaded_label_count(result, labels):
    """Compare the wrapper's pre-inference count with the verified APK label list."""
    count = result.get('loaded_label_count')
    check(type(count) is int and count == len(labels), 'wrapper loaded label count')


def check_frames(lines, expected, diagnostic):
    """Check this recorded Java call path in order, ignoring line numbers."""
    methods = []
    for line in lines:
        frame = re.fullmatch(r'\s*at ([^\s()]+)\([^()]+\)', line)
        check(frame, diagnostic)
        methods.append(frame[1])
    check(methods == expected, diagnostic)


def check_failure(data, task):
    stack = data['stack_trace']
    check(isinstance(stack, str) and stack, 'missing stack trace')
    header, *frames = stack.splitlines()
    if task:
        check(data['earliest_failing_stage'] == 'model_initialization'
              and data['model_initialization_status'] == 'FAIL' and 'observations' not in data
              and 'ImageClassifier.createFromFileAndOptions(' in stack, 'Task stage')
        outer, cause = data['cause_chain']
        check(outer['type'] == data['exception_type'] == 'java.lang.IllegalStateException'
              and outer['message'] == data.get('exception_message')
              == 'Error getting native address of native library: task_vision_jni'
              and header == outer['type'] + ': ' + outer['message']
              and cause['type'] == 'java.lang.IllegalArgumentException'
              and cause['message'] == 'Error occurred when initializing ImageClassifier: '
              'Got 1000 class(es) for output index 0, expected 999 according to the label map.',
              'Task diagnosis')
        nested = 'Caused by: ' + cause['type'] + ': ' + cause['message']
        check(frames.count(nested) == 1, 'Task cause header')
        split = frames.index(nested)
        check_frames(frames[:split], [
            'org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromLibrary',
            'org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromFdAndOptions',
            'org.tensorflow.lite.task.vision.classifier.ImageClassifier.createFromFileAndOptions',
            'org.example.contract.TaskInstrumentation.onStart',
            'android.app.Instrumentation$InstrumentationThread.run',
        ], 'Task construction frames')
        # PrintStackTrace elides the four callers shared with the outer exception.
        check(frames[-1].strip() == '... 4 more', 'Task cause frames')
        check_frames(frames[split + 1:-1], [
            'org.tensorflow.lite.task.vision.classifier.ImageClassifier.initJniWithModelFdAndOptions',
            'org.tensorflow.lite.task.vision.classifier.ImageClassifier.access$000',
            'org.tensorflow.lite.task.vision.classifier.ImageClassifier$1.createHandle',
            'org.tensorflow.lite.task.vision.classifier.ImageClassifier$1.createHandle',
            'org.tensorflow.lite.task.core.TaskJniUtils$1.createHandle',
            'org.tensorflow.lite.task.core.TaskJniUtils.createHandleFromLibrary',
        ], 'Task cause frames')
    else:
        check(data['earliest_failing_stage'] == 'generated_getter'
              and data['generated_getter_status'] == 'FAIL'
              and data['exception_type'] == 'java.lang.IllegalArgumentException'
              and data['exception_message'] == 'Label number 999 mismatch the shape on axis 1'
              and header == data['exception_type'] + ': ' + data['exception_message'],
              'wrapper diagnosis')
        check_frames(frames, [
            'org.tensorflow.lite.support.common.internal.SupportPreconditions.checkArgument',
            'org.tensorflow.lite.support.label.TensorLabel.<init>',
            'org.tensorflow.lite.support.label.TensorLabel.<init>',
            'org.example.contract.ContractModel$Outputs.getProbabilityAsCategoryList',
            'org.example.contract.ContractInstrumentation.onStart',
            'android.app.Instrumentation$InstrumentationThread.run',
        ], 'wrapper getter frames')


def decode(entries, raw, names, task):
    """Check in the observed sequence, using a scatter into the raw output."""
    if task:
        head, = entries
        check(type(head['head_index']) is int and head['head_index'] == 0, 'Task head')
        entries = head['categories']
    check(len(entries) == len(names) == 1000 and len(raw) == 4000, 'record lengths')
    labels = [None] * len(names)
    previous = None
    for rank, item in enumerate(entries):
        key = item['category_index_field']
        check(type(key) is int, 'category index')
        if task:
            check(item['display_name'] == '' and 0 <= key < len(names), 'Task category')
            i = key
        else:
            check(type(item['list_position']) is int and item['list_position'] == rank
                  and key == -1, 'wrapper key')
            i = rank
        score, bits = item['score'], item['score_float_bits']
        check(type(score) in (int, float) and math.isfinite(score) and type(bits) is int
              and struct.pack('<f', score) == struct.pack('<i', bits) == raw[4*i:4*i+4],
              'score, word or raw output differs')
        if task:
            # JSON decimals need not be identical for tied Java float values.
            value = struct.unpack_from('<f', raw, 4*i)[0]
            check(previous is None or previous >= value, 'Task score order')
            previous = value
        check(labels[i] is None and item['label'] == names[i], 'duplicate key or resource mismatch')
        labels[i] = item['label']
    return [item['label'] for item in entries], labels


def audit(file):
    identity = json.loads(PIN.read_bytes())['portable']['focal-20261215.zip']['sha256']
    inventory = json.loads(INPUTS.read_bytes())
    with file.open('rb') as stream:
        check(file_digest(stream, 'sha256').hexdigest() == identity, 'archive digest')
        stream.seek(0)
        with ZipFile(stream) as archive:
            return check_archive(archive, identity, inventory)


def check_archive(archive, identity, inventory):
    models = inventory['model_conditions']
    check(type(models) is list and len(models) == len(CONDITIONS)
          and {m['id'] for m in models} == set(CONDITIONS), 'model condition coverage')
    index = json.loads(archive.read('index.json'))['files']

    def read(name):
        data = archive.read('objects/' + index[name])
        check(sha256(data).hexdigest() == index[name], name)
        return data

    refs = {}
    for item in inventory['p3_reference_prerequisites']:
        name = item['id']
        refs[name] = read('refs2/' + name + '/body')
        check(sha256(refs[name]).hexdigest() == item['body']['expected_sha256'], name)
    order = reference(refs)
    baseline = resource(refs['I01-publisher-model'])[1]
    prefix = 'focal/round/P2/'
    frozen = {f['path']: f['sha256'] for f in
              json.loads(read(prefix + 'EXECUTION_INPUT_FREEZE.json'))['files']}
    dex, raw, rows, devices = {}, {}, [], set()
    remaining = {(arm, condition) for arm in INTERFACES for condition in CONDITIONS}
    failures = set()
    for model in models:
        variant = model['id']
        labels = {DELETION: order[:-1], ROTATION: order[1:] + order[:1]}.get(variant, order)
        tensor, wrapper = {}, {}
        for arm, signature in INTERFACES.items():
            task = arm == 'task'
            apk = f'build/{arm}/{variant}/consumer.apk'
            blob = read(prefix + apk)
            check(sha256(blob).hexdigest() == frozen[apk], 'frozen APK')
            with ZipFile(BytesIO(blob)) as app:
                check(app.namelist().count('assets/model.tflite') == 1, 'asset count')
                asset = app.read('assets/model.tflite')
                digest = sha256(app.read('classes.dex')).hexdigest()
                check(dex.setdefault(arm, digest) == digest, 'within-arm DEX change')
            payload, flat = resource(asset)
            check(lines(payload) == labels, 'packaged label order')
            if variant == 'description_control':
                text = b'Probabilities of the 1000 labels respectively.'
                check(baseline.count(text) == 1 and flat == baseline.replace(text, text.lower()),
                      'description edit')
            else:
                check(flat == baseline, 'unexpected FlatBuffer change')
            base = f'{prefix}executions/primary/{arm}/{variant}/logs/'
            files = collected(read(base + 'evidence-tar.stdout'))
            result = json.loads(files.pop('result.json'))
            devices.add((result['platform'], result['api']))
            check(result['variant'] == variant and result['interface'] == signature
                  and result['api'] == 30
                  and result['loaded_asset_name'] == 'model.tflite'
                  and result['loaded_asset_sha256'] == sha256(asset).hexdigest()
                  == model['primary_model']['expected_sha256'], 'APK to device identity')
            remaining.remove((arm, variant))
            if task and variant == DELETION:
                check_failure(result, True)
                check(not files, 'unexpected Task return on deletion')
                failures.add((arm, None))
                continue
            status = 'model_initialization_status' if task else 'model_loading_status'
            check(result[status] == 'PASS' and [r['input'] for r in result['observations']]
                  == list(IMAGES), 'initialization or input coverage')
            if not task:
                check_loaded_label_count(result, labels)
            for obs in result['observations']:
                image = obs['input']
                rgb = files.pop(image + '-input.rgb')
                check(rgb == read('inputs/inputs/' + image + '-input.rgb')
                      and sha256(rgb).hexdigest() == obs['input_sha256'], 'RGB identity')
                if task:
                    check(obs['classify_inference_and_decoding_status'] == 'PASS', 'classify')
                else:
                    buf = files.pop(image + '-output-0.f32')
                    check(obs['inference_status'] == 'PASS' and len(buf) == 4000
                          and sha256(buf).hexdigest() == obs['raw_output_sha256']
                          and raw.setdefault(image, buf) == buf, 'process or raw bytes')
                    tensor[image] = buf
                    if variant == DELETION:
                        check_failure(obs, False)
                        failures.add((arm, image))
                        continue
                    check(obs['generated_getter_status'] == 'PASS', 'getter')
                data = json.loads(files.pop(image + '-decoded.json'))
                returned, keyed = decode(data, tensor[image], labels, task)
                if not task:
                    wrapper[image] = returned
                    continue
                w = wrapper[image]
                rows.append(dict(condition=variant, image=image,
                                 by_list=sum(a != b for a, b in zip(w, returned)),
                                 by_key=sum(a != b for a, b in zip(w, keyed)),
                                 wrapper_reference=sum(a != b for a, b in zip(w, order)),
                                 task_reference=sum(a != b for a, b in zip(keyed, order)),
                                 first_task_key=data[0]['categories'][0]['category_index_field']))
            check(not files, 'unaccounted observations')
    check(not remaining and failures == {('task', None), ('wrapper', 'gray127'),
                                         ('wrapper', 'rgb_pattern')}, 'stream or deletion coverage')
    check(len(devices) == 1 and len(rows) == 8, 'device or pair count')
    return dict(focal_sha256=identity, dex_sha256=dex, pairs=rows,
                raw_sha256={k: sha256(v).hexdigest() for k, v in raw.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    print(json.dumps(audit(parser.parse_args().archive), indent=2))
