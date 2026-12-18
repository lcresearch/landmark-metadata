# T15–T16 · Table I evidence review

18 December 2026 UTC · [Original selection](README.md) · [Frozen checksum](CANDIDATE.sha256) · [Author handoff](../rebuild-20261215/ARTIFACT_HANDOFF.md)

**T15 awaits additional permission materials. T16 is decided for this candidate.**
Keep the original ZIP local only, without reviewer access or a new R2 backup. The stored T12 candidate lacks the
license texts and contains machine metadata, historical paths and complete
lists of display names. This review concerns this particular selection.
The [larger December backup](../rebuild-20261215/BACKUP.md) includes
additional material and has no reviewer clearance.

## T15 · Inspection of the original

The 547,892-byte file matched the [T14 receipt](VALIDATION.json).
The file mode was 0600 inside private directories (0700). Rechecking its
bytes also reproduced the complete and rank-only T14 report digests.
The local user and others with equivalent host access can still read it.

| Surface | Finding | Handling |
|---|---|---|
| ZIP and ten nested tar files | 23 ZIP members. The 64 tar headers include ten roots and 54 files. They retain two app owner identities and 38 distinct modification times. | Keep these streams intact for author verification. Repacking their outer ZIP leaves the inner metadata in place. |
| Device JSON | Ten records share one AVD build fingerprint. Three exceptions contain stack traces. | Omit platform, ownership, times and stacks from a minimized copy. A summary cannot verify the full call chain. |
| Historical inventory | 76 workspace path occurrences, old presence statements and one URL query selecting a model format. | Omit the inventory. Original path counts include repeated paths. |
| Inputs and tensors | Two synthetic RGB arrays with 18 collected copies and ten wrapper float32 arrays. No camera photographs, models or APKs in this selection. | Retain only values needed for the comparison. The [verifier](verify_bundle.py) checks both input formulas. |
| Display strings | All 16 lists contain the entire foreground multiset, including duplicates. There are 16,000 label fields and 998 distinct foreground strings. | Removing the three reference files alone would still expose the full vocabulary. |
| Project materials | Four Python sources, instructions, identity inventory and manifests. The project checkout at `71ece3a` has no top-level distribution license. | Confirm the authors' authority and intended use before distributing project code or recorded results. Public repository visibility alone does not license reuse. |

From a trusted checkout, set `candidate` to the private ZIP and run

```sh
python3 -B work/reviewer-package-20261218/inspect_candidate.py "$candidate"
```

The offline inspector checks the committed SHA-256 before parsing and calls
the T13 payload validator. Its patterns found zero email-like strings or
listed credential markers in eleven outer text files and 26 nested JSON
files. The single URL query was inspected separately. Pattern matching
does not establish anonymity or exclude all credentials. Binary arrays
were checked by the original reader, outside the text scan.

### Upstream terms and identities

Both cards and the label list were fetched again and matched the candidate
byte for byte. License and BUILD files were checked separately. The
[identity inventory](../../docs/reproduction/inputs.json) records F07, F10
and F11. The external order used in the study remains F11.

| Material | Source and scope | SHA-256 |
|---|---|---|
| F07 | [TF Hub Lite card](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/assets/docs/tensorflow/models/efficientnet/lite0/fp32/lite/2.md) | `77300c8c37140316900b5712ad4c73f9dd2e87d0701c5804cdccf185b2b8bfae` |
| F10 | [Parent card](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/assets/docs/tensorflow/models/efficientnet/lite0/classification/1.md) | `2b94894d016a0b9a6edcb09d19d3e4b9a3d22ab5393c1af85c70d34a75511f58` |
| Card repository | [Apache 2.0](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/LICENSE) at the same revision | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| F11 | [TensorFlow list](https://storage.googleapis.com/download.tensorflow.org/data/ImageNetLabels.txt), [MediaPipe copy](https://storage.googleapis.com/mediapipe-tasks/image_classifier/labels.txt) and [Support v0.4.4 fixture](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/metadata/python/tests/testdata/labels.txt) all match | `536feacc519de3d418de26b2effb4d75694a8c4c0063e36499a46fa8061e2da9` |
| Support fixture directory | [BUILD](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/metadata/python/tests/testdata/BUILD) places `*.txt` in the test file group and marks the package `notice` with an Apache 2.0 comment | `15037691d023a58b45ad09d1d203c624248166abc4c9462837f4ceb58bc5c5b3` |
| Support repository | [Apache 2.0 with TensorFlow copyright](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/LICENSE) | `6c3f6ee3067cb3d74ad4e8f2e39da8ffcd4560391a4a228a9a8c3bf872e89a32` |

The [F11 storage metadata](https://storage.googleapis.com/storage/v1/b/download.tensorflow.org/o/data%2FImageNetLabels.txt)
for generation `1542242075395516` showed no explicit license. The pinned
Support fixture and package declaration provide a concrete licensing lead
for the identical text. They do not settle upstream rights over every
derived return or extend to model weights, ImageNet images or the whole ZIP.
The text match adds no independent training-order evidence.

For any future edition that carries upstream text, confirm applicability
with the authors, include the applicable full license copies, preserve
attribution and relevant notices, and prominently mark modified files
(including reordered or shortened text where applicable). See Apache 2.0
section 4. Neither upstream tree had an applicable separate NOTICE file
at the inspected revisions. Record the sources and changes alongside a
new digest. Do not modify the sealed original.

### T15 follow-up for the authors

The project owner reports additional permission materials for later
inspection. They have not been examined. Check them against the original
ZIP identified by [CANDIDATE.sha256](CANDIDATE.sha256), before deciding
whether a future distribution is permissible.

- Record the issuer, dated terms, material and version covered, and the
  private location or digest of the supporting document. Keep correspondence
  and identifying details outside this public repository.
- Check the two cards, F11 list, display strings reproduced in all 16
  returns, project code and recorded observations separately. Distinguish
  internal retention, restricted peer review and public dissemination.
- Resolve permission to reproduce, reorder and redistribute, any required
  notices and the treatment of paths, device identifiers and stack traces.
  Record unresolved items explicitly. A grant to use text does not by
  itself resolve those privacy choices.

No distribution clearance or author verification has been recorded.
A later rights determination alone would leave the T16 decision in force.

## T16 · Access and backup

The [AIST 2027 call](https://conf.researchr.org/home/icst-2027/aist-2027)
states single-blind review. On 18 December its visible workshop text did
not confirm a supplementary file channel, recipient restrictions or
retention. A commented submission link and the main conference's artifact
track do not establish a workshop upload route. Recheck at T19.

The public [evidence guide](../aist-review-20261215/EVIDENCE.md) and
[package comparison](../aist-review-20261215/PACKAGE_CHECKS.md) remain
available for reference arithmetic and static package checks. These
alone cannot authenticate the Android observations. The manuscript's
pending-access statement still applies.

### Local retention decision

On 18 December 2026 the project owner chose local retention only for this
exact candidate. No reviewer access is planned and no R2 update is requested.
No derivative, upload, signed URL, submission or access change was made.
The existing December backup and review addendum are unaffected. The
[storage decision](../../docs/DECISIONS.md#private-evidence-storage)
continues to apply to separately authorized backups.

The local work area can be lost. The [frozen exporter](README.md#build-from-the-sealed-source)
and the older private backup provide a reconstruction route. A future
rebuild must match the committed candidate digest. No separate remote copy
of this ZIP has been verified. Record a new access decision if sharing is
reconsidered. H1–H7 and submission approval remain separate.
