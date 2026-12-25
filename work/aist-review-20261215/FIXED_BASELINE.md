# T39 · What if one API keeps the original package?

[Table I](SCORE_ORDER.md) compares both APIs on each candidate. This
post hoc comparison asks what changes when **one API keeps its original
return** for the same input. It reuses the same 16 full lists and two
inputs. We changed which records were paired and ran no new inference.

| Package on the varying side | Both APIs on that package | Original wrapper vs. varying Task | Varying wrapper vs. original Task |
|---|---:|---:|---:|
| Original | 0 | 0 | 0 |
| Description control | 0 | 0 | 0 |
| Rotation | 0 | 999 | 999 |
| Restoration | 0 | 0 | 0 |

Cells count unequal names by class index out of 1,000 on **each** input.
All aligned float32 score words matched. Deletion produced no list on
either side. Each column uses a different comparison of the same records.
The original row repeats the same comparison in all columns.

Holding one side fixed detects change relative to a release. A team can
use that comparison without an external list if it wants to preserve the
approved order. It cannot decide whether the original order was right or
whether a change was intended. Checking a proposed mapping requires an
independently chosen expectation. Here the publisher-linked list happens
to agree with the original return in full.

## Read back the fixed comparisons

Use Python 3.11+ and set `pack` as in the [private readback](SCORE_ORDER.md#recompute-from-the-private-backup).
First verify the three report digests there. The [maintained stream reader](crosscheck_streams.py)
now additionally compares each wrapper's pre-inference label count to the
packaged list, including deletion. This check already existed in the separate
[reviewer verifier](../reviewer-package-20261218/verify_bundle.py).
Rechecking the archive produced the same stream report digest.
The counts refer to the five wrapper instances in the same-device run.

From the repository root, run the following comparison. It verifies each
package and input separately. The wrapper's verified positions are the keys,
and Task supplies its head-zero indices. The two packages in a comparison
may differ. The comparison rejects score changes, incomplete keys and
invalid wrapper observations. Only the wrapper has a recorded raw tensor.

```sh
python3 -B - "$pack/focal-20261215.zip" <<'PY'
import hashlib, json, sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, 'work/aist-review-20261215')
from score_order import CONDITIONS, IMAGES, RECEIPT, device_files, require, compare

expected = json.loads(RECEIPT.read_bytes())['portable']['focal-20261215.zip']['sha256']
with Path(sys.argv[1]).open('rb') as stream:
    require(hashlib.file_digest(stream, 'sha256').hexdigest() == expected, 'Archive mismatch')
    stream.seek(0)
    with ZipFile(stream) as archive:
        index = json.loads(archive.read('index.json'))['files']

        def read(name):
            key = index[name]
            data = archive.read('objects/' + key)
            require(hashlib.sha256(data).hexdigest() == key, name)
            return data

        bg, *reference = read('refs2/F11-explicit-class-order/body').decode().splitlines()
        require(bg == 'background', 'Unexpected reference offset')
        def load(package, arm):
            digest, files = device_files(read, package, arm)
            require(digest == index[f'inputs/models/{package}.tflite'], 'Asset mismatch')
            return files

        for arm in ('wrapper', 'task'):
            fixed = load('original', arm)
            for package in CONDITIONS:
                if arm == 'wrapper':
                    w, t = fixed, load(package, 'task')
                else:
                    w, t = load(package, 'wrapper'), fixed
                for image in IMAGES:
                    name = image + '-decoded.json'
                    result = compare(json.loads(w[name]), json.loads(t[name]),
                                     w[image + '-output-0.f32'], reference)
                    require(result['aligned_score_word_differences'] == 0, 'Score change')
                    print(arm, package, image, result['aligned_label_differences'])
PY
```

The command prints the fixed API, candidate on the other side, input and
unequal label count. On 25 December 2026 UTC the 16 lines of stdout,
including the final LF, had SHA-256
`1c29db47ee7a614282c3206c522825ee89adaa2072b59b837a3172b2faada053`.
These are comparisons of existing outcomes. No human verification or
reviewer access took place. The [public host checks](PUBLIC_CHECKS.md)
use public packages and synthetic scores independently of this archive.
