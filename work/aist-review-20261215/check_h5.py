"""Read back Table I and the separate tied-name example from the private focal ZIP."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from compare_returns import CONDITIONS, IMAGES, RECEIPT, compare, require
from crosscheck_streams import INPUTS, check_archive
from score_order import compare_ranks, device_files

PAPER = Path(__file__).resolve().parent / 'manuscript/paper.tex'
ROWS = {'original': 'Original', 'description_control': 'Description',
        'label_permutation': 'Rotation', 'restoration': 'Restoration'}


def read_pairs(bundle, pin):
    # Check both APKs per condition, including deletion and its absent pair.
    check_archive(bundle, pin, json.loads(INPUTS.read_bytes()))
    index = json.loads(bundle.read('index.json'))['files']

    def read(name):
        key = index[name]
        data = bundle.read('objects/' + key)
        require(hashlib.sha256(data).hexdigest() == key, name)
        return data

    background, *reference = read('refs2/F11-explicit-class-order/body').decode().splitlines()
    require(background == 'background', 'Reference offset')
    pairs = {}
    for condition in CONDITIONS:
        model = index[f'inputs/models/{condition}.tflite']
        for arm in ('wrapper', 'task'):
            digest, files = device_files(read, condition, arm)
            require(digest == model, 'Saved model and loaded asset differ')
            for image in IMAGES:
                pairs[condition, image, arm] = json.loads(files[image + '-decoded.json'])
                if arm == 'wrapper':
                    pairs[condition, image, 'raw'] = files[image + '-output-0.f32']
    return pairs, reference


def same(values, field):
    require(len(set(values)) == 1, f'{field} disagree: {values}')
    return values[0]


def counts(pairs, reference, condition, image):
    def join(w, t, reader=compare):
        result = reader(pairs[w, image, 'wrapper'], pairs[t, image, 'task'],
                        pairs[w, image, 'raw'], reference)
        require(result['aligned_score_word_differences'] == 0, f'Score change: {w}, {t}, {image}')
        return result

    r = join(condition, condition, compare_ranks)
    require(r['sorted_score_word_differences'] == 0, 'Score change by rank')
    fixed = same([join('original', condition)['aligned_label_differences'],
                  join(condition, 'original')['aligned_label_differences']], 'Fixed directions')
    external = same([r['wrapper_reference_differences'], r['task_reference_differences']],
                    'Reference counts')
    if image == 'rgb_pattern':
        require(not r['wrapper_ties'], 'Tied scores on pattern')
    return ((r['iteration_label_differences'], r['sorted_label_differences'],
             r['aligned_label_differences'], fixed, external), r['wrapper_ties'])


def table_rows(pairs, reference):
    require(IMAGES == ('gray127', 'rgb_pattern'), 'Input order')
    gray_ties = None
    for condition in CONDITIONS:
        (gray, ties), (pattern, _) = [counts(pairs, reference, condition, i) for i in IMAGES]
        if gray_ties is None:
            gray_ties = ties
        require(ties == gray_ties, 'Gray ties vary by package')
        columns = zip(gray, pattern, strict=True)
        cells = [' / '.join(f'{n:,}' for n in col) if j < 2 else str(same(col, 'Inputs'))
                 for j, col in enumerate(columns)]
        yield ' & '.join([ROWS[condition], *cells])


def check_table(tex, rows):
    # Deliberately limited to the current tab:pairs layout. Fail on a changed schema.
    marker = r'\label{tab:pairs}'
    require(tex.count(marker) == 1, 'Expected one Table I')
    before, after = tex.split(marker)
    caption = before.rsplit(r'\caption{', 1)[-1].split('}', 1)[0]
    require('List and rank show gray / pattern.' in ' '.join(caption.split()), 'Table I inputs')
    table = after.split(r'\end{table}')[0]
    header, body = table.split(r'\midrule')
    headings = ' '.join(header.split())
    require(r'& \multicolumn{3}{c}{Both on candidate} & One on & Each vs.\\' in headings
            and headings.endswith(r'Candidate & List & Rank & Index & original & reference\\'),
            'Table I headings')
    printed = [' '.join(row.split()) for row in body.split(r'\bottomrule')[0].split(r'\\')
               if row.strip()]
    require(printed == rows, f'Table I differs: source {printed}, recomputed {rows}')


def check_copy(wrapper, task, raw, reference):
    original = compare_ranks(wrapper, task, raw, reference)
    edited = [dict(entry) for entry in wrapper]
    ties = original['wrapper_ties']
    require(len(ties) == 2, 'Expected two gray ties')
    for tie in ties:
        positions = tie['wrapper_positions']
        require(len(positions) == 2 and tie['task_indices'] == positions[::-1], 'Tie order')
        a, b = (edited[i] for i in positions)
        require(a['score_float_bits'] == b['score_float_bits'] and a['label'] != b['label'],
                'Expected distinct names with identical score words')
        a['label'], b['label'] = b['label'], a['label']
    changed = compare_ranks(edited, task, raw, reference)
    for result, expected in [(original, (4, 0, 0)), (changed, (0, 4, 4))]:
        require((result['sorted_label_differences'], result['aligned_label_differences'],
                 result['wrapper_reference_differences']) == expected, 'Name differences')
        require(result['task_reference_differences'] == result['sorted_score_word_differences']
                == result['aligned_score_word_differences'] == 0
                and result['sorted_index_differences'] == 4
                and result['score_word_label_multisets_equal'], 'Offline swap invariants')
    return ties


def check_quoted_ties(tex, ties):
    marker = r'Ranks\ \ \quad Wrapper\quad Task\\'
    require(tex.count(marker) == 1, 'Tie example heading')
    quote = tex.split(marker)[1].split(r'\end{quote}')[0]
    lines = []
    for tie in ties:
        start = tie['first_rank']
        groups = ([start, start + 1], tie['wrapper_positions'], tie['task_indices'])
        lines.append(r'\quad '.join(','.join(map(str, group)) for group in groups))
    require([row.strip() for row in quote.split(r'\\')] == lines, 'Printed gray ties')


def review(path):
    pin = json.loads(RECEIPT.read_bytes())['portable']['focal-20261215.zip']['sha256']
    with path.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == pin, 'Focal archive mismatch')
        stream.seek(0)
        with ZipFile(stream) as bundle:
            pairs, reference = read_pairs(bundle, pin)
    rows = list(table_rows(pairs, reference))
    tex = PAPER.read_text()
    check_table(tex, rows)
    ties = check_copy(*(pairs['original', 'gray127', k] for k in ('wrapper', 'task', 'raw')),
                      reference)
    check_quoted_ties(tex, ties)
    return rows, ties


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    rows, ties = review(parser.parse_args().focal_zip)
    print('Table I matches (List, Rank, Index, one original, reference)', *rows, sep='\n')
    print('Original gray, zero-based:', ties)
    print('Offline copy only. Unequal names by rank / index: 4 / 0 -> 0 / 4.')
