# T17 · Simulated AIST short-paper review

18 December 2026 UTC · [Reviewed source](https://github.com/lcresearch/landmark-metadata/blob/71ece3a10bf0e047ecb94858143faa039459f6e9/work/aist-review-20261215/manuscript/paper.tex) · [Current index](../../docs/CURRENT_MANUSCRIPT.json) · [Author checks](../rebuild-20261215/ARTIFACT_HANDOFF.md)

**All three simulated reviewers recommended weak acceptance.** Keep Table I central. The paper
shows how a test can report differences between two equivalent mappings
and then miss a change shared by both consumers. Its strongest practical
lesson is how to establish a comparison key and when to require a separate
reference. The main remaining evidence gap is that reviewers cannot inspect
the Android returns. These judgments give no acceptance probability.

## Review conditions

Three fresh sessions of the same AI model received the same four-page PDF,
its rendered pages and extracted text, with different emphases. They worked
separately without inherited conversation history. Instructions limited each
review to those materials and excluded earlier reviews, the repository,
external links and private records. The sessions shared a host. This was a
paper-only simulation with separate prompts, without human verification or
a claim of forensic isolation.

The [AIST call](https://conf.researchr.org/home/icst-2027/aist-2027) invites
new ideas or preliminary results in up to four pages. Each session assessed
relevance, originality and potential for discussion. The informal scale ran
from reject through weak reject, borderline and weak accept to accept.
Confidence was self-reported. The following table summarizes their reports
before the coordinator's follow-up checks.

| Emphasis and judgment | Strongest evidence | Main concern and requested change |
|---|---|---|
| Originality · weak accept · moderate confidence | Page 2, Table I and §IV. The same calls show both misleading disagreement and misleading agreement. The two rejection points give a practical reason to call the getter. | Page 3, §§VI–VII. Both file checks detect the edits. Top one catches this rotation. Explain what a generated guard can check given a specification, what requires a separate source of expected names, and what index alignment buys even with ties. |
| Validity · weak accept · confidence 4/5 | Pages 1–2, §§II–IV. Controls, reversal, key recovery and separation of wrapper tensors from Task scores make the bounded comparison credible. The counts reconcile. | Pages 3–4, §VII. The public checks cannot reproduce the post hoc rank comparison or locate the failures. The reviewer would want author verification, paired returns with score words, keys and identities, and deletion traces. |
| Practical use and discussion · weak accept · high confidence | Page 2. On the original gray input the list, rank and keyed comparisons give 999, four and zero differences. Index 904 illustrates a shared change. Retaining Task's nested cause is actionable. | Page 3, §VI. The checklist needs the order guarantee from §IV-B. Ties make scores ambiguous as keys. Explain the model-specific reference offset and when to leave a mapping unresolved. In §V identify which two getters failed. |

All three suggested shortening the segmentation reconstruction. Each mentioned
access to device records. Their discussion questions concern who approves a
new order, how to bind class identities when names repeat, and which changes
justify exercising the full application path after a file check.

## Recommended edits for the next author revision

1. **Explain the join beside Table II.** The wrapper reports index −1.
   Preserve its original list positions before sorting because this decoder
   emits scores in tensor order. Join to Task by head-zero class index.
   Require each key exactly once for full coverage. Without explicit keys
   or verified ordering, leave the association unresolved. For this model,
   background occupies line one, so zero-based key *i* maps to one-based
   line *i* + 2. Keep the existing rule for filtered returns.
2. **Make the novelty claim concrete.** MLGuard proposes generating
   guards from developer-specified contracts. This study tests existing
   consumers. A count condition admits every permutation. Execution reveals
   the public rejection point and returned association. An approved order
   supplies the expected names. Table II already credits both offline checks.
3. **Use a two-position thought experiment if space permits.** Suppose only
   one consumer swaps the distinct names at indices 133 and 788, which tie
   on gray. At that score, the multiset of (score word, label) pairs would
   stay equal while two keyed names would differ. This illustrates the
   information discarded by ignoring indices. No such Android intervention
   was run. The observed rotation already changes the top label.
4. **Compress §V while retaining the negative result.** “Both getters fail”
   refers to the classifier wrapper with deletion and the segmentation
   wrapper. Task ImageSegmenter succeeded. Retain the unsupported import
   path, uncertain historical identity, spatial axis, failed strict collection
   and separate fallback evidence. The later conversion check was unreached.
5. **State the access limit directly in §VII.** The public materials cover
   reference arithmetic and the first two rows of Table II. Recomputing
   Table I and inspecting the exception traces require private records.
   The [local selection](../reviewer-package-20261218/VALIDATION.md) has
   been tested by the project. T16 keeps it local with no reviewer access
   or R2 update. The request for a shareable export remains unfulfilled.
   Keep human verification pending.

For discussion, ask which test a team should repeat when the model bytes
stay fixed but a decoder changes. A trusted digest can confirm file identity.
Exercising the changed consumer reveals its actual return order and failure
stage in that configuration.

## Coordinator checks after the reviews

- The [Support 0.4.4 loop](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/TensorLabel.java#L189-L203)
  pairs successive labels with successive array entries.
  [Category](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/Category.java#L30-L61)
  sets the two-argument constructor's index to −1. Score equality alone
  cannot recover the order of tied items.
- Rechecked the [background instruction](https://github.com/tensorflow/tfhub.dev/blob/81fdea8ffa53b5acbd66a012d17fb8f9602c714b/assets/docs/tensorflow/models/efficientnet/lite0/classification/1.md#L77-L83).
  A fresh copy of the [pinned list](EVIDENCE.md#public-check-of-the-reference-arithmetic)
  matched SHA-256 `536feacc519de3d418de26b2effb4d75694a8c4c0063e36499a46fa8061e2da9`.
  Indices 133 and 788 have distinct names. Their tie comes from the
  [previous rank analysis](SCORE_ORDER.md), outside this paper-only review.
  All 14 [synthetic rank tests](../../tests/test_aist_score_order.py) passed,
  including a separate artificial tie where the multiset stays equal while
  two aligned names differ.
- Rechecked [MLGuard v1](https://arxiv.org/pdf/2309.01379v1), §§3.1 and 3.3.
  Its PDF matched the [recorded digest](../../research/20261004-contribution-review/method-sources.json).
  The guard uses information from the developer's specification. We make
  no claim that such a specification could never encode a reference order.

## Version and layout

| Reviewed object | SHA-256 |
|---|---|
| TeX at `71ece3a` | `afb5062f8492dd1f74172a0a7592048edd6b0b8c196aef278b8fddfbeb86ee26` |
| `aist-short-candidate-20261218-t10-t11.pdf` | `41f19f1ad8fa1b7d7e5864c02f77c85cc3dc51803ed4ecf38e67c432248da05f` |

A [two-pass rebuild](README.md#rebuild-the-candidate) of the unchanged TeX
produced a PDF with SHA-256
`7601285b3863ca44b989f613a9fac823c06477cc8cd355bcb666f0e5320bd957`.
The bytes differed. The layout text and all four pages rendered
at 100 dpi matched the reviewed PDF exactly. A separate temporary typeset
trial shortened §V and tested the proposed clarifications. It still fit
four pages including references with the placeholder author block and no
overfull boxes or unresolved references. The reviewers did not see that
trial. The indexed paper, evidence and H1–H7 remain unchanged. No Android
run, private evidence transfer or author sign-off took place.
