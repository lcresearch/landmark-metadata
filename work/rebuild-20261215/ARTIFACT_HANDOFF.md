# Author review of the December reconstruction

All seven items are **PENDING**. Start with [the short paper](manuscript/paper.tex), [claim map](CLAIM_EVIDENCE.md), [identities](evidence-index.json) and [restore procedure](README.md). Confirm the exact manuscript revision in [the current index](../../docs/CURRENT_MANUSCRIPT.json). Use fresh extraction directories, compare the external SHA-256 values first and record the names of the copies actually reviewed. Never sign against a summary alone.

| ID | What a human should inspect | Decision to record | Status |
|---|---|---|---|
| H1 | Compare the execution commit, pre-execution source freeze, conditions, actual Android tool versions, failed requests and readiness attempts with the methods. Distinguish the two unavailable legacy runs from these new observations. | Can the sampling, input, interruption and known-outcome statements be verified? | PENDING |
| H2 | For every E1/E2 condition extract the APK asset and compare its digest to the working model and device observation. Follow the generated Java and instrumentation from asset load through process, duplicate buffer read and the real getter. Check unmodified source, classes, packaged DEX/native contents and recorded install path. | Does this identify the precise public path, without substituting an isolated decoder? | PENDING |
| H3 | Check canonicalization, buffer exclusions, the single description edit and ZIP label payloads. Compare all raw bytes by input. Read the four E1 traces, the two successful controls and each reversal. Check the E2 ordered map, all score words and the repeated display name. | Are the interventions and attribution defensible? Is a caught exception reported as a failed call? | PENDING |
| H4 | Independently trace the catalog parent, publisher artifact, TFHub graph, label file and background instruction. Compare the full external list with the returned positions. Inspect the limits of later documentation, an unversioned URL and repeated strings. | Is the reference adequate for display order? If uncertain, restrict the claim to baseline-relative change. | PENDING |
| H5 | Inspect the ten P2 APKs, freeze, device identity and supported calls. Trace the nested Task cause and the wrapper getter stack. Check returned-score alignment and the scope of observations inside classify. | Does the evidence isolate the public stage in each configuration without claiming a runtime effect? | PENDING |
| H6 | Review the issue, member reply, model linkage, generator, generated getter and the selected axis in Support. Compare device inputs, wrapper and Task endpoints, and preserved failures against the fixed protocol. | Is the separate segmentation case described as an unsupported pairing with unknown historical identities? | PENDING |
| H7 | Check citations, historical E5 scope, contribution boundaries, current venue, author identity, originality, AI disclosure, access rights, backup, review delivery and final rendered pages. | Which claims or artifacts can be shared, and which require correction or removal? | PENDING |

## Unsigned review entry

Copy per item into a separate author-controlled record. Do not edit old audit forms.

- Reviewer and role, including relationship to the research team
- UTC date and scope, claim IDs and manuscript SHA-256
- Archive digests, extracted records, commands and observations
- Decision per claim, with discrepancies and corrections
- Remaining uncertainty, reviewer signature and date

Author inspection, independent human verification, readback on the same machine and a separate build reproduction are different activities. Automated tests confer no human signature. A reviewer can leave any item unresolved.
