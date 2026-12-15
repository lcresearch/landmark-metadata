"""Join restored classifier outputs to the archived resource, input pins and P3 order."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile

REPO = Path(__file__).resolve().parents[2]
PHASES = {
    'E1': ('original', 'description_control', 'label_deletion', 'label_restoration'),
    'E2': ('original', 'description_control', 'label_permutation', 'permutation_restoration'),
}
REFERENCE_NAMES = {'original', 'label_permutation', 'restoration'}
INPUTS = ('gray127', 'rgb_pattern')


def read(path):
    return json.loads(path.read_bytes())


def require(condition, context):
    if not condition:
        raise ValueError(context)


def review_scores(raw, decoded, labels, reference):
    """Align by list position. The getter leaves Category.index unset."""
    scores = struct.unpack('<1000f', raw)
    require(len(decoded) == len(labels) == len(reference) == 1000, 'incomplete join')
    for i, (entry, word) in enumerate(zip(decoded, struct.unpack('<1000I', raw))):
        require(type(entry['list_position']) is int and entry['list_position'] == i and
                type(entry['category_index_field']) is int and entry['category_index_field'] == -1,
                'unexpected list/index convention')
        bits = entry['score_float_bits']
        require(type(bits) is int and -(2**31) <= bits < 2**32 and bits & 0xffffffff == word,
                'decoded bits')
        value = entry['score']
        require(type(value) in (int, float), 'invalid numeric score')
        try:
            require(math.isfinite(value), 'nonfinite score')
            serialized = struct.unpack('<I', struct.pack('<f', value))[0]
        except (OverflowError, struct.error) as exc:
            raise ValueError('Score cannot be represented as float32') from exc
        require(serialized == word, 'numeric score differs from float32 bits')
        require(entry['label'] == labels[i], 'getter versus resource')
    indices = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:5]
    return {
        'matching_reference_positions': sum(a == b for a, b in zip(labels, reference)),
        'top5': [{'position': i, 'score': scores[i], 'label': labels[i]} for i in indices],
    }


def review(root, experiments, comparison):
    android = root / 'focal/android'
    require([item['output_position'] for item in comparison] == list(range(1000)), 'P3 order')
    reference = [item['reference_display_label'] for item in comparison]
    pins = {row['path']: row['sha256'] for row in read(root / 'inputs/input-recovery.json')['files']}
    scores = {}
    records = []
    for experiment in experiments:
        base = android / experiment
        statics = read(base / 'static-results.json')
        require(len(statics) == 4 and {s['variant'] for s in statics} == set(PHASES[experiment]),
                'variant coverage')
        for row in statics:
            variant = row['variant']
            name = 'restoration' if variant.endswith('_restoration') else variant
            require(row['structural_status'] == row['generation_status'] == 'PASS', 'population or generation')
            model = base / 'variants' / variant / 'model.tflite'
            digest = hashlib.sha256(model.read_bytes()).hexdigest()
            require(digest == pins[f'models/{name}.tflite'] == row['variant_sha256'], 'model pin')
            with zipfile.ZipFile(model) as archive:
                labels = archive.read('labels_without_background.txt').decode('utf-8').splitlines()
            if name in REFERENCE_NAMES:
                require(labels == [item[name]['label'] for item in comparison], 'P3 resource order')
            expected = {'label_deletion': reference[:-1],
                        'label_permutation': reference[1:] + reference[:1]}.get(name, reference)
            require(labels == expected, 'intervention order')
            with zipfile.ZipFile(model.parent / 'build/consumer.apk') as apk:
                require(apk.namelist().count('assets/model.tflite') == 1 and
                        apk.read('assets/model.tflite') == model.read_bytes(), 'APK/model')
            for phase in ('primary', 'replay'):
                folder = base / 'executions' / phase / variant / 'device'
                observed = read(folder / 'result.json')
                require(observed['loaded_asset_sha256'] == digest and observed['variant'] == variant and
                        observed['model_loading_status'] == 'PASS', 'device/model')
                require(Counter(x['input'] for x in observed['observations']) == Counter(INPUTS), 'input coverage')
                for item in observed['observations']:
                    case = item['input']
                    require(item['inference_status'] == 'PASS', 'process')
                    input_bytes = (folder / (case + '-input.rgb')).read_bytes()
                    require(input_bytes == (root / 'inputs/inputs' / (case + '-input.rgb')).read_bytes() and
                            hashlib.sha256(input_bytes).hexdigest() == pins[f'inputs/{case}-input.rgb'],
                            'device input identity')
                    raw = (folder / (case + '-output-0.f32')).read_bytes()
                    require(len(raw) == 4000 and scores.setdefault(case, raw) == raw, 'raw disagreement')
                    result = dict(experiment=experiment, phase=phase, variant=variant, input=case,
                                  raw_sha256=hashlib.sha256(raw).hexdigest())
                    path = folder / (case + '-decoded.json')
                    if name == 'label_deletion':
                        require(not path.exists() and item['generated_getter_status'] == 'FAIL' and
                                item['earliest_failing_stage'] == 'generated_getter' and
                                item['exception_type'] == 'java.lang.IllegalArgumentException' and
                                item['exception_message'] == 'Label number 999 mismatch the shape on axis 1' and
                                'ContractModel$Outputs.getProbabilityAsCategoryList' in item['stack_trace'],
                                'unconfirmed getter failure')
                        result.update(getter='FAIL', exception=item['exception_message'])
                    else:
                        require(item['generated_getter_status'] == 'PASS', 'getter failure')
                        result.update(getter='PASS', **review_scores(raw, read(path), labels, reference))
                        require(result['matching_reference_positions'] == (1 if name == 'label_permutation' else 1000),
                                'reference count differs')
                    records.append(result)
    return {'records': records, 'getter': dict(Counter(r['getter'] for r in records)),
            'scope': 'Known-outcome display-order checks. No class-ID or task-accuracy test.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('copy', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--e1-only', action='store_true')
    parser.add_argument('--comparison', type=Path, help='Recomputed P3 position table')
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.copy.resolve()) or args.output.resolve().is_relative_to(REPO):
        parser.error('Keep reports outside the evidence and repository')
    table = read(args.copy / 'focal/p3-core/display-order-comparison.json')
    if args.comparison:
        require(table == read(args.comparison), 'recomputed position table differs')
    result = review(args.copy, ['E1'] if args.e1_only else PHASES, table)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    print(result['getter'])


if __name__ == '__main__':
    main()
