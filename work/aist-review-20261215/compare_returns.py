"""Compare recorded Android category lists in iteration order, by key and against P3.

Read only the sealed December focal ZIP. This post hoc comparison supplements
the existing execution and publisher-chain audits. It runs no model.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile


RECEIPT = Path(__file__).resolve().parents[1] / 'rebuild-20261215/evidence-index.json'
CONDITIONS = ('original', 'description_control', 'label_permutation', 'restoration')
IMAGES = ('gray127', 'rgb_pattern')
SIZE = 1000


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def score_word(value):
    require(type(value) in (int, float), 'Expected a numeric score')
    try:
        require(math.isfinite(value), 'Nonfinite score')
        return struct.unpack('<i', struct.pack('<f', value))[0]
    except (OverflowError, struct.error) as exc:
        raise ValueError('Score outside float32 range') from exc


def compare(wrapper, heads, raw, reference):
    """Use the position of each wrapper entry and the index of each Task entry."""
    require(len(heads) == 1 and type(heads[0]['head_index']) is int
            and heads[0]['head_index'] == 0, 'Expected only head zero')
    task = heads[0]['categories']
    require(len(wrapper) == len(task) == len(reference) == SIZE, 'Incomplete category coverage')
    require(len(raw) == SIZE * 4, 'Incomplete wrapper tensor')
    words = struct.unpack(f'<{SIZE}i', raw)
    by_index = {}
    for item in task:
        i = item['category_index_field']
        require(type(i) is int and 0 <= i < SIZE and i not in by_index, 'Invalid Task index')
        require(item['display_name'] == '', 'Unexpected localized Task name')
        by_index[i] = item
    aligned = [by_index[i] for i in range(SIZE)]
    for i, (left, right) in enumerate(zip(wrapper, aligned)):
        require(type(left['list_position']) is int and left['list_position'] == i
                and type(left['category_index_field']) is int
                and left['category_index_field'] == -1, 'Unexpected wrapper order or index')
        for item in (left, right):
            require(isinstance(item['label'], str), 'Missing label')
            require(type(item['score_float_bits']) is int
                    and item['score_float_bits'] == score_word(item['score']),
                    'Inconsistent score fields')
        require(left['score_float_bits'] == words[i], 'Wrapper raw score differs')
    top = max(range(SIZE), key=lambda i: wrapper[i]['score'])
    return {
        'iteration_label_differences': sum(w['label'] != t['label'] for w, t in zip(wrapper, task)),
        'aligned_label_differences': sum(w['label'] != t['label'] for w, t in zip(wrapper, aligned)),
        'aligned_score_word_differences': sum(w['score_float_bits'] != t['score_float_bits']
                                              for w, t in zip(wrapper, aligned)),
        'wrapper_reference_differences': sum(w['label'] != r for w, r in zip(wrapper, reference)),
        'task_reference_differences': sum(t['label'] != r for t, r in zip(aligned, reference)),
        'task_first_index': task[0]['category_index_field'],
        'top_position': top,
        'top_label_matches_reference': wrapper[top]['label'] == reference[top],
    }


def review(archive):
    receipt = json.loads(RECEIPT.read_bytes())
    pin = receipt['portable']['focal-20261215.zip']['sha256']
    with archive.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == pin, 'Focal archive hash mismatch')
        stream.seek(0)
        with zipfile.ZipFile(stream) as bundle:
            index = json.loads(bundle.read('index.json'))['files']

            def read(name):
                key = index[name]
                data = bundle.read('objects/' + key)
                require(hashlib.sha256(data).hexdigest() == key, name)
                if name in receipt['selected_portable_members']:
                    require(key == receipt['selected_portable_members'][name]['sha256'], name)
                return data

            reference = read('refs2/F11-explicit-class-order/body').decode().splitlines()
            require(len(reference) == SIZE + 1 and reference[0] == 'background', 'Background rule')
            reference = reference[1:]
            positions = json.loads(read('focal/p3-core/display-order-comparison.json'))
            require([(p['output_position'], p['reference_display_label']) for p in positions]
                    == list(enumerate(reference)), 'Reference differs from pinned P3 table')
            rows = []
            for condition in CONDITIONS:
                for image in IMAGES:
                    lists = {}
                    for consumer in ('wrapper', 'task'):
                        base = f'focal/round/P2/executions/primary/{consumer}/{condition}/device/'
                        result = json.loads(read(base + 'result.json'))
                        require(result['variant'] == condition and
                                result['loaded_asset_sha256'] == index[f'inputs/models/{condition}.tflite'],
                                'Model mismatch')
                        require(read(base + image + '-input.rgb') == read(f'inputs/inputs/{image}-input.rgb'),
                                'Input mismatch')
                        lists[consumer] = json.loads(read(base + image + '-decoded.json'))
                        if consumer == 'wrapper':
                            raw = read(base + image + '-output-0.f32')
                    rows.append(dict(condition=condition, image=image,
                                     **compare(lists['wrapper'], lists['task'], raw, reference)))
    return dict(archive_sha256=pin, scope='Eight successful pairs only. Deletion yields no pair.',
                new_inference=False, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    print(json.dumps(review(parser.parse_args().focal_zip), indent=2, allow_nan=False))
