"""Reconstruct aligned category pairs on the host using the sealed P2 Support JAR."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_h5 import read_pairs
from compare_returns import CONDITIONS, IMAGES, RECEIPT, compare, require

JAR = 'focal/round/P2/dependencies/tensorflow-lite-support-api/classes.jar'
JAR_SHA256 = '15d59ab34528d75908306432715e522a278f781ba6f4802d6b41917a5838a59d'


def rows(pairs, reference):
    for condition in CONDITIONS:
        for image in IMAGES:
            wrapper, heads, raw = (pairs[condition, image, key] for key in ('wrapper', 'task', 'raw'))
            # Checks positions, unset wrapper indices, Task coverage, and the raw tensor.
            result = compare(wrapper, heads, raw, reference)
            require(result['aligned_label_differences'] == result['aligned_score_word_differences'] == 0,
                    'The recorded labels or score bits differ')
            task = {c['category_index_field']: c for c in heads[0]['categories']}
            for i, w in enumerate(wrapper):
                t = task[i]
                fields = [w['label'], str(w['score_float_bits']), t['label'], t['display_name'],
                          str(t['score_float_bits']), str(t['category_index_field'])]
                require(all(not set(field).intersection('\t\r\n') for field in fields), 'Invalid TSV field')
                yield '\t'.join(fields) + '\n'


def review(path):
    pin = json.loads(RECEIPT.read_bytes())['portable']['focal-20261215.zip']['sha256']
    with path.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == pin, 'Focal archive mismatch')
        stream.seek(0)
        with ZipFile(stream) as bundle:
            pairs, reference = read_pairs(bundle, pin)
            require(json.loads(bundle.read('index.json'))['files'][JAR] == JAR_SHA256, 'P2 JAR pin')
            jar = bundle.read('objects/' + JAR_SHA256)
            require(sha256(jar).hexdigest() == JAR_SHA256, 'P2 JAR bytes')
    with TemporaryDirectory() as directory:
        lib = Path(directory) / 'support.jar'
        lib.write_bytes(jar)
        source = Path(__file__).with_name('CategoryEquality.java')
        subprocess.run(['java', '-cp', lib, source, '--recorded'], check=True,
                       input=''.join(rows(pairs, reference)).encode('utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focal_zip', type=Path)
    review(parser.parse_args().focal_zip)
