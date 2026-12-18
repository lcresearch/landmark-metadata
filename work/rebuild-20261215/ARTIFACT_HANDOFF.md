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
| H4 | Independently trace the catalog parent, publisher artifact, TFHub graph, label file and background instruction. Compare the full external list with the returned positions. Inspect the limits of later documentation, an unversioned URL and repeated strings. | Is the reference adequate for display order? If uncertain, restrict the claim to baseline-relative change. | PENDING |
| H5 | Inspect the ten P2 APKs, freeze, device identity and supported calls. Trace the nested Task cause and both wrapper getter stacks. Distinguish the recorded count of 999 before processing from automatic rejection at category access. Check that both P2 APKs use the same bytes as the generator input. Verify wrapper tie order against raw positions and Task order as returned. Check gray ranks 551–552 and 705–706, the untied pattern and all eight joins by index. Check the scope of observations inside classify. | Does the evidence isolate the public stage in each configuration without claiming a runtime effect? | PENDING |
| H6 | Compare the March 2022 issue and reply with the example URL, later Last-Modified header and acquired digest. Follow the AGP getter through the `List` and `Map` constructor frames at lines 104 and 86. Distinguish the observed spatial-axis constructor rejection from the unreached conversion check. Compare device inputs, wrapper and Task endpoints, and preserved failures against the fixed protocol. | Is the separate segmentation case described as an unsupported pairing with unknown historical identities? | PENDING |
| H7 | Check citations, historical E5 scope, contribution boundaries, current venue, author identity, originality, AI disclosure, access rights, backup, review delivery and final rendered pages. | Which claims or artifacts can be shared, and which require correction or removal? | PENDING |

## Unsigned review entry

Copy per item into a separate author-controlled record. Do not edit old audit forms.

- Reviewer and role, including relationship to the research team
- UTC date and scope, claim IDs, checkout commit, source path and SHA-256
- Reviewed PDF filename and SHA-256, supplied or locally built
- Archive digests, extracted records, commands and observations
- Decision per claim, with discrepancies and corrections
- Remaining uncertainty, reviewer signature and date

Author inspection, independent human verification, readback on the same machine and a separate build reproduction are different activities. Automated tests confer no human signature. A reviewer can leave any item unresolved.
