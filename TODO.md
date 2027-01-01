# Current research TODO

Updated 1 January 2027 UTC. This is the single active checklist.
Start with [MEMORY](MEMORY.md) and follow [AGENTS](AGENTS.md).

## Submission tasks

Keep each T number after completion. Assign new tasks from T49 onward.
P0–P4 denote priority here. P in the study denotes preservation.

### P0 · Fix the review target

- [x] **T01** Cite the [verified comparison snapshot](https://github.com/lcresearch/landmark-metadata/blob/00c049c454c27b55b524290d313283ddc7058eec/work/aist-review-20261215/EVIDENCE.md). Check its source tree and both saved-output digests.
- [x] **T02** Separate observing 999 loaded labels before inference from automatic rejection in [Section III and Table II](work/aist-review-20261215/manuscript/paper.tex).
- [x] **T03** Align the [current index](docs/CURRENT_MANUSCRIPT.json), [build instructions](work/aist-review-20261215/README.md#rebuild-the-candidate) and [unsigned author checklist](work/rebuild-20261215/ARTIFACT_HANDOFF.md). Retain the December baseline separately.

### P1 · Strengthen the paper

- [x] **T04** Recompute [stable score sorting](work/aist-review-20261215/SCORE_ORDER.md) on eight saved pairs. Keeping wrapper tensor order on ties left four label differences per gray pair and none on the pattern.
- [x] **T05** Add [regression tests](tests/test_aist_score_order.py) for tied scores, duplicate labels, sorting and malformed inputs. R01 covers the first tensor position and reference label when distinct decimals tie in float32.
- [x] **T06** Trace the [separate population check and generation inputs](work/aist-review-20261215/GENERATION_AND_DECODING.md). All 13 classifier generation commands reference the saved variant. All 18 APK assets match. R02 checks each wrapper classpath against the API-30 platform path and ordered dependency lock.
- [x] **T07** Qualify the [#770 reconstruction](work/aist-review-20261215/GENERATION_AND_DECODING.md#t07--what-links-the-segmentation-case-to-770) and distinguish the observed constructor failures from the later category conversion check. R03 traces axis selection in the `List` constructor and rejection in the `Map` constructor.
- [x] **T08** Compare [ordered labels and whole-package SHA-256](work/aist-review-20261215/PACKAGE_CHECKS.md) for five conditions. Public reconstruction and restored files gave identical reports. Restoration differed from the original only in eight ZIP timestamp bytes.
- [x] **T09** Revise [the short paper](work/aist-review-20261215/manuscript/paper.tex) around the release decision. Table II separates the two static checks from evidence of rejection stage, key coverage and returned labels. Keep E5 as supporting context.
- [x] **T10** Review the [four-page layout, 21 references and both tables](work/aist-review-20261215/REVIEW_20261218.md). Clarify host metadata population and correct the code-generation document title. Numerical results are unchanged.
- [x] **T11** Submit and independently review [PR #31](https://github.com/lcresearch/landmark-metadata/pull/31). Separate agent checks found no blocking issue, and all 312 tests passed. Human verification remains pending.

### P2 · Enable reviewer verification

- [x] **T12** Assemble the [minimal private candidate](work/reviewer-package-20261218/README.md) for Table I. Its ten original collection streams contain 16 lists, ten wrapper tensors, input identities and all P2 deletion traces. The 547,892-byte ZIP stays outside Git.
- [x] **T13** Provide the [standalone verifier](work/reviewer-package-20261218/verify_bundle.py). It uses the bundled calculations and Python standard library, without the full archive, repository or Android toolchain.
- [x] **T14** Verify [extraction and recomputation](work/reviewer-package-20261218/VALIDATION.md) in two fresh isolated recipient directories. Rank results match the complete-archive digest. All 358 tests pass, including 46 new regressions. Reviewer delivery and human verification remain pending.
- [ ] **T15** Check the authors’ additional permission materials against the [original ZIP and rights inventory](work/reviewer-package-20261218/RIGHTS_AND_ACCESS.md#t15-follow-up-for-the-authors). The privacy scan and upstream license checks are complete. Redistribution remains unresolved.
- [x] **T16** Record the [owner’s decision](work/reviewer-package-20261218/RIGHTS_AND_ACCESS.md#local-retention-decision) for the Table I ZIP. Keep it local only, with no reviewer access and no R2 update. Prior backups are unchanged.

### P3 · Prepare the submission

- [x] **T17** Run the [paper-only AIST review](work/aist-review-20261215/T17_REVIEW.md) on the four-page T10–T11 PDF. Three fresh AI sessions gave weak accepts. The report distinguishes proposed edits from the unchanged reviewed paper.
- [x] **T26** Recheck [novelty and practical significance](work/aist-review-20261215/T26_NOVELTY_SIGNIFICANCE.md) against official tests, differential testing and the eight saved pairs. The trial left the T20 draft unchanged.
- [x] **T27** Apply [T26](work/aist-review-20261215/T26_NOVELTY_SIGNIFICANCE.md) to the [T27 paper](work/aist-review-20261215/README.md#t27--previous-author-review-copy). Separate rank agreement from checking expected names. Update the diagnostic example, nearest comparisons, Codex disclosure and manuscript index.
- [x] **T37** [Audit the T27 paper independently](work/aist-review-20261215/T37_AUDIT.md), compare the closest official tests, and publish two synthetic regressions with no private inputs. Both tables reproduced. Two simulated reviews raised novelty and access concerns.
- [x] **T38** [Revise and recheck the four-page draft](work/aist-review-20261215/T38_REVISION.md). Explain the two release decisions, document the synthetic case and verify the index order and repeated-name checks on all eight saved pairs.
- [x] **T39** [Reproduce three Table II rows, graph preservation and Java generation from public files](work/aist-review-20261215/PUBLIC_CHECKS.md). Probe the real decoder with synthetic scores. Cross-check pre-inference label counts and [keep either API on the original package](work/aist-review-20261215/FIXED_BASELINE.md) using recorded returns.
- [x] **T40** [Revise the migration comparison](work/aist-review-20261215/README.md#t40--previous-author-review-copy). Compare both APIs on the candidate with either API held on the original. Separate public JVM checks from the Android evidence and verify both four-page trial layouts.
- [x] **T41** [Revise the prose and check the research citations](work/aist-review-20261215/README.md#t41--previous-author-review-copy). Trace the examples in the saved lists, separate the harness sort from Task order, and verify both tables, links and four-page layouts.
- [x] **T42** [Recheck the two tied pairs and revise the paper](work/aist-review-20261215/README.md#t42--previous-author-review-copy). Separate the offline swaps from Android observations, add a public regression, correct the APK chronology and check both layouts.
- [x] **T43** Connect the [H5 checklist](work/rebuild-20261215/ARTIFACT_HANDOFF.md#h5-comparisons) to the [C10 evidence](work/rebuild-20261215/CLAIM_EVIDENCE.md#c10-comparisons). Recompute Table I, both fixed directions and the separate offline swaps from the full private archive. Check the smaller selection against the same results.
- [x] **T44** [Clarify the classifier thread setting](work/aist-review-20261215/README.md#t44--previous-author-review-copy) against the archived launcher and harnesses. Check both four-page layouts, the saved comparisons and the references.
- [x] **T45** [Inventory public AIST sources](work/aist-review-20261215/T45_POSTING.md). All 15 distinct versions matched the T44 index, including three found only in branch history outside main. Document the IEEE posting guidance and the questions for H7.
- [x] **T46** Trace the [test inputs in §§II, V and VII](work/rebuild-20261215/ARTIFACT_HANDOFF.md#h7-test-data) to their construction code. Add IEEE’s conditional data labeling requirement to H7. The authors still need to confirm provenance under T20.
- [x] **T47** [Check other manuscript paths](work/aist-review-20261215/T45_POSTING.md#t47-overlap-across-manuscript-paths) for T21. Trace 17 versions, including two outside the main tip, and identify the shared December execution.
- [x] **T48** [Check Java category equality after alignment](work/aist-review-20261215/README.md#t48--current-author-review-copy). Rebuild the eight pairs of lists on the JVM, isolate the stored index and provide a synthetic example. Update §IV-A and H5.
- [ ] **T18** Obtain human decisions on [H1–H7](work/rebuild-20261215/ARTIFACT_HANDOFF.md). Start with H4 and H5. Inspect the shared launcher and separate #770 configuration. Record the reviewed digests, evidence, scope and date.
- [ ] **T19** [Rechecked AIST on 1 January](work/aist-review-20261215/T19_VENUE.md). The call directs authors to select AIST in [ICST 2027 EasyChair](https://easychair.org/conferences/?conf=icst2027) for 4 February 2027. Verify the workshop form, cutoff time and zone, workshop day, eligible author pass, price and registration deadline. Plan for one author to attend and present in person.
- [ ] **T20** The [current paper](work/aist-review-20261215/README.md#t48--current-author-review-copy) retains the placeholder byline and draft Codex acknowledgments. Before submission, replace the placeholder with confirmed author names in order, affiliations, cities, countries and contact details. Confirm test data provenance and disclosure wording, rebuild and check the final four pages. Record the final TeX and PDF hashes.
- [ ] **T21** [Refresh the posting inventory](work/aist-review-20261215/T45_POSTING.md#refresh-before-submission), assess the related drafts, include off-repository copies and resolve the applicable notice and timing. Obtain final author approval and submit.

### P4 · Optional research after the short paper

- [ ] **T22** Test explicit axis selection on the #770 decoder path.
- [ ] **T23** Investigate distinct natural cases under the stopping rules below.
- [ ] **T24** Assess a consumer-specific extension to E5. Keep preflight ancillary in this paper.
- [ ] **T25** Consider another framework or runtime.

## Repository review and follow-up

See the [repair report and verification limits](docs/T29_T36_REPAIRS.md).

- [x] **T28** [Review the repository after #38](docs/T28_REPOSITORY_REVIEW.md). Recheck public inputs, local evidence, synthetic counterexamples and paper layout. Keep H1–H7 unsigned.
- [x] **T29** Require full stream coverage and consistent exception headers, frames and causes in the Table I readers. Add negative tests and recheck sealed records.
- [x] **T30** Check P2 cleanup, installation and instrumentation completion against the command records. Test contradictory logs.
- [x] **T31** Give separate execution and reader checkout commands, preserve the old P2 failure and document continuation. Redirect historical human audit entries and clarify returned label terminology.
- [x] **T32** Before repackaging, reject noncanonical DeepLab paths and fail archive verification when the manifest is missing.
- [x] **T33** Recover completed E1/E2 attempts after interruption. Check chronology and trace retained observations through earlier and intermediate copies on retry.
- [x] **T34** Guard generation and source equality against unsuccessful or empty output. Preserve historical producer bytes.
- [x] **T35** Compare Task order on validated float32 values in both readers. Add a decimal tie regression.
- [x] **T36** Test temporary storage under the workspace, quoted staging paths and deterministic extra-JAR order.

## Completed reconstruction and reviews

- [x] **Review the source PRs and repair all five findings.** The
  [new audit](work/rebuild-20261215/REVIEW_FIXES.md) passes 265 tests and the
  saved-byte rechecks without new inference. #25 was squash-merged at `44a5f49`
  and [#26](https://github.com/lcresearch/landmark-metadata/pull/26) at
  `170ae51`. Both sole parents and reviewed trees were verified.
- [x] **Simulate three AIST short-paper reviews and revise once.** Read the
  [review and responses](work/aist-review-20261215/README.md), [new candidate](work/aist-review-20261215/manuscript/paper.tex)
  and [paired readback](work/aist-review-20261215/EVIDENCE.md). The three AI
  sessions reviewed the baseline PDF. No new inference or human sign-off.
- [x] **Review [PR #27](https://github.com/lcresearch/landmark-metadata/pull/27)
  and audit the revised candidate.** The [16 December report](work/aist-review-20261215/REVIEW_20261216.md)
  records three fresh simulated reviews, malformed-input fixes and automated
  H4/H5 checks on newly acquired public materials and sealed Android records.
  No new model execution. A second label swap remains an untested example.
- [x] Retain the [private R2 backup](work/rebuild-20261215/BACKUP.md).
  Downloaded the complete object and receipt, checked every payload and
  re-ran the saved-byte reviews. Reviewer distribution is still pending.
- [x] Back up the [review addendum](work/rebuild-20261215/review-receipt.json)
  under a separate private prefix, then download and verify its full SHA-256
  and all 78 manifest entries in a fresh directory. Preserve the original packs.
- [x] Verify the [combined archive](work/rebuild-20261215/ARCHIVE.sha256) locally
  and pin the [four files](work/rebuild-20261215/DELIVERY.sha256), including the
  source snapshot and rendered draft. Keep device files and archives outside Git.
- [x] Recover pinned inputs, rebuild E1/E2 and P2, compare the six P3 inputs,
  and verify the [new record](work/rebuild-20261215/VALIDATION.md) after relocation.
  Keep the first failed P2 review and the corrected explanation.
- [x] Separate the reported #770 case, preserve its actual public stages,
  and revise the short paper and claim map. The unsupported route cannot establish
  a supported-path defect or a runtime version effect.

## Code-layout integration

[Cleanup PR #21](https://github.com/lcresearch/landmark-metadata/pull/21) and paper
PR #22 are squash-merged. The [compatibility review](docs/PR21_REVIEW.md) fixed
moved source paths and preserved paper/index pins. Their resulting main commit
is `8005274e9eccbea30fb3189779f03e8d693b3720`.

## Code-layout maintenance

The current entry is [experiment](experiment/README.md); the old source tree is
[archived and restorable](archive/README.md). Use the explicit staging map when
adding runtime dependencies. Before the next authorized inference run, use an
absent external root and record the new source identities; this cleanup only
validates source staging and regressions, not new scientific execution.

The maintained initialization/evidence-index refactor from PR #24 is merged at
`c82253d`; its source changes and regression coverage are preserved.

## Completed foundations

| Completed scope | Record and limits |
|---|---|
| Bounded contribution and significance assessments | [Contribution comparison](research/20261004-contribution-review/CONTRIBUTION_COMPARISON.md) and [significance assessment](research/20261004-significance-review/SIGNIFICANCE_ASSESSMENT.md); support a controlled empirical case, not an exhaustive novelty claim |
| Maintained evidence readers and integrity guards | [October repairs](work/review-fixes-20261021/README.md) and [November binding repairs](work/review-fixes-20261110/README.md); synthetic regressions do not authenticate missing old executions |
| Recovery of pinned focal inputs | [Recovery record](work/input-recovery-20261110/README.md); matching model/reference/input bytes, not recovered execution logs |
| November execution and then-local packaging | [Results](work/focal-rerun-20261110/RESULTS.md) and [receipt](work/focal-rerun-20261110/delivery-record.json); E1/E2/P2 audited, P3 core complete, 2,120 archive members verified, human review and external delivery still open |
| November short paper and evidence map | [November revision](work/acceptance-paper-revision-20261111/REVISION_NOTES.md); new focal results incorporated with exact evidence identities, historical companion preserved, author questions unsigned |

## Deferred unless new evidence changes the decision

- Search for old raw records again only if a specific surviving workspace, backup
  or archive lead appears. The bounded local search found none; this is not proof
  that every backup is gone. Never reconstruct old execution records from summaries.
- Add a natural-artifact case only for a stated unresolved research question with
  fixed candidates and stopping rules. Existing public reports yielded zero
  artifact-reproduced natural cases; injected interventions are not natural defects.
- Pursue a method extension only if it adds demonstrated capability over strong
  baselines on previously uninspected supported structures. More similar mutants
  or a larger model count is not the current priority.
- Modernize historical report templates only if promoting them into maintained
  tools; keep the imported originals unchanged.

The [repository map](docs/REPOSITORY_CLEANUP.md) identifies maintained and historical
areas. The former 382-line checklist is preserved in
[Git at the cleanup base](https://github.com/lcresearch/landmark-metadata/blob/a94b98ffdce5814b9db717ae8d4db4fd8a80f3f2/TODO.md).
It is context, not a second active plan.
