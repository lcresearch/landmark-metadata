"""Post hoc score-order baseline for the eight successful Android Table I pairs.

Run from a full checkout with Python 3.11+ and the sealed December focal ZIP.
This supplements the existing paired and stream audits. No model is executed.
"""
import argparse
from collections import Counter
import hashlib
from itertools import groupby
import json
from pathlib import Path
import struct
from zipfile import ZipFile

from compare_returns import CONDITIONS, IMAGES, RECEIPT, compare, require
from crosscheck_streams import collected


def score(entry):
    """Recover the recorded Java float, independent of JSON decimal precision."""
    return struct.unpack('<f', struct.pack('<i', entry['score_float_bits']))[0]


def pairs(entries):
    return Counter((e['score_float_bits'], e['label']) for e in entries)


def verify_ranks(ranked, raw):
    """Cross-check every rank by counting in the wrapper's raw tensor order."""
    values = struct.unpack(f'<{len(ranked)}f', raw)
    for rank, entry in enumerate(ranked):
        i = entry['list_position']
        # Larger scores precede this one, followed by earlier positions tied with it.
        x = values[i]
        expected = sum(y > x for y in values) + values[:i].count(x)
        require(rank == expected, 'Rank differs from raw tensor count')


def compare_ranks(wrapper, heads, raw, reference):
    # Validate head, complete unique keys, finite scores, labels and raw words
    # before inspecting ranks. Keep the original lists intact for Table I.
    baseline = compare(wrapper, heads, raw, reference)
    task = heads[0]['categories']
    require(all(score(a) >= score(b) for a, b in zip(task, task[1:])),
            'Task return is not in descending score order')
    # Python's stable sort retains tensor order for equal numeric scores.
    # Task remains in the order returned by classify, including ties.
    ranked = sorted(wrapper, key=score, reverse=True)
    verify_ranks(ranked, raw)
    # The pinned paired reader selects its maximum from JSON decimals. In
    # this report use the verified float32 order for both top fields.
    top = ranked[0]['list_position']
    baseline['top_position'] = top
    baseline['top_label_matches_reference'] = ranked[0]['label'] == reference[top]
    different_labels, different_keys, different_words = [], [], []
    for rank, (w, t) in enumerate(zip(ranked, task, strict=True)):
        if w['label'] != t['label']:
            different_labels.append(rank)
        if w['list_position'] != t['category_index_field']:
            different_keys.append(rank)
        if w['score_float_bits'] != t['score_float_bits']:
            different_words.append(rank)

    ties = []
    start = 0
    for _, entries in groupby(ranked, key=score):
        group = list(entries)
        end = start + len(group)
        if len(group) > 1:
            ties.append(dict(first_rank=start,
                             wrapper_positions=[w['list_position'] for w in group],
                             task_indices=[t['category_index_field'] for t in task[start:end]]))
        start = end

    counts = Counter(entry['label'] for entry in wrapper)
    return dict(
        **baseline,
        categories=len(wrapper),
        sorted_label_differences=len(different_labels),
        sorted_index_differences=len(different_keys),
        sorted_score_word_differences=len(different_words),
        ranks_with_different_labels=different_labels,
        ranks_with_different_indices=different_keys,
        ranks_with_different_score_words=different_words,
        distinct_wrapper_score_words=len({w['score_float_bits'] for w in wrapper}),
        wrapper_ties=ties,
        repeated_wrapper_labels={name: n for name, n in counts.items() if n > 1},
        score_word_label_multisets_equal=pairs(wrapper) == pairs(task),
    )


def device_files(read, condition, arm):
    """Bind the records used here to the original collection stream."""
    base = f'focal/round/P2/executions/primary/{arm}/{condition}/'
    files = collected(read(base + 'logs/evidence-tar.stdout'))
    for name, data in files.items():
        require(data == read(base + 'device/' + name), f'{base}{name}: collection mismatch')
    result = json.loads(files['result.json'])
    require(result['variant'] == condition, 'Wrong model condition')
    require([o['input'] for o in result['observations']] == list(IMAGES), 'Input coverage')
    stage = ('generated_getter_status' if arm == 'wrapper'
             else 'classify_inference_and_decoding_status')
    for obs in result['observations']:
        rgb = files[obs['input'] + '-input.rgb']
        require(obs[stage] == 'PASS', 'Unsuccessful call')
        require(rgb == read('inputs/inputs/' + obs['input'] + '-input.rgb')
                and hashlib.sha256(rgb).hexdigest() == obs['input_sha256'], 'Mismatched input')
        if arm == 'wrapper':
            raw = files[obs['input'] + '-output-0.f32']
            require(obs['inference_status'] == 'PASS'
                    and hashlib.sha256(raw).hexdigest() == obs['raw_output_sha256'],
                    'Wrapper process or raw output mismatch')
    return result['loaded_asset_sha256'], files


def review(archive):
    pin = json.loads(RECEIPT.read_bytes())['portable']['focal-20261215.zip']['sha256']
    rows = []
    with archive.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == pin, 'Focal archive hash mismatch')
        stream.seek(0)
        with ZipFile(stream) as bundle:
            index = json.loads(bundle.read('index.json'))['files']

            def read(name):
                key = index[name]
                data = bundle.read('objects/' + key)
                require(hashlib.sha256(data).hexdigest() == key, name)
                return data

            background, *reference = read('refs2/F11-explicit-class-order/body').decode().splitlines()
            require(background == 'background', 'Background rule')
            for condition in CONDITIONS:
                w_hash, w = device_files(read, condition, 'wrapper')
                t_hash, t = device_files(read, condition, 'task')
                model = index[f'inputs/models/{condition}.tflite']
                require(w_hash == t_hash == model, 'Different model assets')
                for image in IMAGES:
                    name = image + '-decoded.json'
                    comparison = compare_ranks(json.loads(w[name]), json.loads(t[name]),
                                               w[image + '-output-0.f32'], reference)
                    rows.append(dict(condition=condition, image=image, model_sha256=model,
                                     input_sha256=index[f'inputs/inputs/{image}-input.rgb'],
                                     **comparison))
    return dict(archive_sha256=pin, new_inference=False, post_hoc=True,
                scope='Successful P2 pairs only. Deletion yielded no pair.',
                order='Wrapper stable descending float32. Task as returned. Zero-based ranks.',
                rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    print(json.dumps(review(parser.parse_args().focal_zip), indent=2, allow_nan=False))
