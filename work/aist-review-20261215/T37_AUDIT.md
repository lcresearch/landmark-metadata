# T37 · Independent agent checks of the four-page candidate

25 December 2026 UTC · [Reviewed T27 source](https://github.com/lcresearch/landmark-metadata/blob/dba835c692c6381e2da7befaa9f6088154f5e89f/work/aist-review-20261215/manuscript/paper.tex)

Two fresh simulated reviewers leaned toward weak reject. One saw only the
PDF. The other also checked the closest official examples. Both identified
incremental novelty and the lack of reviewer access to the Android records.
The separate evidence audit reproduced both tables. These are automated
assessments with no human sign-off or estimate of acceptance probability.

| T27 review target | SHA-256 |
|---|---|
| TeX | `b3b794ac3909d172eb7ec71676e14a6e30ae03e95895b2411e017d9361731c59` |
| Local PDF `aist-short-candidate-20261225-t27.pdf` | `df5148a9d06732fd2fd2f54afd663b865d18db5618b8835ee2ac39aeca6ae358` |

## What the evidence supports

An agent used a separate local Python calculation, independent of the
repository's table readers. It checked the [two execution ZIPs](../rebuild-20261215/DELIVERY.sha256)
and [local candidate](../reviewer-package-20261218/CANDIDATE.sha256) against their
receipts, then checked the ZIP indexes and their 642 focal and 160 segmentation
objects. It matched 363 selected restored paths to those indexes. We repeated
the calculation locally and separately ran the maintained readers.

| Check | Result on preserved records |
|---|---|
| Graph, code and packaging | Comparing the parsed graph after removing metadata and its buffer preserved all 165 other buffers. The 13 Java files matched. All 18 APK model assets matched the intended variants. Compare compiled payloads within each experiment and consumer. The paired wrapper harness differs from the E1/E2 harness. |
| E1/E2 | The 16 collection streams contained 32 observations, 28 lists and four caught deletion failures after successful processing. |
| Same-device P2 | All ten streams matched the local candidate. The 18 observations yielded ten wrapper tensors and 16 lists. Two deletion calls failed at the getter. Task rejected deletion once during construction. Its nested cause identified the count mismatch. |
| [Table I](SCORE_ORDER.md) | The eight successful pairs agreed by class index on every name and score word. On gray only list position 879 matched before sorting. Two reversed ties accounted for four unequal ranked names. On the pattern every list position differed and all ranked names matched. |
| External reference | The same top five indices and names agreed across APIs in each pair. Rotation changed the names at the observed winning indices 649 and 904 relative to the reference. The sole unchanged string was at index 638, adjacent to the second occurrence of the same name. |
| [Table II](PACKAGE_CHECKS.md) | Fresh public downloads reproduced both static rows and the saved-input report byte for byte. The three paired-list report digests also matched. |
| [Support #770](GENERATION_AND_DECODING.md) | The log retrieval timeout and failed strict collection remain. The fallback stream supports the constructor stack and raw buffer. This separate example cannot establish the reporter's exact configuration. |

No APKs were rebuilt and no new inference took place. The independent
calculation was a local cross-check. The [maintained replay instructions](SCORE_ORDER.md#recompute-from-the-private-backup)
and [readback](../rebuild-20261215/README.md#inspect-the-portable-copies)
remain the supported routes for holders of the evidence. Automated checks
leave the [H1–H7 decisions](../rebuild-20261215/ARTIFACT_HANDOFF.md) open.

## Reviewer concerns and response for T38

1. **Choice of test.** The Android example checks expected names. Two APIs
   can instead agree on the same shared edit. State that a single lookup
   using the observed winning index caught this rotation. Its expected
   string says nothing about which class the image should depict.
2. **Novelty.** Support already checks indices, scores and names. Its
   [flower tests](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/cc/test/task/vision/image_classifier_test.cc#L601-L725)
   inject five scores and cover all five classes across filtered tests.
   The contribution lies in comparing the public calls and the competing
   ways of matching entries on the same controlled packages. The inspected
   test file has SHA-256 `f814d90e5edc16bc2f331ab63783856ff434e73b016e52dd761d3abb5f0fd064`.
3. **Precision.** Distinguish original list position, rank and class index.
   Explain why the wrapper's original tensor order matters when its index
   field is −1. The comparator has no index tie-break. Only one build was
   observed. Keep the spatial-axis example secondary.
4. **Reproducibility.** A [public synthetic example](SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
   lets readers change both lists while independently controlling the expected
   names. A fresh offline checkout can run these tests. Table I and the
   actual exceptions still need the private records. T16 keeps the existing
   archive local and T15 remains open.

The [AIST call recheck](T19_VENUE.md) found no change to the submission date
or published portal information. No inquiry was sent.
