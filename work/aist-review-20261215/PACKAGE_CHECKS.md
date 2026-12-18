# Which classifier changes does a release check detect?

18 December 2026 · T08 · [Reader](package_checks.py) · [Synthetic tests](../../tests/test_aist_package_checks.py)

Use this comparison to separate the identity of a shipped file from the
display order packaged inside it. The two checks have different targets.
We use a single classifier with five byte conditions. We ran the checks
after the Android experiment. They require no inference or private device data.

## What the checks compare

- **File identity.** Compare SHA-256 of every byte of the candidate
  `.tflite`, including the appended ZIP, with the digest of the original
  version-1 file. This simulates an exact-file requirement. No APK is hashed
  for this decision.
- **Display order.** Read the sole associated file
  `labels_without_background.txt` from each package. Compare its length and
  every string in order with the publisher-linked [external list](EVIDENCE.md#public-check-of-the-reference-arithmetic),
  dropping only its initial `background` record. Index zero uses line two.
  These pinned UTF-8 files contain nonempty, LF-terminated lines with no
  surrounding whitespace. Keep repeated names. Count unequal strings at
  shared positions and absent or extra positions separately.

The [input inventory](../../docs/reproduction/inputs.json) pins the five
study files and their label payloads. Checking these pins first identifies
the fixtures. The identity comparison then uses **one** original digest
for every row. The order comparison uses **one** external sequence. The
[P3 bridge and its limitations](REVIEW_20261216.md#h4--where-the-label-order-comes-from)
concern display strings. The two consumers share a resource, so their
agreement alone cannot establish the intended vocabulary.

## Results

| Package | SHA-256 equals original | Labels | Missing / extra | Unequal at shared positions | Full sequence matches |
|---|---|---:|---:|---:|---|
| Original | Yes | 1,000 | 0 / 0 | 0 | Yes |
| Description control | No | 1,000 | 0 / 0 | 0 | Yes |
| Final label deleted | No | 999 | 1 / 0 | 0 | No |
| Left rotation | No | 1,000 | 0 / 0 | 999 | No |
| Restored and repacked | No | 1,000 | 0 / 0 | 0 | Yes |

Both checks distinguish deletion and rotation from the original. A check of only
the common prefix would overlook the deletion. Rotation preserves
the multiset. Two adjacent occurrences of `maillot` leave index 638 unchanged.
On these files the original label payload equals the external list after
background removal. A baseline comparison with the original labels therefore
makes the same decisions. Its authority would be the previous release.

The description edit changes one letter outside the label payload. The
restored file and original have equal length, identical pre-ZIP bytes and
identical label payloads. Comparing every byte locates **eight** differences
at zero-based offsets 18,571,570–18,571,573 and 18,582,104–18,582,107.
These are the four-byte modification time/date fields in the ZIP local
header and central directory, respectively. The [repacker](../../experiment/inputs/recover_inputs.py#L41-L51)
uses a fixed 1980 timestamp. We include these bytes in the digest. A digest
difference is the correct result for a policy that requires the original file.

## Reproduce with public inputs

From a checkout with Python 3.11 or newer and curl, use a fresh directory
outside the repository. Stop if either URL returns different bytes. The
reference URL is unversioned. The [reconstruction script](../../experiment/inputs/recover_inputs.py)
uses the original model and checks every reconstructed package against the
historical inventory. It recreates the shared restoration from the deletion.

```sh
set -eu
out="$(mktemp -d)"
src=work/aist-review-20261215
curl --fail --location --silent --show-error --output "$out/model.tflite" \
  https://storage.googleapis.com/mediapipe-models/image_classifier/efficientnet_lite0/float32/1/efficientnet_lite0.tflite
curl --fail --location --silent --show-error --output "$out/ImageNetLabels.txt" \
  https://storage.googleapis.com/download.tensorflow.org/data/ImageNetLabels.txt
python3 -B experiment/inputs/recover_inputs.py --original-file "$out/model.tflite" \
  --output-dir "$out/inputs" > "$out/recovery.json"
python3 -B "$src/package_checks.py" "$out/inputs/models" "$out/ImageNetLabels.txt" > "$out/packages.json"
printf '%s  %s\n' 40f46e5c565a393e0e348b22ecb0d6a3295c022c49f2a99f24cee858bd32e8a2 "$out/packages.json" | sha256sum -c -
python3 -B -m unittest discover -s tests -p test_aist_package_checks.py -v
```

The two downloads on 18 December 2026 matched the pins. The report contains
full model, resource and external SHA-256 values and the differing offsets.
CPython 3.12.14 and 3.13.5 on Linux produced the same JSON including its
trailing newline. The tests use synthetic data and can run offline.

## Cross-check with the preserved inputs

After the [focal restore](../rebuild-20261215/README.md#inspect-the-portable-copies),
keep the public output directory in `out` and the private restore root in
`review`. For an offline check, omit the final `cmp` and verify the report against
the SHA-256 above.

```sh
set -eu
src=work/aist-review-20261215
copy="$review/focal-copy"
checkdir="$(mktemp -d)"
python3 -B "$src/package_checks.py" "$copy/inputs/models" \
  "$copy/refs2/F11-explicit-class-order/body" > "$checkdir/packages.json"
cmp "$out/packages.json" "$checkdir/packages.json"
```

The reconstructed and saved files matched byte for byte. The
[command and asset audit](GENERATION_AND_DECODING.md) ties the packages
to both reversals and 18 APK assets. The [collection check](crosscheck_streams.py)
ties the ten same-device APKs to the loaded model digests. The public steps
alone establish the static comparison. Locating rejection and verifying
which labels an API exposed require separate execution evidence.
