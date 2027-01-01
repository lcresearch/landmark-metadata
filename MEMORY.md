# Project continuation

Current as of 1 January 2027 UTC. Read [TODO](TODO.md),
[decisions](docs/DECISIONS.md) and [repository policy](AGENTS.md) before work.
Use the [repository map](docs/REPOSITORY_CLEANUP.md) to distinguish maintained
code from preserved snapshots. This file summarizes current state; dated detail
belongs in its work record and Git history.

## Independent review and handoff

[T47](work/aist-review-20261215/T45_POSTING.md#t47-overlap-across-manuscript-paths)
extends the posting check beyond the AIST path. Sixteen of 17 other manuscript
versions report the getter failure and 999 changed or mismatched names.
The December baseline and T44 analyze the same Android returns. H7 and
T21 remain open for authors to assess related drafts and other postings.

[T46](work/rebuild-20261215/ARTIFACT_HANDOFF.md#h7-test-data) traces the
classifier inputs, synthetic comparison lists and JVM scores to their code.
H7 asks authors to check whether IEEE’s rule for AI-generated simulation
data applies. The Android observations, T44 paper and draft disclosure
are unchanged.

[T45](work/aist-review-20261215/T45_POSTING.md) checked public copies for
H7 and T21. All 15 AIST TeX versions fetched without authentication matched
the index. Three versions were absent from main history. The authors still
need to review other copies and resolve how IEEE posting guidance applies to
GitHub. No notice was added and no submission was made.

[T43](work/rebuild-20261215/ARTIFACT_HANDOFF.md#h5-comparisons) adds a
read-only check for authors with the full focal ZIP. On 27 December all
20 Table I cells matched the T42 source and supplied four-page PDF. Both
private routes reproduced the fixed comparisons and the separate tied-name
example. They reuse one run. The paper and archives are unchanged and H5
remains unsigned.

[T39](work/aist-review-20261215/PUBLIC_CHECKS.md) reproduced the first three
Table II rows, graph preservation and Java generation from public packages.
The isolated JVM probe uses synthetic scores. It cannot verify Android
execution. The [fixed baseline](work/aist-review-20261215/FIXED_BASELINE.md)
reuses recorded lists. Keeping either API on the original package revealed
999 unequal labels on rotation for each input. The maintained reader now
cross-checks loaded label counts. The archived report digests still match.
T15 and H1–H7 remain open. T16 keeps the review ZIP local.

[T37](work/aist-review-20261215/T37_AUDIT.md) checked T27 against the original
streams and official tests. Both simulated reviews leaned weak reject over
novelty and private evidence. All table cells were reproduced. Two new
[synthetic checks](work/aist-review-20261215/SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
demonstrate the limits of agreement and top-five checks offline. T19 remains
open. [T38](work/aist-review-20261215/T38_REVISION.md) applies the findings.

The owner authorized continued independent agent review, revisions and
squash merging of verified paper-project PRs on 25 December. Keep the
PR-only workflow. Recheck the exact head and base and the final tree.
Keep authorship, permissions, human sign-off and submission with the authors.

## Repository review

[T29–T36](docs/T29_T36_REPAIRS.md) address the [T28 review](docs/T28_REPOSITORY_REVIEW.md)
of `fb150a2`. Use the [maintained runbook](experiment/RUNBOOK.md) and its
separate reader checkout when using December sources. Keep the original P2
shared-launcher failure. The maintained P2 reader passed 436 checks on 207
files, including completion logs. The four pinned comparison reports matched.
After an independent agent reproduced a gap in the retry checks, T33 also
verifies the copy records behind retained observations across earlier attempts.
All 13 regenerated Java files matched the saved sources. No new Android
execution took place. Those repairs left the paper, private packages and H1–H7 unchanged.
Continue with [author decisions](TODO.md#p3--prepare-the-submission) and
T15 rights review. The Table I ZIP stays local under T16.

## AIST short-paper candidate

Use this [indexed source](docs/CURRENT_MANUSCRIPT.json) for author review.
[T48](work/aist-review-20261215/README.md#t48--current-author-review-copy)
checked Java object equality offline with Support 0.4.4. All 8,000 aligned
pairs agreed on label and score bits. Each reconstructed pair compared
unequal until the wrapper copy used its list position as its index.
Section IV-A and H5 now distinguish these checks. No inference ran.
Both layouts fit four pages. T18 and T20 remain unsigned and T21 needs a
fresh inventory including this revision.

[T44](work/aist-review-20261215/README.md#t44--previous-author-review-copy)
clarifies the two virtual cores and the single inference thread requested
per classifier. An agent checked all 45 Table II data cells against saved
records. Both layouts fit four pages. No new inference ran.

[T42](work/aist-review-20261215/README.md#t42--previous-author-review-copy)
shows how a rank comparison can miss swaps within tied scores. The edited
wrapper list was an offline copy. The [public test](tests/test_aist_score_order.py#L208)
uses invented scores and names. The ten paired APKs were built before
instrumentation and ran after the wrapper replays. No new inference ran.
The numbered tables and disclosure match T41. The private ZIP remains local.

[T41](work/aist-review-20261215/README.md#t41--previous-author-review-copy)
revises the English text and references. Both tables and the disclosure
match T40. No new device run or inference took place. H1–H7 still need
author decisions. The private selection stays local.

[T40](work/aist-review-20261215/README.md#t40--previous-author-review-copy)
adds the fixed comparison to Table I. The original ZIP, read with the
[additional comparison](work/aist-review-20261215/README.md#check-the-new-column-from-the-small-private-zip),
gave the same counts as the full private archive. The frozen reader predates
the new column.
Both trial layouts fit four pages. Verify H4 and H5, replace the byline
and confirm the Codex disclosure before the final build.

[T38](work/aist-review-20261215/README.md#t38--previous-author-review-copy)
separates how to match categories during migration from how to choose
expected names. A fresh simulated reviewer of the final PDF leaned weak
accept. Modest novelty and private device records remain concerns. The two
tables in T38 match T27. The [author form](work/rebuild-20261215/ARTIFACT_HANDOFF.md) remains unsigned.

[T27](work/aist-review-20261215/README.md#t27--previous-author-review-copy)
applies [the merged review](https://github.com/lcresearch/landmark-metadata/pull/37).
The same eight pairs show agreement on the top five labels across APIs
and detection of rotation by checking the first label against the reference.
The paper cites official tests, DLLens and the Android example's logging
behavior. Both placeholder layouts fit four pages. Four saved reports matched
their digests. No new inference, human sign-off or release of private data.

[T26](work/aist-review-20261215/T26_NOVELTY_SIGNIFICANCE.md) reviews the merged T20 paper.
For each input the three cross-API counts are the same in all four paired
conditions. The reference distinguishes rotation. Support already tests
expected top-three indices, names and scores. The local trial explored the
choice of comparison key and expected names. It left T20 unchanged.

[T20](work/aist-review-20261215/README.md#t20--author-review-copy) revises
the release checks and clarifies the separate evidence needed to compare
classes and approve names. The owner identified OpenAI Codex and requested
a placeholder byline with a reminder before submission. The acknowledgments
describe the affected sections, tables and simulated reviews. Both the T20
PDF and a separate five-line byline trial fit four pages with references.
Rebuild after inserting the actual authors and confirming the disclosure.
The index keeps the T17 review target separate. Saved-record checks matched
four existing digests. No inference, reviewer delivery or human sign-off.

[T19](work/aist-review-20261215/T19_VENUE.md) remains open. On 1 January
the AIST call directed authors to select the workshop in
[ICST 2027 EasyChair](https://easychair.org/conferences/?conf=icst2027).
The public login page was reachable. The form behind it was not checked.
Submission is due 4 February 2027. The precise cutoff and zone, workshop day
and registration terms still need confirmation. No inquiry or submission
was sent. H1–H7 remain unsigned.

[T17](work/aist-review-20261215/T17_REVIEW.md) used the previous four-page
T10–T11 PDF. Three separate paper-only AI sessions gave weak accepts.
They recommended shortening §V and explaining the order guarantee, ties
and separately approved label mapping in §§VI–VII.
The T16 local-only decision still applies. The validity reviewer's request
for an inspectable export remains open.

[T01–T03](TODO.md#submission-tasks) identify a single [candidate](work/aist-review-20261215/manuscript/paper.tex)
for [H1–H7](work/rebuild-20261215/ARTIFACT_HANDOFF.md). Use the top-level source
and matching `aist_short_candidate` in the [index](docs/CURRENT_MANUSCRIPT.json).
The 15 December baseline and 16 December draft retain their own identities.
The paper cites [00c049c](https://github.com/lcresearch/landmark-metadata/commit/00c049c454c27b55b524290d313283ddc7058eec)
for the comparison materials. Its clean checkout passed the source check and
both saved-output readers reproduced the indexed digests. In E1 and P2 the
wrapper recorded 999 labels before inference and rejected deletion at category
access. Task rejected it at construction. No new inference or human review.

[T04–T05](work/aist-review-20261215/SCORE_ORDER.md) add a post hoc rank
column to Table I and [synthetic regressions](tests/test_aist_score_order.py).
Use the current checkout for this column. The cited snapshot covers the
earlier comparisons. A stable sort of the wrapper left four unequal labels
at two ties per gray pair, zero on the pattern and zero after matching by
index. R01 ties the wrapper's top position and reference check to its first
float32 rank. The three JSON digests reproduce from the sealed focal ZIP.

[T06–T07](work/aist-review-20261215/GENERATION_AND_DECODING.md) trace the
saved variant through 13 wrapper generation commands and 18 classifier
APK assets. R02 checks the complete wrapper classpaths against the
recorded platform path and dependency lock. Population writes a separate
copy. The DeepLabV3 example matches the reported dimensions and count.
The original reporter's digest remains unknown. R03 traces both failures
to the `Map` overload of `TensorLabel` after the `List` overload selects the
axis. The classifier has a shortened list and the segmenter selects a
spatial axis. The subsequent
category conversion rule was checked in source and bytecode only for those
failures. The strict #770 collection failure stands. No new generation,
device execution or human sign-off.

[T08–T09](work/aist-review-20261215/PACKAGE_CHECKS.md) add a public file
comparison to Table II. On 18 December the five reconstructed packages and
external list matched the preserved inputs. Both static checks distinguished
the two edits. Only the digest also flagged the description control and
restoration, whose eight changed bytes are ZIP timestamps. The paper explains
how executing the public calls locates rejection and tests the exposed mapping.
No new inference.

[T10–T11](work/aist-review-20261215/REVIEW_20261218.md) review PR #31's
code, references, numerical tables and four-page render. Separate agent checks
found no blocking issue. All 312 regression tests passed. Table II now identifies
host population explicitly, and reference 2 uses the document's exact title.
The numerical cells are unchanged.

[T12–T14](work/reviewer-package-20261218/VALIDATION.md) prepare a 547,892-byte
private local candidate containing the ten P2 collection streams, prescribed
inputs, display reference and a standalone reader. It reproduces the eight
Table I pairs and three deletion failures without the complete archive.
Two isolated recipient checks reproduced the indexed rank digest. All 358
tests passed. Models, APKs and the complete graph bridge are excluded. The
[receipt](work/reviewer-package-20261218/VALIDATION.json) records the local
path and source revision.

[T15–T16](work/reviewer-package-20261218/RIGHTS_AND_ACCESS.md) rechecked the
original digest, both T14 report digests and the three external bodies.
All 16 returns contain the full foreground multiset. An identical Support
v0.4.4 fixture has an Apache 2.0 package declaration. The original ZIP lacks
license copies and preserves device and path details. Keep it private.
T15 awaits additional permission materials. The owner decided T16 for
this ZIP only. Retain it locally, with no reviewer access or R2 update.
No derivative, inference or human verification occurred.

The [16 December review](work/aist-review-20261215/REVIEW_20261216.md)
covered the candidate at `54c5e2f`. The fresh H4 public acquisition reproduces
the sealed graph comparison and ordered strings. H5 also passes a separate
calculation from the ten APKs and raw collection streams. The revised draft
explains the separate execution counts, wrapper key and gray score ties.
Retain the generated calls and external reference distinction. Reviewer
access remains open. Keep the outside-top-five swap hypothetical.

The [simulated reviews](work/aist-review-20261215/README.md) cover the December
baseline. The [candidate](work/aist-review-20261215/manuscript/paper.tex) adds
a [post hoc comparison](work/aist-review-20261215/EVIDENCE.md) using the same
eight successful P2 pairs. Iteration order gives 999 or 1,000 label differences
even on the original. After alignment the two APIs agree on all score words
and labels. Rotation differs from the external list at 999 positions per API.
The archived PDF remains the baseline. Use the separate candidate pins in
[the index](docs/CURRENT_MANUSCRIPT.json) for review. Prioritize H4 and H5.
All seven human decisions remain open. Reviewer delivery is deferred.

## Evidence storage

Follow the [GitHub and private R2 workflow](docs/DECISIONS.md#private-evidence-storage).
The [December backup receipt](work/rebuild-20261215/BACKUP.md) identifies the
bucket, object names and verified scope. Start there when the original workspace
is unavailable. Use a new prefix for separately authorized backups.
The T16 local-only decision applies to the Table I candidate.
The separate [review addendum](work/rebuild-20261215/review-receipt.json) has also
passed full private-R2 download and fresh extraction. Its original input packs
remain unchanged.

## Current code layout

The 11 November code cleanup puts the focal dependency closure in
[experiment](experiment/README.md), with an explicit 27-destination staging map.
Initialization copies selected model/E1/E2/P2 sources instead of whole historical
suites. [archive](archive/README.md) verifies and restores removed source paths
from fixed ancestor `e9da459f6043684cdecba913c9c711433371909d`; imported bytes and
historical manuscript pins are unchanged. Auxiliary reader inputs live under
[support](support/README.md). A fresh source-only initialization validated the
recovered model/reference pins; no Android/model execution was performed.
[PR #22](https://github.com/lcresearch/landmark-metadata/pull/22) and cleanup PR #21
were squash-merged; their reviewed trees and sole parents were verified. The
[follow-up review](docs/PR21_REVIEW.md) fixed the ordinary source-check command
and paper readback/index paths without changing the paper/evidence pins or
performing new inference.

## December execution and research boundary

Start with the [December run](work/rebuild-20261215/README.md), [claim map](work/rebuild-20261215/CLAIM_EVIDENCE.md)
and [archive checksums](work/rebuild-20261215/evidence-index.json). The original
machine is inaccessible. No known November backup exists. New execution from
`88aed79cccfde6aa9e08ac695384ceca940b05b4` used the fixed sources, matched
model/input/reference bytes and new APKs. Outcomes were already known.
Do not recreate historical execution records from the new observations.

The classifier getter threw on the four E1 deletion observations after process.
The other 28 E1/E2 lists preserve all score bits. A one-position rotation changes
999 names. P3 covers the six-body publisher reference for display order only.
The wrapper and Task reject deletion at different public operations on one AVD.
The P2 reader originally expected a standalone launcher. The shared launcher
was staged and frozen under Android. Retain the failed report alongside the
corrected coverage check. The latter uses unchanged device files.
The reported segmentation case has separate bounds, consumer configuration
and evidence. Do not pool the unsupported route with classifier mutations.

The [five review repairs](work/rebuild-20261215/REVIEW_FIXES.md) now bind the
per-condition command and collection records to saved outputs, check P2 invocation
timing, verify numeric scores against float32 words, share credential exclusions,
and require normal Task logcat success. All 265 tests and 396 P2 checks pass.
All 2,119 restored evidence files retain their contents and modification times.
The #770 strict reader still fails; 135 supplementary checks retain the status
`VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`. No inference was rerun.

The user authorized squash integration of #25 then #26. #25 is merged at
`44a5f49423a171e2c2d24e9bd5fd08a56386bfd0` with verified parent and tree.
[#26](https://github.com/lcresearch/landmark-metadata/pull/26) was squash-merged at
`170ae51fab15b2c1f78b5e6bb4472a1848c19df5` with verified parent and tree.

Use the [combined archive verification steps](work/rebuild-20261215/README.md#verify-the-private-backup)
for the December transfer. The four files include the readback ZIP frozen at
`ca277d4`. Later checksum documentation lives in the repository. Preserve the
original source snapshot inside the ZIP.

Human verification is pending against the [AIST checklist](work/rebuild-20261215/ARTIFACT_HANDOFF.md).
The [private R2 backup](work/rebuild-20261215/BACKUP.md) passed full download
and restore on 15 December. Its receipt updates the earlier local-only status.
Reviewer distribution, submission and merger remain separate decisions. Keep PR-only delivery,
squash only with explicit authorization, and keep binaries out of Git.

## Earlier records and unavailable locators

The following November account is historical. Its use of “current”, “retained”
or “available” refers to that time. It cannot establish access to those bytes today.

### November manuscript and research boundary

**Validation Boundaries for Model Label Resources: A Controlled Classifier Case
Study** now uses the [11 November short-paper revision](work/acceptance-paper-revision-20261111/REVISION_NOTES.md).
It incorporates the November E1/E2/P2 rerun and P3 six-input core, and explicitly
discloses old evidence loss, known outcomes, two interrupted collections, selected
continuations and the P2 reader correction. The four-page source retains the
narrow case-study framing; the October full companion stays historical/unchanged.
The [current pointer](docs/CURRENT_MANUSCRIPT.json) binds the new source, claim map,
handoff and 1,036-member evidence index while retaining old manuscript identities.
Saved-byte Android/P2/P3 rechecks and full 2,120-member archive verification pass;
these are new editorial readbacks, not new model execution or human verification.
After cleanup, the old 48-source index resolves 36 working-tree files, eight
archived blobs and four exact earlier Git versions. The earlier 47-plus-S40
resolution describes the pre-cleanup checkout. No pin was silently refreshed. The [six current author questions](work/acceptance-paper-revision-20261111/ARTIFACT_HANDOFF.md)
and all historical human-audit entries remain **PENDING**. No venue is selected.

The contribution is a bounded empirical study: one classifier graph, five model
byte conditions, two synthetic inputs and selected consumer configurations.
S/I/D stay separate; P supports intervention validity. E5 showed no extra rejection
over the matched simple baseline or Task initialization. Do not infer prevalence,
natural defects, prediction accuracy, production crashes or a new detector advantage.
Hand/E4/parser history is auxiliary and was not recreated by the focal rerun.

### Focal execution — 10 November 2026

The user authorized rerunning experiments after losing the former cloud evidence.
[Input recovery](work/input-recovery-20261110/README.md) matched all five model
conditions, both RGB inputs and six P3 input bodies to existing pins. The
[new runbook](work/focal-rerun-20261110/README.md) records verified prerequisites,
commands and deviations; [RESULTS](work/focal-rerun-20261110/RESULTS.md) records
actual outcomes. Matching fresh results do not authenticate the old execution.

- E1/E2 primary/replay: eight builds, sixteen condition/phase records, 32 input
  observations, 28 decoded lists and four caught deletion-getter failures after
  inference. Raw outputs match; permutation changes 999 label positions and
  restoration reverses the change. The strict automated audit passes.
- P2: ten configurations, 18 observations, 16 decoded lists and ten wrapper
  tensors; all 348 maintained checks pass. Eight shared successful pairs have
  identical returned score bits/labels. Task rejects deletion at construction;
  the wrapper rejects it at the getter. Task native raw tensors were not observed.
- P3 core: 165 non-metadata buffers match; original/permutation/restoration match
  the qualified display reference at 1000/1/1000 positions. Stable IDs remain
  ABSTAIN. The full 30-request search and auxiliary synset inquiry were not rerun.

Two E1 chat interruptions and their original records remain preserved. Completed
scientific outcomes were kept; only missing transport collections were continued
with separate invocation and selection/copy identities. The first P2 readback
failed because its expected Java cause omitted a prefix. The corrected reader
requires the full exact message; the original reader/FAIL and unchanged device
bytes remain available. Setup and P3-analysis failures are also retained.

Historical model/reference, eleven wheel, Android/JDK and Java pins matched.
Python 3.11.16 is a newly recorded uv distribution; the old interpreter was not
pinned. The run used a software AVD with `-accel off`. The execution host saw
`/dev/kvm`; acceleration usability was not established. All phases finished,
the owned emulator was stopped and 176 source/regression tests passed.

### Historical evidence availability and retention

Current external locations, recorded by the November run:

| Material | Location / identity |
|---|---|
| Recovered focal inputs | `/home/hsz/landmark-evidence/input-recovery-20261110` |
| Recovered references | `/home/hsz/landmark-evidence/reference-recovery-20261110` |
| New execution and retained failed attempts | `/home/hsz/landmark-evidence/focal-rerun-20261110` |
| New local archive | `/home/hsz/landmark-evidence/focal-rerun-20261110-evidence.tar.gz` |

The [delivery receipt](work/focal-rerun-20261110/delivery-record.json) records
3,321,366,905 bytes, 2,120 members verified by full readback and archive SHA-256
`57970b8ff5a4127caf11b13bdc9837ed2479c13dbb488cfc5262506a76535afd`.
It is local retention, not remote backup, reviewer access or a complete offline
environment. The receipt/final docs postdate archive sealing; the archive is not
a snapshot of the final PR tree. Executed source identities are retained inside.
The later manuscript revision re-read the whole archive and selected live files;
its reports are retained under `/home/hsz/landmark-evidence/paper-revision-20261111/`.
Original experiment records remain unchanged; the new review outputs postdate the archive.

The old cloud `/workspace` material is unavailable here: all 39 inventoried paths
were absent and a bounded local filename search found no archive candidate.
This does not prove permanent loss from every backup. The October selected
`focal-saved-evidence.tar.gz` was 1,924,911,456 bytes, SHA-256
`1e6f9737ecdaf426b8e4a30391fd1298b6f503e39d8c17423c521376b86c746e`;
its [historical recovery record](work/evidence-recovery-20261005/README.md) is
not evidence of current availability. Later reconstruction/parser/E5 gaps remain
separate, as recorded in the [missing list](work/evidence-recovery-20261005/MISSING.md).

Historical locators below preserve provenance and the import-backed hash guard.
They are not current paths or download links; excluded manifest hashes cannot
be verified from this source-only checkout:

| Local package | Identity |
|---|---|
| `/workspace/metadata-contract-e2e-20261004T030536Z` | `SHA256SUMS` SHA-256: `aba0739ac893ee69795556d43384029d20cc096a584156d0f0c37638fdc8751d` |
| `/workspace/metadata-contract-audit-20261004T062010Z` | `SHA256SUMS` SHA-256: `b73388bf6ce263d9fff7659a90166d80ae56544d540a12620768a1bc8a8af89d` |
| `/workspace/metadata-contract-paper-revision-20261004T065132Z` | Revised `manuscript/paper.tex` SHA-256: `390445a494c24cf9e9069ca3d5ab62e4d0174587f631856b764846d54908782d` |
| `/workspace/metadata-contract-p2p3-20261004T073824Z/P2` | Same-Android `SHA256SUMS` SHA-256: `d903826e8d6f666921ba9e6e9247fe541cb3b7c6b8170113c4b5c572f82f58d5` |
| `/workspace/metadata-contract-p2p3-20261004T073824Z/P3` | Reference inquiry `SHA256SUMS` SHA-256: `77345fcadf085095d23722ac7a16ef7c4d5d34c202e4f32b7046750cad919de3` |
| `/workspace/metadata-contract-p2p3-20261004T073824Z` | Final 1,159-entry `SHA256SUMS` SHA-256: `aed26d18de158a3eebf5dcd7a3996356da99419779b689addd1f083a6a0cec27`; excludes P2 SDK/AVD operational state |

### Historical repository delivery

The user subsequently authorized review and squash integration of the cleanup
and its prerequisites. On 11 November, both prerequisite PRs were squash-merged
into `main` and their sole parents and complete reviewed trees were verified:

- [PR #18](https://github.com/lcresearch/landmark-metadata/pull/18), input recovery:
  `f4a6d8f4db7e7a04ce49dd28e1e4298398208f6f`, matching reviewed head `05e6b22…`.
- [PR #19](https://github.com/lcresearch/landmark-metadata/pull/19), new focal run:
  `df56b9f6920a2478ff6c8c4fbd9d1e1f04aabc9b`, matching original reviewed head `a94b98f…`.

[PR #20](https://github.com/lcresearch/landmark-metadata/pull/20) contains the cleanup
and these integration notes; its verified GitHub merged state is the terminal
completion record. Dependent feature branches received content-preserving ancestry
sync commits before retargeting to main; no force push or direct main push was used.
Review passed 170 tests at #18 and 176 for the final code, source/import/manuscript
checks, and ten selected external-record digests. No new model execution or full
archive readback was performed during this review. Human verification remains pending.

PR #22 and the subsequent code-cleanup PR #21 are merged; their integration
reached `8005274e9eccbea30fb3189779f03e8d693b3720`. The acceptance-focused follow-up is in
[PR #23](https://github.com/lcresearch/landmark-metadata/pull/23), squash-merged at
`fd9ce5d27b5add8c4fe2242450bfaa8db45ed16f` after preserving PR #24. Its sole parent
is `c82253d…`, and its tree matches reviewed head `dc367576…`. It retains the preceding evidence index
and observations, with four explicit acceptance decisions and concise provenance.
The user subsequently authorized reviewing and squash-merging #23, then one
bounded #770 reconstruction following the shortlist's stop rules. See the
[PR review](docs/PR23_REVIEW.md). This does not authorize #319 execution or
a version sweep; human verification and evidence publication remain separate.
The maintenance refactor separates initialization and evidence indexing into
named validation, preparation and recording steps. Command-line interfaces and
evidence-selection rules remain fixed; historical producers are not rewritten.
It also reconciles current status documents and was merged in PR #24 at
`c82253d`. PR #23 preserves this refactor and carries the new paper forward.

Validation passes all 199 tests and source/import/archive checks. Before/after
initialization matches all 49 output files and the complete directory/link layout;
indexing matches all 1,036 selected records and 48 historical-source resolutions.
Only external roots, generated times and the two changed drivers' verified source
identities differ. Comparison outputs are retained under `/tmp/landmark-refactor-*`.
That maintenance validation performed no Android/model execution or human verification.

Next: retain a second verified evidence copy, complete human review, resolve any
auxiliary claims retained for submission, provide reviewer access and select a venue. See [TODO](TODO.md) for completion criteria.
Do not start another broad model/mutant campaign by default.

The former 561-line continuation history remains available
[at the cleanup base](https://github.com/lcresearch/landmark-metadata/blob/a94b98ffdce5814b9db717ae8d4db4fd8a80f3f2/MEMORY.md).
Dated work records and historical audit targets remain in the tree. Their old
"current", open-PR and evidence-availability statements describe their own time;
they do not override this file, TODO or repository policy.

The [bounded public-report screen](work/case-screening-20261111/SHORTLIST.md)
re-read the existing seven reports and 69 comments. It selects Support #770
(unsupported segmentation/generated-interface combination) and #319 (default
versus metadata asset selection) as conditional reproduction candidates. At screening time, exact
linked responses supplied TFL3 prefixes but full model hashes were missing.
#870's linked Drive file returned 404. Screening itself established no new
model execution or natural defect; the paper sample is unchanged.
Fresh public responses and availability prefixes are retained outside Git at
`/home/hsz/landmark-evidence/case-screening-20261111/`.

### Support #770 reconstruction — 11 November 2026

The [separate bounded run](work/support770-reconstruction-20261111/RESULTS.md) acquired
the full metadata/2 model (`9711334d…`, 2,780,051 bytes), with output
`[1,257,257,21]` and 21 labels. AGP 7.4.2/Gradle 7.5.1 generated the actual wrapper;
its source was compiled unchanged with Support 0.4.4/TFLite 2.13.0. On one gray-127
input, construction/process passed and its category getter threw the reported
21-versus-axis-1 error. Task Vision/Base 0.4.4 constructed and segmented the same
bytes/input, returning one category mask and 21 labels. Preserve that complete
wrapper FAIL; neither scientific call was retried. One fixed configuration and
all declared bounds were respected, and the owned software AVD was stopped.

Original versions/model digest/image remain unknown: this is a known-mechanism
reconstruction of an unsupported consumer combination, not exact 2022 replication,
a supported-path natural defect, accuracy measurement or LiteRT version effect.
Generator, build-time metadata, runtime Support and Task identities are separate.
The current paper/evidence pins and human PENDING statuses remain unchanged.
The [delivery receipt](work/support770-reconstruction-20261111/delivery-record.json)
binds locally retained evidence; a second durable copy/reviewer access remains open.
This run is delivered in [PR #25](https://github.com/lcresearch/landmark-metadata/pull/25),
which is now squash-merged at `44a5f49`. Its [historical review fixes](work/support770-reconstruction-20261111/REVIEW_FIXES.md)
require reached outputs, bind install/instrument/collect records to the consumer,
and enforce the 600-second build budget. A further boot-cleanup review repair
stops/reaps the owned emulator on startup exceptions and delays PASS until handoff.
The current reader passes 117 checks on unchanged evidence; 236 regressions pass.
No generation/build/inference was rerun,
and sealed files/receipt retain their original bytes and modification times.
#319 and version comparisons remain outside the authorized execution scope.
