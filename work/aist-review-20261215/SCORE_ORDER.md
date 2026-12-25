# Can sorting by score replace the class index?

17 December 2026 · T04–T05 · [Table I](manuscript/paper.tex) · [Reader](score_order.py) · [Tests](../../tests/test_aist_score_order.py)

Sorting left four unequal labels on the gray input in every successful
condition. The four ranks contained two pairs of tied scores. The returned
labels and score bits agreed at every class index.

This is a post hoc comparison of known [observations](REVIEW_20261216.md).
It uses one classifier, four conditions and two inputs from the same P2
Android comparison. The 16 lists yield eight pairs. Deletion produced no
pair because the wrapper getter threw and Task rejected construction.
No new inference, device run or human review took place.

## Comparison rule

1. Recover the numeric float32 scores from the recorded words. Check the
   wrapper's original list positions against the raw output. Require head zero
   and complete, unique Task indices from 0 through 999.
2. Sort only the wrapper by descending numeric score. Preserve its tensor
   order for equal scores. The rank report takes `top_position` and
   `top_label_matches_reference` from the first ranked wrapper entry.
   Distinct JSON decimals can encode the same float32 score. Verify that
   Task scores are nonincreasing and keep the order returned by `classify`,
   including `task_first_index` on ties.
3. Check every wrapper rank a second way using the raw tensor. For position
   `i`, count all scores greater than its score and add the number of equal
   scores at positions below `i`. All ranks and indices start at zero.
4. At each rank, compare the score word, class index and returned label
   separately. The wrapper key is the position **before** sorting. Its
   category index field is −1. Task supplies the class index. Task's raw
   output was unobserved.

## Results from the sealed lists

Each cell gives unequal labels per 1,000 entries for `gray127` / `rgb_pattern`.
The first three columns of counts compare the two APIs. The last compares
each API separately by index with the [external order](EVIDENCE.md).

| Condition | List position | Score rank | Class index | Each vs. reference |
|---|---:|---:|---:|---:|
| `original` | 999 / 1,000 | 4 / 0 | 0 / 0 | 0 / 0 |
| `description_control` | 999 / 1,000 | 4 / 0 | 0 / 0 | 0 / 0 |
| `label_permutation` | 999 / 1,000 | 4 / 0 | 0 / 0 | 999 / 999 |
| `restoration` | 999 / 1,000 | 4 / 0 | 0 / 0 | 0 / 0 |

All 8,000 ranks matched in score bits. The pattern had 1,000 distinct
score words. Gray had 998. For each gray pair the only unequal labels and
indices occurred at the following ranks.

| Ranks | Stable wrapper positions | Task class indices |
|---|---|---|
| 551, 552 | 133, 788 | 788, 133 |
| 705, 706 | 828, 925 | 925, 828 |

The [Support 0.4.4 comparator](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/cc/task/vision/image_classifier.cc#L456-L471)
compares scores alone. The tie order above describes the saved returns.
Other configurations may order ties differently. No label disagreement
remained after matching class indices. The two APIs still shared the
rotation relative to the external display strings.

Each list contained two occurrences each of `crane` and `maillot`.
An order-independent comparison of (score word, label) pairs retained
multiplicity and matched in all eight comparisons. It drops the class key.
A **synthetic** regression exchanges two tied class indices and their names.
Both rank labels and the multiset still match, while the keyed comparison
reports two unequal labels. This example concerns test coverage only.

## Recompute from the private backup

Use the [restore procedure](../rebuild-20261215/README.md#verify-the-private-backup)
and keep `pack` set to the directory containing `focal-20261215.zip`. From
the repository root with Python 3.11 or newer, run the commands below.
The [original readers](EVIDENCE.md) at revision `00c049c` cover list order,
index alignment and the reference. Use this checkout for the rank column.

```sh
set -eu
out="$(mktemp -d)"
src=work/aist-review-20261215
python3 -B "$src/compare_returns.py" "$pack/focal-20261215.zip" > "$out/paired.json"
python3 -B "$src/crosscheck_streams.py" "$pack/focal-20261215.zip" > "$out/streams.json"
python3 -B "$src/score_order.py" "$pack/focal-20261215.zip" > "$out/score-order.json"
(cd "$out" && sha256sum -c - <<'SUMS'
fdfec03f33ab34a84aab785c4906f2e1198e37fe2dec5dc6dace6207fb742063  paired.json
e418557147b1c92e32f04077e57a267e8876d6209c3dcea1e07a0e105bc0de9d  streams.json
bda0ad281a3ebb379526aa83f73a25c0cd91abdd0ec4a3b11d0e05ea3de60381  score-order.json
SUMS
)
```

The rank reader checks the [receipt](../rebuild-20261215/evidence-index.json)
for ZIP SHA-256 `d33dd95e6e62925378009885a65c2d7b8662fde16a1522c08bbd77f8216aa327`.
It verifies the hashes of the objects it reads, compares the original
`logs/evidence-tar.stdout` members with the sibling `device/` files for each
successful arm, and checks input bytes and loaded model identities. It
reuses the original validation and tar parsing routines. The rank JSON was
byte-identical on Linux with CPython 3.12.14 and 3.13.5.

## Run synthetic regressions without private data

```sh
python3 -B -m unittest discover -s tests -p test_aist_score_order.py -v
```

These tests cover distinct scores, tied ranks in matching and reversed
order, duplicate labels and multiplicity, decimal rounding, signed zeros,
malformed records and mixed collection files. They exercise the reader.
Only a readback with the pinned archive verifies the device observations.

## T37 · What does checking only five names cover?

Run this example from the repository root with Python 3.11 or newer. It
uses the same comparison function as Table I with artificial lists. It
needs no model, private archive, third-party Python package or network.

```sh
python3 -B tests/test_aist_score_order.py -v SyntheticLabelTest
```

The [two tests](../../tests/test_aist_score_order.py) specify an expected
sequence of 1,000 unique strings, `name-0` through `name-999`. The scores
in tensor order start at 6, 7, 5, 4, 3, 2, 2 and continue decreasing by one.
The wrapper list starts in tensor order. Stable sorting puts indices
1, 0, 2, 3, 4, 5, 6 first. The Task fixture lists 1, 0, 2, 3, 4, 6, 5.
Only the tied indices 5 and 6 differ after sorting. The expected names
stay fixed when both fixtures receive the same edit.

| Shared names | Unequal between lists by position / rank / index | Unequal to expected names at first five ranked indices per list | Unequal to expected names at all indices per list |
|---|---:|---:|---:|
| Original | 4 / 2 / 0 | 0 | 0 |
| Rotate all names one place left | 4 / 2 / 0 | 5 | 1,000 |
| Exchange names at indices 5 and 6 | 4 / 2 / 0 | 0 | 2 |

The third row starts from the original. The swap is outside the first five
ranks, so even checking those five against the reference misses it. Checking
all names against the fixed sequence detects both changes. The [one-sided
swap](../../tests/test_aist_score_order.py#L95-L102) above changes only one
list and therefore produces a different result. These fixtures illustrate
coverage of the comparison logic. The Android observations used a vocabulary
with duplicates and no below-cutoff swap.
