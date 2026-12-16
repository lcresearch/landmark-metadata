# Comparing the same Android returns three ways

Table I is a post hoc analysis of the 15 December 2026 same-device classifier
records. It compares 16 successful category lists from one model and two inputs.
Deletion contributes no pair. Its generated getter threw after processing, and
Task rejected the asset at construction. See [claims C1–C14](../rebuild-20261215/CLAIM_EVIDENCE.md)
and the [corrected readback](../rebuild-20261215/REVIEW_FIXES.md) for execution,
preservation and failure evidence. No new inference was performed.

## What the comparisons count

Each entry counts unequal labels among 1,000, for gray / patterned inputs.
The last two columns use the same external order. A label is the string from
`getLabel()`. Task's separate localized field was empty.

| Package | Wrapper vs Task by list position | Wrapper vs Task by output index | Wrapper vs reference | Task vs reference |
|---|---:|---:|---:|---:|
| Original | 999 / 1,000 | 0 / 0 | 0 / 0 | 0 / 0 |
| Description control | 999 / 1,000 | 0 / 0 | 0 / 0 | 0 / 0 |
| Left rotation | 999 / 1,000 | 0 / 0 | 999 / 999 | 999 / 999 |
| Restoration | 999 / 1,000 | 0 / 0 | 0 / 0 | 0 / 0 |

1. Compare the two lists as returned. The wrapper starts at output 0. Task
   starts at 649 on gray and 904 on the patterned input. Comparing the first
   entries pairs different outputs, including on the original package.
2. Key the wrapper by zero-based tensor order. Its category index field is −1.
   The packaged getter uses the label iterator and successive float-array
   positions. We checked all 8,000 wrapper score words in the successful pairs
   against the corresponding wrapper raw bytes. Task returns categories in
   descending score order in these records. Use its indices even at tied scores.
   Key Task head 0 by each category's returned index. Require every index from 0
   through 999 exactly once in each list. After this join the returned float32
   words also agree at all positions of all eight pairs. Only the wrapper has
   an observed raw output. The Task comparison uses its public return.
3. Compare each keyed label against the external list after dropping background.
   The two consumers agree with each other even when they share the rotated
   labels. The top label also detects this particular edit on both inputs.
   The 999 count measures the extent of the change. It conveys no accuracy result.

## Public check of the reference arithmetic

The [Lite card](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/assets/docs/tensorflow/models/efficientnet/lite0/fp32/lite/2.md#L1-L5)
names its [parent](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/assets/docs/tensorflow/models/efficientnet/lite0/classification/1.md#L77-L83).
The parent instructs readers to skip the first line of
[ImageNetLabels.txt](https://storage.googleapis.com/download.tensorflow.org/data/ImageNetLabels.txt).
Save that file outside the checkout and run the snippet from its directory.
Stop on digest drift. The URL has no version.

```python
from hashlib import sha256
from pathlib import Path
data = Path("ImageNetLabels.txt").read_bytes()
if sha256(data).hexdigest() != "536feacc519de3d418de26b2effb4d75694a8c4c0063e36499a46fa8061e2da9":
    raise ValueError("Different label snapshot")
background, *names = data.decode().splitlines()
rotated = names[1:] + names[:1]
print(background, len(names), sum(a != b for a, b in zip(names, rotated)))
print([(i, a) for i, (a, b) in enumerate(zip(names, rotated)) if a == b])
print(names[904], rotated[904])
```

Expected results are `background 1000 999`, `[(638, 'maillot')]` and
`window screen window shade`. This calculation checks only the list arithmetic.
It cannot confirm what Android returned. The [P3 analysis](../../experiment/run/analyze_p3_core.py)
connects the publisher and TFHub artifacts through matching ordered graph,
165 non-metadata buffers and label payload. H4 still requires human review of
that bridge. The later catalog and external string list do not establish stable
class IDs or a historical training order.

## Readback with private evidence

Use the [restore instructions](../rebuild-20261215/README.md#verify-the-private-backup)
and [receipt](../rebuild-20261215/evidence-index.json). From the repository
root run Python 3.11 or newer. Keep `pack` set to the directory of the four
extracted files from the restore procedure.

```sh
out="$(mktemp -d)"
python3 -B work/aist-review-20261215/compare_returns.py "$pack/focal-20261215.zip" > "$out/paired.json"
sha256sum "$out/paired.json"
```

The [reader](compare_returns.py) verifies the outer ZIP and the logical members
it uses. The run with CPython 3.12.14 on Linux produced
`fdfec03f33ab34a84aab785c4906f2e1198e37fe2dec5dc6dace6207fb742063`
for the JSON including its trailing newline. The input ZIP SHA-256 is
`d33dd95e6e62925378009885a65c2d7b8662fde16a1522c08bbd77f8216aa327`.

| Item | Logical paths inside the archive |
|---|---|
| Consumer returns | `focal/round/P2/executions/primary/{wrapper,task}/{condition}/device/{gray127,rgb_pattern}-decoded.json` |
| Model and image identity | Sibling `result.json` and `*-input.rgb` against `inputs/models/{condition}.tflite` and `inputs/inputs/*-input.rgb` |
| Observed raw words | Wrapper sibling `*-output-0.f32` |
| Ordered label strings | `refs2/F11-explicit-class-order/body`, compared to `focal/p3-core/display-order-comparison.json` |

The earlier P3 comparison covered original, rotation and restoration. This
reader additionally compares the saved description-control lists with the same
reference. It reuses the recorded P2 outputs and P3 reference. The original
execution and reference checks remain necessary. The [regression tests](../../tests/test_aist_returns.py)
use synthetic lists and require no private files. Device records remain private.
Reviewer access and [human checks H4 and H5](../rebuild-20261215/ARTIFACT_HANDOFF.md)
are pending.

## Cross-check from the collection streams

After the complete [execution readback](../rebuild-20261215/README.md#inspect-the-portable-copies),
use a second calculation from the repository root with the same `pack` and
a fresh external output directory.

```sh
set -eu
out="$(mktemp -d)"
python3 -B work/aist-review-20261215/crosscheck_streams.py "$pack/focal-20261215.zip" > "$out/streams.json"
sha256sum "$out/streams.json"
```

The [second reader](crosscheck_streams.py) reads the ten original collection
streams under `focal/round/P2/executions/primary/*/*/logs/evidence-tar.stdout`.
It extracts the associated file from each frozen APK, verifies the asset digest
seen on the device, and joins each returned score directly to its wrapper raw
bytes. It checks both deletion stacks in the wrapper and the Task cause chain.
It uses no extracted device JSON, earlier paired output or P3 position table.
On the same archive its output SHA-256 was
`e418557147b1c92e32f04077e57a267e8876d6209c3dcea1e07a0e105bc0de9d`.

The extra FlatBuffer byte comparison is specific to the two pinned files.
Their metadata vectors have different lengths. The reader checks the
corresponding pointer adjustments and the identical suffix after those vectors.
Retain the schema-aware P3 graph comparison and the separate card check.
Both calculations share the same device observations. Neither authenticates
their historical origin or supplies independent human verification.
