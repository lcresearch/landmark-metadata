# T26 · What would a release test learn from two APIs for one classifier?

25 December 2026 UTC · [T20 review target](https://github.com/lcresearch/landmark-metadata/blob/0d0bf8ffb13b261ef92b00994d0a842bf6e29cd6/work/aist-review-20261215/manuscript/paper.tex) · [Table I](SCORE_ORDER.md) · [Table II](PACKAGE_CHECKS.md)

## Recommendation

Keep the [AIST short-paper](https://conf.researchr.org/home/icst-2027/aist-2027) target and make one focused revision.
The call welcomes preliminary results and case studies and values discussion.
The strongest question for the workshop is **what would a team miss if it used
agreement between two Android classifier APIs to approve a label update?**

The technical novelty is modest. An existing test already checks expected
class indices, names and scores. The empirical contribution is seeing which
release decisions change when testers vary **how they match entries** and
**where they get expected names** on the same controlled Android returns.
T20 makes this distinction. The clearest evidence for it is easy to miss
when reading Table I one row at a time.

## Three edits worth the space

### 1. Lead with what stays the same across rows (abstract and Section IV)

For each input, the first three counts are identical across the original,
description control, rotation and restoration. Each cell below counts unequal
labels out of 1,000. Deletion produced no pair.

| Input | API vs. API by position, rank, index in every successful condition | Each API vs. external order by index, original / description / rotation / restoration |
|---|---|---|
| Gray | 999, 4, 0 | 0 / 0 / 999 / 0 |
| Pattern | 1,000, 0, 0 | 0 / 0 / 999 / 0 |

Suggested wording for the existing table, without adding a table to the paper.

> For each input, the three cross-API disagreement counts were identical across
> the four packages with paired returns. No threshold on these counts separated
> rotation from the controls. Comparing each API with the external order did.

Matching by index resolved spurious differences. Both consumers then agreed
on the shared edit. This result concerns these three counts on these records.
A comparison with the previous release also detected rotation. Duplicate
display strings rule out assuming every permutation preserves those counts.

### 2. Separate display regression from full coverage (Sections I, IV and VI)

[Google's Android codelab](https://codelabs.developers.google.com/codelabs/recognize-flowers-with-tensorflow-on-android#6)
sorts generated categories for display. A [TensorFlow Android test](https://github.com/tensorflow/examples/blob/2cd83cb865498a4d5edda2d2bdbd827d21c272fd/lite/examples/image_classification/android/app/src/androidTest/java/org/tensorflow/lite/examples/imageclassification/ImageClassificationTest.kt#L42-L80)
checks three expected labels by returned position in the results callback.
These are concrete examples of ranked usage. They supply no estimate of how
often developers compare two APIs.

After stable wrapper sorting, the top five labels agreed across APIs in all
eight full-list pairs, including rotation. Gray's only mismatches were at
zero-based ranks 551, 552, 705 and 706. The [Task comparator](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/cc/task/vision/image_classifier.cc#L456-L471)
orders by score alone. The study observed deep ties, with no calls capped at five.

A top-label check **against the reference** already detected rotation on both
inputs, as T20 says. Checking all indices measured the extent. Keep rank
assertions for display order. For a complete mapping, retain this wrapper's
tensor positions before sorting because its category index is −1. Verify the
ordering rule and complete, unique Task keys on head zero. Check both sets of
names against an approved source. The [publisher-linked comparison](../rebuild-20261215/CLAIM_EVIDENCE.md)
uses a later snapshot and reports agreement with display strings. Predictive
accuracy and historical class identity remain open.

### 3. Cite the closest precedents and show a diagnostic consequence (Sections III, V and VII)

| Prior evidence | Credit it and narrow the claim |
|---|---|
| [Support 0.4.4 test helper](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/cc/test/task/vision/image_classifier_test.cc#L78-L94) and [MobileNet test](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/cc/test/task/vision/image_classifier_test.cc#L268-L307) | The C++ test already checks three ranked indices, names and scores against expected values. Here the same packaged label edit reaches two public Android paths and we compare all 1,000 entries. |
| [TensorLabel mismatch tests](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/javatests/org/tensorflow/lite/support/label/TensorLabelTest.java#L75-L93) and [category test](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/javatests/org/tensorflow/lite/support/label/TensorLabelTest.java#L183-L195) | The checks and expected pairs are established. The paper shows where the public calls reject the file. The [generator tests inspected](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/codegen/code_generator_test.cc#L45-L120) concern naming. This inspection cannot establish first coverage. |
| [Li et al., DLLens](https://doi.org/10.1145/3735637), [preprint §2.2, Table 1](https://arxiv.org/pdf/2406.07944v2#page=5) | Counterparts can already agree on a wrong output. Here the two paths share a packaged label file. The outcome is a measured difference from a specified order. |
| [Issue #770](https://github.com/tensorflow/tflite-support/issues/770) and [project reply](https://github.com/tensorflow/tflite-support/issues/770#issuecomment-1108777779) | The reporter identified the spatial axis. Credit that diagnosis. Keep the unsupported import, uncertain artifact identity and [collection failure and recovery](GENERATION_AND_DECODING.md) explicit. The reconstruction illustrates a second route to the constructor exception. |

The [example initialization handler](https://github.com/tensorflow/examples/blob/2cd83cb865498a4d5edda2d2bdbd827d21c272fd/lite/examples/image_classification/android/app/src/main/java/org/tensorflow/lite/examples/imageclassification/ImageClassifierHelper.kt#L86-L94)
logs only the outer exception's message. The example uses [Task Vision 0.4.0](https://github.com/tensorflow/examples/blob/2cd83cb865498a4d5edda2d2bdbd827d21c272fd/lite/examples/image_classification/android/app/build.gradle#L109).
Applied to our 0.4.4 deletion trace, that line would mention a native address
and omit the cause identifying 1,000 classes and 999 labels. Keep the cause
chain. This is a source comparison with a saved trace. We did not run the older
example or assess other logging channels.

Trade the short survey of DocTer, ACETest, DARA and DeepMutation for these
closer comparisons. Retain the oracle, numerical testing and specification
baselines. Keep E5 as supporting work. The ordered file check caught both
edits offline. Execution located the two rejection points and established
which labels reached callers. No extra models or detection claims are needed.

## Review basis and remaining risk

One fresh PDF-only agent assessment leaned borderline to weak reject over
incremental novelty and private evidence. Two targeted checks examined the
literature and practical examples. These are simulated reviews. This bounded
source check updates the [contribution](../../research/20261004-contribution-review/CONTRIBUTION_COMPARISON.md)
and [significance](../../research/20261004-significance-review/SIGNIFICANCE_ASSESSMENT.md)
reviews for the later paired comparison. Priority remains unproven.

Recomputed the [three list reports](SCORE_ORDER.md#recompute-from-the-private-backup)
and [package report](PACKAGE_CHECKS.md#cross-check-with-the-preserved-inputs)
from preserved files. All four SHA-256 values matched the linked pins. A second
read of the eight pairs and deletion records confirmed the rank positions,
shared changes and exception chain. This was a post hoc read of one classifier
on two synthetic inputs, without new inference or human verification.

The largest remaining verification gap is reviewer access to Table I and
the traces. Keep the [local-only decision](../reviewer-package-20261218/RIGHTS_AND_ACCESS.md#local-retention-decision)
and precise disclosure. Prioritize [human H4 and H5](../rebuild-20261215/ARTIFACT_HANDOFF.md).
H1–H7 remain unsigned.

## Editorial feasibility

An optional local trial kept the two LaTeX tables and disclosure unchanged.
Both one-line and five-line placeholder builds fit four pages with 21 references
and embedded fonts. Recheck with real authors. The trial leaves the indexed
T20 candidate unchanged.

| Local file | SHA-256 |
|---|---|
| T20 review PDF, `aist-short-candidate-20261219-t20.pdf` | `ec9a195337e81234a321aab1a79cf703c05706e704399c252579ccdf9c73322b` |
| Trial, `aist-t26-editorial-trial-20261225.tex` | `ac3256b02eccf35bcbb9de250b3c1f4a96cd5a007f07ea34019ad13b1fb08b1d` |
| Trial, `aist-t26-editorial-trial-20261225.pdf` | `5398bee4b55001ee55760bcc1c30bbdc45b24faa5cd058e37c05c9469e3eefae` |
