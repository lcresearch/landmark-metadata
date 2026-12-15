# Review repairs and saved-evidence audit — 15 December 2026

The user approved repairing the five findings, adding negative regressions,
reviewing saved evidence, updating the records, then squash-integrating #25
and #26 in order. Repairs extend the readers and packaging rules after execution.
They do not change the generated interfaces, harnesses, models or sealed records.
The audit used a fresh external directory,
`/workspace/review-fixes-20261215T103304Z`, and the previously restored
`focal-copy` and `deep-copy` under `/workspace/run-20261215T0544Z`.

## Findings and repairs

| Finding | Repair and rejection coverage |
|---|---|
| E1/E2 summaries could pass despite a failed instrumentation command or empty collection stream | `invocations.py` now runs before the outcome readers. It binds install, instrumentation and collection arguments to the selected APK, variant, consumer and device; checks completion, timestamp order and the enclosing execution window; and compares every tar member with the extracted device file. Tests reject failed/wrong/missing commands, timeouts, incomplete instrumentation, malformed or empty tar, differing bytes, extra files, unsafe paths, duplicate members and links. |
| P2's enclosing stages did not constrain individual invocations | The maintained P2 reader now requires each install/instrument/collect start to follow the input freeze and, for the shared launcher, lie in the recorded P2 stage. Collection identity, successful transport and exact tar/device correspondence are checked too. Tests cover pre-freeze, out-of-window and timezone-free timestamps, wrong/failed collection and retained device results with an invalid stream. |
| Packaging omitted `.keystore` but could retain other credentials | All three selection modes share exclusions for environment files, signing/private-key suffixes, SSH/ADB credentials and installed environment/cache directories. Tests insert representative sensitive names into each selection while requiring the final APK, source and result to remain selected. Filename rules are not a general secret scanner. |
| Association review ignored numeric `score` when its bit field matched | Every finite numeric score must round to exactly the raw float32 word and the recorded bit field. Integer identity fields reject booleans. Negative tests retain the bits while changing the score, omit scores, and exercise nonfinite/overflow values and negative zero. |
| Normal #770 collection could pass with failed Task logcat | Normal and fallback paths both require the exact logcat command in the invocation chronology. Normal collection requires successful, non-timeout transport. The opt-in fallback still requires its disclosed timeout and stop/partial-collection records. Tests reject failed, timed-out, wrong, stale or missing Task logcat without upgrading the wrapper's incomplete collection. |

## Observed audit outcome

| Check | Result |
|---|---|
| Full source/regression suite | 265 tests pass, up from 250; source checks pass with the existing historical warnings |
| E1/E2 command and collection links | All 16 condition/phase records pass; 32 input observations are repeated observations within those records |
| E1/E2 preservation and outcome readers | PASS; 28 returned category lists and four caught deletion-getter failures after inference |
| Association comparison | Every reported score maps to its raw float32 word; rotation changes 999 displayed names and restoration restores the original association |
| Same-Android P2 | All 396 checks pass; ten configurations, 18 inputs, 16 decoded lists, ten wrapper tensors and eight successful paired comparisons |
| P3 core | Recomputed from the same six pinned bodies; display-order comparison only, stable class IDs remain ABSTAIN |
| #770 strict mode | FAIL, exit 1: `Incomplete collection: wrapper` |
| #770 supplementary mode | 135 checks pass; status remains `VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`, exit 0; wrapper getter FAIL and Task mask success remain distinct from collection status |
| Original restored evidence | All 2,119 files retain both their SHA-256 and modification time |
| Existing package filename scan | No selected credential-name matches. The old segmentation package contains 21 build-intermediate/cache files which the repaired selector would now omit. Its original bytes and receipt remain unchanged. |

The earlier 356-check P2 and 132-check supplementary reports remain retained.
Higher counts reflect additional checks on the same observations, not additional
experiments. The source files used for this review and their digests are captured
in the audit addendum. The [receipt](review-receipt.json) identifies its verified
private copy separately from the original evidence package.

Tests used Python 3.12.14. The focal readers used Python 3.11.16 with
tflite-support 0.4.4, NumPy 1.26.4 and FlatBuffers 25.12.19. Commands, stdout,
stderr, source freeze and before/after inventories are outside Git in the
addendum. The same source check and 236 tests also passed on the unchanged
PR #25 head `88aed79cccfde6aa9e08ac695384ceca940b05b4`.

This is a saved-byte consistency review, not new generation, compilation,
emulator use, inference, authenticated historical provenance or human audit.
Per-condition focal commands record start times only; the enclosing stage
bounds those starts but does not establish individual completion timestamps.
Human verification and reviewer delivery remain pending. The manuscript's
scientific claims and original evidence/transfer digests are unchanged.
