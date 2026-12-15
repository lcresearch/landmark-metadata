# Validation on 15 December 2026 UTC

This is a known-outcome, automated rebuild from commit
`88aed79cccfde6aa9e08ac695384ceca940b05b4` and a review of copies created on
the same host. See the [observations](CLAIM_EVIDENCE.md), [file identities](evidence-index.json)
and [restore commands](README.md). Historical raw packages were unavailable.
Human inspection remains pending. The [later R2 receipt](BACKUP.md) documents
a separate full download and restore of the portable selection.

The subsequent [five-finding review and repairs](REVIEW_FIXES.md) supersede the
reader coverage counts below for the maintained code: 265 tests, 396 P2 checks
and 135 supplementary segmentation checks passed on unchanged saved bytes.
The original reports and incomplete #770 collection remain preserved. This later
audit did not run Android or model inference.

## Device work

The following is the command pattern for fresh acquisition. Use a new external
directory for `w`. The successful reference directory was `refs2` after a
503 on I06 in `refs`. Both receipts are retained. Five classifier byte conditions,
two RGB inputs and all six reference bodies matched their pins.

```sh
curl --fail --location --output "$w/original.tflite" \
  https://storage.googleapis.com/mediapipe-models/image_classifier/efficientnet_lite0/float32/1/efficientnet_lite0.tflite
python3 -B experiment/inputs/recover_inputs.py \
  --original-file "$w/original.tflite" --output-dir "$w/inputs"
python3 -B experiment/inputs/retrieve_references.py \
  --original-file "$w/original.tflite" --output-dir "$w/refs2"
```

The [runbook](../../experiment/RUNBOOK.md) and the `command.json` files in
`focal/stages` and `deep/stages` identify the commands and their actual timing.
Python 3.11.16 used Support 0.4.4, NumPy 1.26.4 and FlatBuffers 25.12.19.
All 17 Android prerequisite checks passed. The classifier wrapper used
Temurin 17.0.12+7 targeting Java 8, TFLite 2.13.0 and Support 0.4.4.
The P2 comparison used separate APKs with Task Vision/Base 0.4.4.
The embedded Task interpreter version remains unknown. Inspect
`focal/round/P2/versions/versions.json` and `dependencies/resolved-lock.json`
under that P2 directory for provenance. The API-30 x86_64 software AVD
used emulator 37.2.12.0 and adb 37.0.1.

| Step | Outcome and deviation |
|---|---|
| Classifier startup | Functional probes 107–109 failed. Probe 110 passed on the same boot. The final probe began inside the launcher's 900-second window. The outer stage lasted 927.35 seconds. |
| E1 and E2 | Eight builds. Two phase runs per experiment, with one attempt per condition and two inputs. All 32 calls completed process. The four deletion observations reached the expected caught getter exception. All 28 other lists matched the selected resources and raw score words. |
| P2 | Ten builds and one run per configuration. Task deletion rejected at construction. The wrapper reached both inputs before getter failures. Across the eight paired successes, all score words and labels agreed after alignment. |
| P3 core | Recomputed from the six pinned bodies. Original, rotation and restoration match the publisher display order at 1,000, one and 1,000 positions respectively. No stable class-ID determination. |
| DeepLab preparation | Gradle 7.5.1 and AGP 7.4.2 generated the wrapper once. Both APKs built. The controller initially stopped at a pre-existing execution-source directory before installation. The staging record remains at `deep/stages/run-consumers/pre-controller`. The same controller then started with an unused destination. |
| DeepLab execution | One call per arm on a fresh AVD. Wrapper process completed and its getter threw. Task returned a mask. Wrapper logcat retrieval timed out at 90 seconds. The controller retained collection FAIL and scientific NOT_REACHED. No further inference was attempted. Both owned AVDs were stopped. |

## Saved-byte review

- The original P2 report failed one of 345 checks because it expected the
  standalone launcher under P2. [C9–C10 and the exception record](CLAIM_EVIDENCE.md)
  explain the additional provenance checks for the shared launcher. All 27
  execution-freeze files matched. All 356 checks passed on the relocated
  selection. A second run against that copy produced byte-identical
  `p2.json` and `associations.json`. These reviews reuse the same observations.
- Restored the E1 checkpoint (629 files), complete focal selection (1,820)
  and separate segmentation selection (299) into fresh directories using
  their archive digests and member hashes. Rechecked the APKs, tensors,
  generated interface records, publisher chain and list comparisons.
- The strict segmentation check failed with a missing normal collection
  file. The supplemental reader verified the completed device records
  using the fallback stream and extracted bytes. All 132 checks passed
  with status `VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`. The missing
  logcat and the original failed report remain part of the result.
- The [receipt](evidence-index.json) pins the selected inputs, observations,
  reports and local seals. The external review ZIP contains the pinned
  reports. The source repository omits device artifacts, private local
  archives, dependencies and rendered output.

## Code and paper

The reviewed execution tree passed 236 tests. The updated tree passed 250
tests with `python3 -B -m unittest discover -s tests`. Additional tests cover
relocation, archive integrity, shared-launcher provenance and the limited
timeout recovery. Run `python3 -B scripts/check_source_tree.py` and
`git diff --cached --check` when validating a staged revision.

The [paper](manuscript/paper.tex) rendered to four pages including references
using pdfTeX 1.40.26 (TeX Live 2025/dev), IEEEtran 1.8b class SHA-256
`da751920a317ed318b7b5cd7fa585a6cc7d28502d457856382e9be24b10a3bd7`.
Use an existing external build directory for `out` and put the class on the
TeX search path.

```sh
for pass in 1 2
do
  pdflatex -interaction=nonstopmode -halt-on-error -file-line-error \
    -output-directory="$out" work/rebuild-20261215/manuscript/paper.tex
done
pdfinfo "$out/paper.pdf"
pdftotext -layout "$out/paper.pdf" "$out/paper.txt"
```

The second pass had no unresolved references or overfull boxes. Inspected
the four rendered pages. The supplied PDF has SHA-256
`38f603ece8e30ffbc480bcb8b0daf26f028786f97531fad2ff3529ebcfbd20c9`.
The author placeholder and final publication checks remain open.
