# T28 · Repository review after PR #38

25 December 2026 UTC · [Reviewed tree](https://github.com/lcresearch/landmark-metadata/tree/fb150a2a754559a1a971d0ed96566d576e4d8280) · [Follow-up tasks](../TODO.md#repository-review-and-follow-up)

The saved records support the two classifier tables. The main risk is what a
future audit could accept if an input were omitted or two records disagreed.
Fix T29–T31 before handing off the audit. Keep the existing receipts, failures
and pinned source identities intact. This automated review makes no human
decision on [H1–H7](../work/rebuild-20261215/ARTIFACT_HANDOFF.md).

## Findings

### T29 · Verify coverage and exception identity

- [Stream reader, lines 144–165 and 230](../work/aist-review-20261215/crosscheck_streams.py#L144).
  Removing only `label_deletion` from an in-memory inventory skipped both
  deletion streams. Eight success pairs remained and the output still matched
  the [published digest](../work/aist-review-20261215/EVIDENCE.md#L117)
  byte for byte. Require the exact five distinct conditions, ten unique
  consumer/condition pairs, two getter failures and one construction failure.
- [Exception checks](../work/aist-review-20261215/crosscheck_streams.py#L84)
  also serve the [standalone verifier](../work/reviewer-package-20261218/verify_bundle.py#L391).
  In a synthetic fixture, a wrapper stack headed by `NullPointerException`
  with the expected method names passed resealing, extraction and verification
  while the exception field said `IllegalArgumentException`. Match the
  header, message, ordered frames and nested Task cause. The repository inventory
  is complete and all three actual headers match. The synthetic test used
  its own digest. The pinned candidate remained unchanged.

### T30 · Verify P2 completion independently of ADB exit

The [collector](../experiment/p2/run.py#L10) ignores the previous-evidence
clearance result. The [reader](../work/review-fixes-20261021/verify_p2_records.py#L256)
checks command status, timing and collected bytes. Its 137-file read set omits
the cleanup command record, install output and instrumentation output.
All ten saved configurations show cleanup exit zero, a `Success` line and final
`INSTRUMENTATION_CODE: 0`. Require those checks and reject contradictory
completion logs even with a zero ADB exit. Preserve the distinction between
instrumentation completion and a caught consumer exception.

### T31 · Make the handoff executable from a clean checkout

The [December guide](../work/rebuild-20261215/README.md#L100) calls for the
execution revision and a newer reader. A clean main-only clone lacked
`88aed79`. Fetching `refs/pull/25/head` recovered the exact revision with
the same tree as `44a5f49`. The [runbook](../experiment/RUNBOOK.md#L74)
uses the reader in the execution checkout. On the restored round that reader
exited 1 for missing `scripts/start_emulator.py`. With `set -e` this stops the
example before P3. The reader at `170ae51` matches the reviewed reader and
all 396 checks passed with shared-launcher coverage. Document two explicit
worktrees, fresh stage and output names, and how to continue after preserving
the old failure. The actual December run already performed P3 separately.

Mark the [October checklist](human-audit/README.md#L3) and corresponding
[decision](DECISIONS.md#L24) as historical. Route T18 to the current H1–H7.
Use “returned label strings” in the [overview](../README.md#L76).
[Task](../experiment/p2/TaskInstrumentation.java#L33) returned the names via
`getLabel()` and its localized field was empty.

### T32 · Check archive exclusions and missing manifests

The [DeepLab selector](../work/rebuild-20261215/bundle.py#L50) tests the raw
prefix after resolving the path for the digest check. A synthetic sealed record
under `gradle-download/` was excluded with the canonical spelling and selected
with a leading `./` or an absolute in-tree path. Reject noncanonical relative
names and apply exclusions to normalized components before packaging. The
current DeepLab ZIP index has no such transport file. Separately, the
[standalone catalog](../archive/catalog.py#L18) reported PASS with zero
verified files when its manifest was absent in a temporary copy. Require the
manifest at the CLI and before restore. The real catalog verified 280 files.

### T33 · Retain completed observations after interrupted promotion

The [resume controller](../experiment/run/resume_android_phase.py#L35)
checks its analysis view. Interrupting the first copy after a mock collector
had saved a complete failure caused the next invocation to collect again and
select the second outcome. Both attempts remained on disk. Validate prior
attempts before launching, recover the first complete record or stop on
conflict, and publish the view and provenance with recoverable writes. Test
interruption before and after each write. Keep [stage identity](../experiment/run/stage.py#L30)
and [readback chronology](../work/rebuild-20261215/invocations.py#L63)
consistent. Each December E1/E2 phase has one continuation with four conditions.

### T34 · Record generation failures at generation

An empty mock [generator](../experiment/model/codegen_one.py#L9) returned
normally with `success: false`. [E1/E2](../experiment/android/prepare_e1.py#L51)
and [P2](../experiment/p2/prepare.py#L21) can record PASS and compare two
absent source hashes as equal. Require a successful status and the actual
nonempty expected Java file before comparing bytes or invoking compilation.
All 13 saved generations have source and all 18 APK assets match. Preserve
[producer byte checks](../tests/test_current_layout.py#L52) when adding
guards to future runs.

### T35 · Use the same score representation in both readers

The [stream check](../work/aist-review-20261215/crosscheck_streams.py#L119)
rejects ascending JSON decimals 0.5 and 0.500000001. Both round to float32
word 1056964608. The [rank check](../work/aist-review-20261215/score_order.py#L39)
accepted the same synthetic tie with zero word differences. Check order using
validated float32 values and keep rejecting real increases. The eight saved
pairs passed both checks.

### T36 · Make test and staging paths portable

- With an external `TMPDIR` under `/workspace`, the [test redirect](../tests/test_observation_readback.py#L26)
  rewrites an already redirected path. The 30-test module reported four
  failures and 76 errors including subtests. All 30 passed with default
  temporary storage. Map only historical roots and test both layouts.
- [Source staging](../experiment/run/initialize.py#L106) inserted an apostrophe
  in a temporary root verbatim into a Python literal. The staged `common.py`
  failed to parse. Escape or reject unsupported paths before writing.
- [E1/E2](../experiment/android/build_android.py#L9) enumerate extra JARs
  without [P2's sort](../experiment/p2/build.py#L4). Specify identical
  classpath order in future staging. This is a code inspection finding.
  The saved compiler arguments matched.

## Rechecks on the reviewed tree

| Scope | Result |
|---|---|
| Source and history | Source check passed in a clean clone. 354 imported files, 280 archived files and 59 manuscript pins checked. 18 historical warnings. All 573 restored files matched Git blobs. |
| Regression tests | 361 passed with default temporary storage. The separate Support 0.4.4 Java label comparison matched 22 valid cases and required three abstentions. |
| Public inputs | Fresh downloads using [the file comparison](../work/aist-review-20261215/PACKAGE_CHECKS.md) reproduced the five-condition report byte for byte. |
| Private copies | Local combined ZIP and four payloads matched receipts. Full focal readback passed. Among 32 E1/E2 observations, the four deletion calls failed at the getter after processing. All four pinned comparison reports matched. |
| Table I | Isolated candidate verification reproduced the full-archive rank digest. All eight successful pairs agreed by index and on the first five ranked labels. Both APIs differed from the reference at 999 indices after rotation. |
| Support #770 | Strict readback still exited 1 for incomplete wrapper collection. The supplemental mode passed 135 checks with `VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`. |
| Paper | Both placeholder layouts fit four pages with 21 references and embedded fonts. All 26 PDF URL targets matched the source. The ordinary rebuild had a different PDF hash and identical page pixels to the pinned T27 PDF at 144 dpi. |

No new model inference, device collection, remote backup check or reviewer
distribution took place. Historical imports were checked for preservation.
The functional review focused on maintained execution, audit, packaging,
tests and the current paper. The [local-only decision](../work/reviewer-package-20261218/RIGHTS_AND_ACCESS.md)
still applies.
