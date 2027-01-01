# Author review of the AIST short paper

All seven items are **PENDING**. Start with the [Current manuscript source](../aist-review-20261215/manuscript/paper.tex).
Use the [claim map](CLAIM_EVIDENCE.md), [Table I evidence](../aist-review-20261215/EVIDENCE.md),
[rank supplement](../aist-review-20261215/SCORE_ORDER.md), [generation and decoder audit](../aist-review-20261215/GENERATION_AND_DECODING.md),
[identities](evidence-index.json) and [restore procedure](README.md).
The 15 December PDF and checklist in the private archive cover the baseline.

From the repository root, run the following before signing.

```sh
python3 -B scripts/check_source_tree.py
git rev-parse HEAD
sha256sum work/aist-review-20261215/manuscript/paper.tex
```

Stop on a failed check or a source digest that differs from the
[current index](../../docs/CURRENT_MANUSCRIPT.json). Its top-level SHA-256 and
`aist_short_candidate.manuscript.sha256` must agree. For the supplied PDF check
`aist_short_candidate.pdf_name` and `pdf_sha256`. For a [local rebuild](../aist-review-20261215/README.md#rebuild-the-candidate),
record the actual PDF hash separately. Use fresh extraction directories, verify
the external digests and identify the copies reviewed.

| ID | What a human should inspect | Decision to record | Status |
|---|---|---|---|
| H1 | Compare the execution commit, pre-execution source freeze, conditions, actual Android tool versions, failed requests and readiness attempts with the methods. Distinguish the two unavailable legacy runs from these new observations. | Can the sampling, input, interruption and known-outcome statements be verified? | PENDING |
| H2 | Trace the temporary population copy separately from the saved model argument in each generator command. Check the wrapper classpaths against the platform path, P2 lock and E1/E2 dependency records. For every E1/E2 condition extract the APK asset and compare its digest to the working model and device observation. Follow the generated Java and instrumentation from asset load through the pre-inference label count, process, duplicate buffer read and the real getter. Check unmodified source, classes, packaged DEX/native contents and recorded install path. | Does this identify the precise public path, without substituting an isolated decoder? | PENDING |
| H3 | Recompute the [Table II file checks](../aist-review-20261215/PACKAGE_CHECKS.md) using both public and preserved inputs. Check the two ZIP timestamp fields, canonicalization, buffer exclusions, the single description edit and ZIP label payloads. Compare all raw bytes by input. Read the four E1 traces, the two successful controls and each reversal. Check the E2 ordered map, all score words and the repeated display name. | Are the interventions and attribution defensible? Is a caught exception reported as a failed call? | PENDING |
| H4 | Independently trace the catalog parent, publisher artifact, TFHub graph, label file and background instruction. Repeat the [reference arithmetic](../aist-review-20261215/EVIDENCE.md#public-check-of-the-reference-arithmetic) and compare the full external list with the returned positions. Inspect the limits of later documentation, an unversioned URL and repeated strings. | Is the reference adequate for display order? If uncertain, restrict the claim to baseline-relative change. | PENDING |
| H5 | Inspect the ten P2 APKs, freeze, device identity and supported calls. Trace the nested Task cause and both wrapper getter stacks. Distinguish the recorded count of 999 before processing from automatic rejection at category access. Check that both P2 APKs use the same bytes as the generator input. Verify wrapper tie order against raw positions and Task order as returned. Check gray ranks 551–552 and 705–706, the untied pattern and all eight joins by index. Check the scope of observations inside `classify`. Complete the [Table I and offline checks](#h5-comparisons). | Which public call rejected deletion in each configuration? Do the saved comparisons and the offline example support their separate claims? Which differences between integrations limit attribution? | PENDING |
| H6 | Compare the March 2022 issue and reply with the example URL, later Last-Modified header and acquired digest. Follow the AGP getter through the `List` and `Map` constructor frames at lines 104 and 86. Distinguish the observed spatial-axis constructor rejection from the unreached conversion check. Compare device inputs, wrapper and Task endpoints, and preserved failures against the fixed protocol. | Is the separate segmentation case described as an unsupported pairing with unknown historical identities? | PENDING |
| H7 | Check citations, historical E5 scope, contribution boundaries, current venue, author identity, originality, [posted versions and notices](../aist-review-20261215/T45_POSTING.md), [AI disclosure and test data](#h7-test-data), access rights, backup, review delivery and final rendered pages. | Which claims or artifacts can be shared, and which require correction or removal? | PENDING |

## H5 comparisons

Use Python 3.11 or later from the repository root. Set `pack` to the folder
containing the [verified private backup](README.md#verify-the-private-backup).

```sh
python3 -B work/aist-review-20261215/check_h5.py "$pack/focal-20261215.zip"
```

The [reader](../aist-review-20261215/check_h5.py) checks the sealed archive,
collection streams and Table I source. Compare the printed rows and tie positions with the
reviewed PDF. Record separate decisions for [C9 and C10](CLAIM_EVIDENCE.md#c10-comparisons).

1. **Deletion.** Trace the two wrapper getter exceptions after `process`
   and the Task initialization failure before either image. Verify that no
   deletion list enters the table. Task exposes inference and decoding
   together in `classify`. Only the wrapper has a saved raw output tensor.
2. **Table I.** Use the wrapper position before sorting and the head-zero
   Task index. Check list order, rank and index for each of the eight pairs.
   Then keep each API on the original in turn. Check both images and both
   directions separately, including all score words. Explain why comparing
   with a prior release and comparing with the H4 list answer different questions.
3. **Offline example.** Inspect the two reversed ties on the original gray
   input. Exchange only the names at indices 133 and 788, and 828 and 925,
   in a copy of the wrapper list. Keep Task fixed. Verify the name counts
   by rank and index and the multiset of score words paired with names.
   Exclude the edited copy from Table I and the count of device observations.
4. **Java equality.** Run the [separate host comparison](../aist-review-20261215/README.md#t48--current-author-review-copy).
   Check the stored indices and display names, including the wrapper
   constructor default. Verify both directions of equality before and after
   copying with the position as index. Check the exact score bits separately.

Check the [generator command and APK assets](../aist-review-20261215/GENERATION_AND_DECODING.md)
separately. The H5 command cannot establish the provenance of the H4
reference or replace trace inspection. Identify missing records and leave
affected decisions open.

## H7 test data

The [IEEE PSPB Operations Manual](https://pspb.ieee.org/images/files/PSPB/opsmanual.pdf)
(25 June 2026, printed p. 6) requires clear labeling when an AI tool generates
data to simulate or emulate a process. The [draft acknowledgment](../aist-review-20261215/manuscript/paper.tex#L155-L156)
describes Codex's help with code. It leaves open who supplied the test values.

| Where to check | How the program constructs the data |
|---|---|
| §II classifier inputs | The [wrapper](../../experiment/p2/ContractInstrumentation.java#L70-L79) and [Task](../../experiment/p2/TaskInstrumentation.java#L30-L32) harnesses fill RGB bytes with 127 or apply the same formula to each byte offset. |
| §V public tests | The [top-five test](../../tests/test_aist_score_order.py#L164-L205) and [reversed ties test](../../tests/test_aist_score_order.py#L208-L226) supply invented scores and orders. A [helper](../../tests/test_aist_score_order.py#L18-L34) builds two lists with synthetic names. |
| §VII JVM probe | [PublicDecoder](../aist-review-20261215/PublicDecoder.java#L37-L50) reads the packaged labels and sets each score to its index divided by 1,024, then sets `scores[6] = scores[5]`. |

For each example, record who supplied the values or rule, the supporting
record and what process, if any, the data emulate. If the IEEE condition
applies, identify the affected data explicitly as AI-generated. Leave any
unresolved origin open for author review. Keep these inputs separate from
the eight recorded Android pairs in Table I and the [offline edit](#h5-comparisons)
of one saved list.

## Unsigned review entry

Copy per item into a separate author-controlled record. Do not edit old audit forms.

- Reviewer and role, including relationship to the research team
- UTC date and scope, claim IDs, checkout commit, source path and SHA-256
- Reviewed PDF filename and SHA-256, supplied or locally built
- Archive digests, extracted records, commands and observations
- Decision per claim, with discrepancies and corrections
- Remaining uncertainty, reviewer signature and date

Author inspection, independent human verification, readback on the same machine and a separate build reproduction are different activities. Automated tests confer no human signature. A reviewer can leave any item unresolved.
