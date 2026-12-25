# T38 · Testing the labels returned during an API migration

25 December 2026 UTC · [Manuscript](manuscript/paper.tex) · [Index](../../docs/CURRENT_MANUSCRIPT.json) · [T37 findings](T37_AUDIT.md)

## Revision and simulated review

The revised paper asks how to match entries and where to obtain their
expected names. The observed winner on each input sufficed to catch the
Android rotation. The complete comparison measured the extent. A separate
[synthetic test](https://github.com/lcresearch/landmark-metadata/blob/8c80264fdab202cb192b2c80e8c1afe46950ff27/tests/test_aist_score_order.py#L164-L205)
exchanges two names below the first five ranks. All five expected names
still pass in that test. This distinction addresses the T37 reviewers'
concern about conflating agreement with checking expected values.

| Review | Result or action |
|---|---|
| Two T27 simulations | Both leaned weak reject. Section VII now credits the existing five-class Support tests. Sections I and IV identify the Android-specific contribution, including how to recover a key when the wrapper reports −1. |
| First revised PDF, paper-only simulation | Conditional weak accept for discussion. Clarified the Task fields, use of the term “class index” and the original launcher failure. |
| Technical readback | Verified the index sequences, duplicate-name behavior, public tests and cited Support tests. Restored explicit wording that the strict segmentation collection audit still fails. |
| Final T38 PDF, fresh paper-only simulation | Weak accept for workshop discussion. No blocking inconsistency identified. The reviewer still questioned novelty and the inability to reproduce Table I from public material. |

The reviews are separate AI simulations. Different reviewers read different
drafts. Their judgments provide neither human verification nor a measured
improvement in acceptance probability. T16 keeps the reviewer candidate
local. No Android calls, evidence transfers or human approvals occurred.

## Recheck the additional observations in Section IV

Start with the [three readbacks](SCORE_ORDER.md#recompute-from-the-private-backup)
including the full focal ZIP digest check. Use the same `pack` variable and
checkout. This supplemental check runs on the private archive. It verifies
that the duplicate strings never add a match between different indices and
that both index sequences stay fixed across packages for each input.

```sh
python3 -B - "$pack/focal-20261215.zip" <<'PY'
import hashlib, json, sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, 'work/aist-review-20261215')
from score_order import CONDITIONS, IMAGES, RECEIPT, device_files, require, score

expected = json.loads(RECEIPT.read_bytes())['portable']['focal-20261215.zip']['sha256']
orders = {}
count = 0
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
        for variant in CONDITIONS:
            _, w = device_files(read, variant, 'wrapper')
            _, t = device_files(read, variant, 'task')
            for image in IMAGES:
                name = image + '-decoded.json'
                wrapper = json.loads(w[name])
                task = json.loads(t[name])[0]['categories']
                ranked = sorted(wrapper, key=score, reverse=True)
                keyed = sorted(task, key=lambda row: row['category_index_field'])
                for mode, left, right in [('list', wrapper, task), ('rank', ranked, task),
                                          ('index', wrapper, keyed)]:
                    keys = [(a['list_position'], b['category_index_field'])
                            for a, b in zip(left, right, strict=True)]
                    require(orders.setdefault((image, mode), keys) == keys, 'Order changed')
                    for (i, j), a, b in zip(keys, left, right, strict=True):
                        require((i == j) == (a['label'] == b['label']), 'Key/name discrepancy')
                        count += 1
                    if mode == 'list':
                        matches = [i for i, j in keys if i == j]
                        require(matches == ([879] if image == 'gray127' else []), 'List matches')
require(count == 24000, 'Incomplete comparison')
print(count, 'entry comparisons checked')
PY
```

The check covered eight pairs under three alignments, with 1,000 entries
each. All 24,000 comparisons passed. These are repeated comparisons on
the same lists. Readers without the ZIP can run the [synthetic tests](SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
and [public file checks](PACKAGE_CHECKS.md#reproduce-with-public-inputs).

## Author review copy

Both table environments match T27 byte for byte. The standard and five-line
placeholder builds each fit four pages with tables on pages 2 and 3. Each
has 21 references, all fonts embedded and 28 distinct URL targets matching
the source. The second TeX pass reported no warnings or box errors. The
index identifies the exact standard PDF and source. A new build can have
different PDF metadata. The final byline and disclosure still need author
confirmation and a fresh layout check. Start with [H4 and H5](../rebuild-20261215/ARTIFACT_HANDOFF.md).
