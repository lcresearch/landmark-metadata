# landmark-metadata

Source repository for **Testing Label Preservation Across Android Classifier APIs**.

## Current state — 1 January 2027 UTC

The [T48 paper](work/aist-review-20261215/README.md#t48--current-author-review-copy)
examines a test for an API migration that should preserve the label at each
class index. After alignment, all 8,000 pairs agreed on name and score
bits. In a host JVM reconstruction, `Category.equals` rejected every pair
because the APIs stored different indices. On gray, a rank comparison flagged four differences when the
names agreed by index. After we exchanged the names within two ties in an
offline copy, the rank comparison flagged none. [Run the synthetic test](work/aist-review-20261215/README.md#when-the-rank-check-misses-both-swaps)
without Android or private records. The [source notes](work/aist-review-20261215/README.md#research-and-primary-sources)
link the migration question to earlier work on mobile deployment faults
and differential testing.

The [AIST short-paper candidate](work/aist-review-20261215/manuscript/paper.tex)
compares the saved Android lists by position, [score rank](work/aist-review-20261215/SCORE_ORDER.md)
and [class index](work/aist-review-20261215/EVIDENCE.md). After rotation,
both APIs agreed by index while each differed from the external order at 999 positions. This post hoc comparison follows the [candidate reviews
and H4/H5 audit](work/aist-review-20261215/REVIEW_20261216.md). Author review is pending.

[Run the public checks without Android](work/aist-review-20261215/PUBLIC_CHECKS.md)
to reproduce the first three rows of Table II, compare the graph and
regenerate the Java source. The isolated JVM test uses synthetic scores.
The [T40 revision](work/aist-review-20261215/README.md#t40--previous-author-review-copy)
adds a column to Table I. The [fixed baseline comparison](work/aist-review-20261215/FIXED_BASELINE.md)
uses the saved Android returns. Keeping either API on the original package
revealed all 999 changes that same-package agreement missed.

The [T38 revision](work/aist-review-20261215/README.md#t38--previous-author-review-copy)
applies the [independent agent audit and simulated reviews](work/aist-review-20261215/T37_AUDIT.md).
The wrapper reports class index −1, so the test saves tensor positions before
sorting. Both APIs agreed on the first five ranked names in every successful
pair. Looking up just the highest-scoring index in the reference detected the
rotation on both inputs. A separate [offline example](work/aist-review-20261215/SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
shows how an exchange below the top five can still pass all five expected-name
checks. It uses artificial lists and needs no model or private data.

The [AIST short-paper call](work/aist-review-20261215/T19_VENUE.md)
lists **4 February 2027** for submission through
[ICST 2027 EasyChair](https://easychair.org/conferences/?conf=icst2027).
Select **International Workshop on Artificial Intelligence in Software Testing**.
The cutoff time and zone, workshop day and registration fees remain open.
Plan for an author to register and present in San Sebastián if accepted.

The [T17 simulated reviewers](work/aist-review-20261215/T17_REVIEW.md)
favored the paired comparison in Table I. They asked for a clearer rule
for recovering indices, a shorter segmentation example and better access
to the Android observations. The [T20 revision](work/aist-review-20261215/README.md#t20--author-review-copy)
explains the index check and shortens the segmentation example. It states
which comparisons require private records. The four-page review copy includes
Codex acknowledgments and a placeholder byline. Replace the byline and recheck
the final layout before submission.

The [file comparison](work/aist-review-20261215/PACKAGE_CHECKS.md) in Table II
can be reproduced with public inputs and Python. A whole-file digest flags
all four departures from the original, including the restored package. Only
the deletion and rotation differ from the external display sequence. The
Android records locate rejection and show which labels reached each caller.

The [18 December review](work/aist-review-20261215/REVIEW_20261218.md)
checks the complete four-page render, all 21 reference identities and both
numerical tables. Separate agent checks found no blocking issue, and 312 tests
passed. It clarifies host metadata population and the title of reference 2.
Author verification remains pending.

The [minimal reviewer candidate](work/reviewer-package-20261218/README.md)
contains the selected P2 returns, raw tensors, inputs and deletion traces in
a 547,892-byte private ZIP. Its standalone reader reproduced the earlier Table I in two
isolated checks with no access to the repository, full archive or external
network. The [new column](work/aist-review-20261215/README.md#check-the-new-column-from-the-small-private-zip)
gave identical counts from this selection and the full private archive.
The [validation receipt](work/reviewer-package-20261218/VALIDATION.json)
records its identity. Models and APKs remain outside that selection. The ZIP is
local. The [rights and access review](work/reviewer-package-20261218/RIGHTS_AND_ACCESS.md)
found device identifiers and complete label lists in the nested records.
The project owner chose local retention only, with no reviewer access or R2
update. Additional permission materials await review.

The [15 December baseline](work/rebuild-20261215/manuscript/paper.tex) uses fresh
classifier executions, after loss of access to the October and November raw
packages. The original machine is unavailable and no backup was identified.
The [December record](work/rebuild-20261215/README.md) explains the rerun,
the initial P2 coverage failure, the shared-launcher correction and the
[portable evidence receipts](work/rebuild-20261215/evidence-index.json).
The [private R2 backup](work/rebuild-20261215/BACKUP.md) passed a complete
download, checksum comparison and restore. Follow the
[verification steps](work/rebuild-20261215/README.md#verify-the-private-backup)
to check a fresh copy against the committed digests.

One classifier, five package conditions and two synthetic inputs separate
structural acceptance (S), reference-backed display agreement (I) and selected
decoder compatibility (D). P checks whether the intended intervention preserved
computation and code. On deletion the wrapper exposes 999 labels before
inference. Processing succeeds and the category getter rejects the mismatch.
Task rejects it at construction on the same Android device. Rotation changes
999 returned label strings under equal score bits. We compare `getLabel()`.
Task's localized `getDisplayName()` field was empty. The reference concerns
display order. These observations establish neither task accuracy nor prevalence.
E5 remains supporting context.

[Support #770](https://github.com/tensorflow/tflite-support/issues/770) concerns
a segmentation route that the project member described as unsupported. Its
December reconstruction uses an example model whose identity in the 2022
report remains unknown. The [generation and decoder checks](work/aist-review-20261215/GENERATION_AND_DECODING.md)
trace the classifier's saved inputs and explain why two wrapper getters
fail the same label-count check for different reasons. The [claim map](work/rebuild-20261215/CLAIM_EVIDENCE.md)
retains the incomplete segmentation collection.

This repository contains research code, manuscript source and necessary text.
Models, SDKs, emulators, builds, raw observations and evidence archives stay
outside Git. The [human handoff](work/rebuild-20261215/ARTIFACT_HANDOFF.md)
remains open.

## Current code

Use [experiment/README.md](experiment/README.md) and its [runbook](experiment/RUNBOOK.md).
The exact staging dependency list is [experiment/source-map.json](experiment/source-map.json).
Historical source versions are [archived at a fixed Git commit](archive/README.md);
auxiliary evidence readers are separated from the focal execution in [support](support/README.md).

## Start here

| Task | Entry point |
|---|---|
| Read the current paper | [Current manuscript source](work/aist-review-20261215/manuscript/paper.tex), [build instructions](work/aist-review-20261215/README.md#rebuild-the-candidate), [Table I and rank check](work/aist-review-20261215/SCORE_ORDER.md), [Table I fixed baseline](work/aist-review-20261215/FIXED_BASELINE.md), [Table II public checks](work/aist-review-20261215/PUBLIC_CHECKS.md), [claim–evidence map](work/rebuild-20261215/CLAIM_EVIDENCE.md) |
| Inspect historical reported-case work | [#770 reconstruction](work/support770-reconstruction-20261111/RESULTS.md), [original screening/stop rules](work/case-screening-20261111/SHORTLIST.md); #319 remains unexecuted |
| Inspect the historical November execution | [Observed results](work/focal-rerun-20261110/RESULTS.md), [runbook and prerequisites](work/focal-rerun-20261110/README.md), [local archive receipt](work/focal-rerun-20261110/delivery-record.json) |
| Continue the project | [Active TODO](TODO.md), [current memory](MEMORY.md), [decisions](docs/DECISIONS.md), [repository policy](AGENTS.md) |
| Locate current code or historical versions | [Current experiment](experiment/README.md), [archive and restore](archive/README.md), [repository map](docs/REPOSITORY_CLEANUP.md) |
| Check provenance and author questions | [Current manuscript pins](docs/CURRENT_MANUSCRIPT.json), [unsigned author handoff](work/rebuild-20261215/ARTIFACT_HANDOFF.md), [exact evidence identities](work/rebuild-20261215/evidence-index.json), [input recovery](work/input-recovery-20261110/README.md) |
| Trace historical sources | [Original import index](docs/SOURCE_IMPORT.json), [P2/P3 import index](docs/SOURCE_P2P3.json), [historical reading notes](docs/HISTORICAL_README_NOTES.md) |

## Source checks

Run from the checkout with Python 3:

```sh
python3 scripts/check_source_tree.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

These commands check source scope, navigation, syntax, 354 preserved imports
(in the working tree or verified Git archive), the import-backed memory hash,
current/historical manuscript and evidence-index pins, and verifier regressions.
They do not run model experiments or revalidate excluded raw evidence.
Historical missing-evidence locators produce warnings; changed imported bytes fail.
Use a full checkout. The archive check reads the pre-cleanup commit. The
candidate check verifies the cited comparison files against their Git revision.
The [index](docs/CURRENT_MANUSCRIPT.json) separately pins the maintained
[stream reader](work/aist-review-20261215/crosscheck_streams.py). Later checks
on that reader leave the cited version available at its original revision.

## Reproduction and manuscript builds

Build the [current AIST candidate](work/aist-review-20261215/README.md#rebuild-the-candidate).
The [manuscript index](docs/CURRENT_MANUSCRIPT.json) identifies the source and
the specific PDF for author review. The private ZIP contains the earlier baseline.
Use the [December readback guide](work/rebuild-20261215/README.md) for the
portable packages and the [focal runbook](experiment/RUNBOOK.md) for a fresh
execution. To select the December execution sources, first follow the
[two-checkout instructions](work/rebuild-20261215/README.md#run-again-from-sources).
Both execution routes use the maintained P2 reader.
The [validation record](work/rebuild-20261215/VALIDATION.md) covers
the 15 December baseline and tests. [AIST 2027](work/aist-review-20261215/T19_VENUE.md)
is a working target. Venue, authors and submission are unconfirmed. The
[historical reproduction inventory](docs/reproduction/README.md) preserves
original external locators and older commands. Choose fresh external directories.

Publish source changes on a feature branch through a PR. Merging requires an
explicit instruction; use squash by default. Keep excluded evidence outside the
repository, including Releases and LFS. `TODO.md` is the sole active checklist;
timestamped plans and reports describe their original scope.
