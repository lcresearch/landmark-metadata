"""Compare five pinned EfficientNet packages against the original file and external display order.

Read either reconstructed public inputs or the restored December inputs.
This post hoc comparison needs no Android records and performs no inference.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
from zipfile import ZipFile

from crosscheck_streams import INPUTS, LABELS, check, lines, resource


CONDITIONS = ('original', 'description_control', 'label_deletion', 'label_permutation', 'restoration')
REFERENCE = 'F11-explicit-class-order'


def verify(data, pin, name):
    check(len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['expected_sha256'],
          f'Input differs from pinned bytes: {name}')


def compare(model, original_sha256, reference):
    payload, _ = resource(model)
    labels = lines(payload)
    package_hash = sha256(model).hexdigest()
    # A missing last entry would disappear in a comparison of zipped pairs alone.
    return dict(package_sha256=package_hash,
                package_matches_original=package_hash == original_sha256,
                label_sha256=sha256(payload).hexdigest(),
                label_count=len(labels),
                ordered_labels_match=labels == reference,
                unequal_present_positions=sum(a != b for a, b in zip(labels, reference)),
                missing_positions=max(0, len(reference) - len(labels)),
                extra_positions=max(0, len(labels) - len(reference)))


def timestamp_fields(model):
    """Locate both copies of the DOS time/date for this single-member, comment-free ZIP."""
    with ZipFile(BytesIO(model)) as archive:
        check(archive.namelist() == [LABELS] and not archive.comment, 'Unexpected ZIP layout')
        local = archive.getinfo(LABELS).header_offset
    check(model[-22:-18] == b'PK\x05\x06', 'Expected final ZIP directory record')
    central = struct.unpack_from('<I', model, len(model) - 6)[0]
    check(model[local:local+4] == b'PK\x03\x04' and model[central:central+4] == b'PK\x01\x02',
          'ZIP header offsets')
    offsets = (local + 10, central + 12)
    a, b = offsets
    check(model[a:a+4] == model[b:b+4], 'Inconsistent timestamp fields')
    return offsets


def restoration_diff(original, restored):
    """Report the actual byte offsets. Never mask timestamps for the digest check."""
    check(len(original) == len(restored), 'Unequal package lengths')
    offsets = timestamp_fields(original)
    check(offsets == timestamp_fields(restored), 'ZIP layout changed')
    # Compare the potentially large prefix in bulk, then inspect every remaining byte.
    start = offsets[0] - 10
    check(original[:start] == restored[:start], 'Restored model prefix changed')
    positions = [i for i in range(start, len(original)) if original[i] != restored[i]]
    allowed = {i for offset in offsets for i in range(offset, offset + 4)}
    check(set(positions) <= allowed, 'Non-timestamp ZIP difference')
    return dict(timestamp_field_offsets=offsets, changed_byte_offsets=positions)


def review(models, reference_file):
    inventory = json.loads(INPUTS.read_bytes())
    cases = inventory['model_conditions']
    check(tuple(row['id'] for row in cases) == CONDITIONS, 'Unexpected package inventory')
    ref_pin, = [r['body'] for r in inventory['p3_reference_prerequisites'] if r['id'] == REFERENCE]
    external = reference_file.read_bytes()
    verify(external, ref_pin, REFERENCE)
    background, *reference = lines(external)
    check(background == 'background' and len(reference) == 1000, 'Background rule')

    baseline = cases[0]['primary_model']['expected_sha256']
    rows = []
    endpoints = {}
    for case in cases:
        name = case['id']
        model = (models / (name + '.tflite')).read_bytes()
        verify(model, case['primary_model'], name)
        row = compare(model, baseline, reference)
        check(case['associated_file']['member'] == LABELS
              and row['label_sha256'] == case['associated_file']['expected_sha256'], 'Label pin')
        rows.append(dict(condition=name, **row))
        if name in ('original', 'restoration'):
            endpoints[name] = model
    delta = restoration_diff(endpoints['original'], endpoints['restoration'])
    return dict(original_sha256=baseline, reference_sha256=sha256(external).hexdigest(),
                reference_count=len(reference), member=LABELS, rows=rows,
                restoration_vs_original=delta, new_inference=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', type=Path, help='Directory of the five pinned .tflite files')
    parser.add_argument('reference', type=Path, help='Pinned ImageNetLabels.txt including background')
    args = parser.parse_args()
    print(json.dumps(review(args.models, args.reference), indent=2))
