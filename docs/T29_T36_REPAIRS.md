# T29–T36 repairs and rechecks

25 December 2026 UTC. Follow-up to [T28](T28_REPOSITORY_REVIEW.md) at
`dc53a1bb5d111ae9b3dffbeaaed201817849dbdc`. The changes affect maintained
readers, future runs and the handoff. The manuscript, historical producer
files, archived observations and Table I ZIP retain their previous bytes.

## Changes and failure tests

| Task | Maintained behavior | Regression or check |
|---|---|---|
| T29 | [Table I](../work/aist-review-20261215/crosscheck_streams.py) requires five distinct conditions, ten consumer/condition streams, two getter failures and one Task initialization failure. It checks exception classes, messages, ordered frames and the nested cause. | [Stream tests](../tests/test_aist_streams.py) and [candidate tests](../tests/test_reviewer_bundle.py) cover missing deletion, contradictory headers and reordered frames. |
| T30 | [P2](../work/review-fixes-20261021/verify_p2_records.py) and [E1/E2](../work/rebuild-20261215/invocations.py) check install, cleanup and instrumentation records and transcripts. Both staged collectors check completion before fetching evidence. | [P2 tests](../tests/test_p2_readback.py) and [invocation tests](../tests/test_collected_invocations.py) reject contradictory logs even on zero ADB exit. A completed harness may report a caught consumer exception. |
| T31 | The [December instructions](../work/rebuild-20261215/README.md#run-again-from-sources) separate producer and reader checkouts. The [runbook](../experiment/RUNBOOK.md) preserves the earlier P2 failure, writes a new report and explains P3 continuation. | Checked the historical execution tree and ran the maintained reader on the saved round. The current [H1–H7](../work/rebuild-20261215/ARTIFACT_HANDOFF.md) remain unsigned. The overview identifies returned label strings. |
| T32 | The [selector](../work/rebuild-20261215/bundle.py) checks canonical relative paths, uniqueness and digests before packaging. The [catalog](../archive/catalog.py) requires a regular, populated manifest. | [Selector tests](../tests/test_rebuild_bundle.py) reject aliases and absolute names. [Catalog tests](../tests/test_current_layout.py) cover failed verification and restore. The saved DeepLab selection had 278 files and excluded download transport files. |
| T33 | [Recovery](../experiment/run/resume_android_phase.py) checks original attempts before collecting. It retains complete failures, verifies copies, publishes by rename and stops on conflicting observations. [Stage logs](../experiment/run/stage.py) preserve each attempt's command and time window. | [Recovery tests](../tests/test_phase_recovery.py) interrupt 12 write boundaries, simulate a collector outliving a timed-out controller, and reject ambiguous records and overlapping stages. |
| T34 | [Generation](../experiment/run/generation_check.py) requires a successful process, explicit success and one reported, nonempty expected Java source. A missing digest leaves equality unknown. Builds recheck every condition and source digest. | [Producer tests](../tests/test_producer_guards.py) cover generator failures, empty or redirected files and incomplete or changed build inputs. The [adapter](../experiment/run/stage_guards.py) changes only staged Python copies. |
| T35 | Both Table I paths check Task order on validated float32 values. | Decimal scores 0.5 and 0.500000001 tie at word 1056964608. A real increase still fails. |
| T36 | Tests redirect only historical roots. Staging quotes paths and sorts extra JARs for both builds. | The full suite passed with two temporary roots. A staging path with a space and apostrophe worked for actual Java generation. |

## Verification

- Ran `python3 -B -m unittest discover -s tests -v` with the default temporary
  directory and with `TMPDIR` in a separate directory under `/workspace`.
  Both passed 405 tests at `b3d8887`. During independent agent review a
  synthetic retry exposed one more T33 gap. A retained row could pass
  after removal or alteration of its earlier copy record. Readback now
  verifies the command, hashes, source, destination and time bounds across
  continuations, including an intermediate recovery. The two additional
  regressions bring the suite to 407. The source checker verified 280 archived files.
- Checked the [local archive and four delivery digests](../work/rebuild-20261215/README.md#verify-the-private-backup).
  The [restored-copy readback](../work/rebuild-20261215/README.md#inspect-the-portable-copies)
  matched 27 frozen P2 files. All 436 P2 checks passed on 207 files. The
  16 E1/E2 invocations yielded 32 saved input observations, with 28 getter
  successes and four caught deletion failures. P3 and association checks passed.
- All four [comparison reports](CURRENT_MANUSCRIPT.json) reproduced their
  pinned digests. On the [local Table I candidate](../work/reviewer-package-20261218/README.md#recheck-a-historical-candidate-with-the-maintained-reader),
  the historical and maintained readers produced byte-identical JSON covering
  eight successful pairs and three deletion failures. Output SHA-256 was
  `511451670c88f7f380a8ed916653641a6e022f2a25b1acecfca17314287808f0`.
  The checkout uses its own calculation modules. The sealed ZIP retains its
  historical verifier.
- Used Python 3.11.16 and `tflite-support==0.4.4` for fresh generation.
  Ran staged E1 and P2 preparation on the pinned inputs. All nine model
  digests matched. For E2, invoked the staged generator directly on each
  of the four saved variants because no new E1 device phase was run.
  All 13 Java outputs matched their historical files byte for byte, SHA-256
  `60c1fb6022891cc2bd41b5bacdd2194361eb0ca40e37da2eddf6cba963279670`.

The transcript and exception checks target the recorded toolchain. Inspect
unrecognized output before accepting another version. Recovery tests used
synthetic collectors on Linux. A hard stop leaving a `RUNNING` stage or
ambiguous device evidence requires manual inspection. This review performed
no fresh APK builds, Android inference, human sign-off or evidence transfers.
