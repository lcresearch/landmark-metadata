# December reconstruction and portable evidence

Read [the results and limitations](CLAIM_EVIDENCE.md), [archive identities](evidence-index.json), [author checklist](ARTIFACT_HANDOFF.md), [validation](VALIDATION.md) and [workshop check](venue.md). The [15 December baseline](manuscript/paper.tex) accompanies the backup. For author review use the [current AIST manuscript](../aist-review-20261215/manuscript/paper.tex) and [candidate build instructions](../aist-review-20261215/README.md#rebuild-the-candidate). See the [verified private backup](BACKUP.md) for the later transfer. Author review and submission are pending.

The source for device execution is commit `88aed79cccfde6aa9e08ac695384ceca940b05b4`. The original machine was unavailable. No known backup of the November packages could be identified. We made new observations on 15 December 2026 UTC with prior results known. The two earlier archive receipts identify unavailable material. They cannot be used to regenerate timestamps, historical executions, traces or signatures. The December receipts describe new bytes.

## Verify the private backup

The single download `landmark-evidence-20261215.zip` is 489,321,023 bytes.
It contains the four files below and a copy of [DELIVERY.sha256](DELIVERY.sha256).
The separate [ARCHIVE.sha256](ARCHIVE.sha256) identifies the entire ZIP.
Check a fresh download against these two files from a trusted checkout.
An integrity result from the original workspace cannot verify a remote copy.

| File | Bytes | Purpose |
|---|---:|---|
| `focal-20261215.zip` | 433,259,757 | E1, E2, P2, P3 and the first P2 audit |
| `deep-20261215.zip` | 54,495,750 | Separate segmentation case, including the collection exception |
| `readback-20261215.zip` | 1,419,205 | Review outputs, author checklist and source snapshot at `ca277d40592095cedc1acfea0d6a3aa7d674b11a` |
| `paper-20261215.pdf` | 145,389 | Four-page baseline from 15 December |

Run from the repository root on a machine with GNU coreutils and unzip.
Point `download` at the directory holding the combined ZIP.

```sh
set -eu
here="$PWD/work/rebuild-20261215"
download=/path/to/private/download
pack="$(mktemp -d)"
(cd "$download" && sha256sum --check --strict "$here/ARCHIVE.sha256")
unzip -q "$download/landmark-evidence-20261215.zip" -d "$pack"
cmp "$here/DELIVERY.sha256" "$pack/DELIVERY.sha256"
(cd "$pack" && sha256sum --check --strict "$here/DELIVERY.sha256")
```

For four separate downloads use just the final command with their directory as
`pack`. It must check all four files. The smaller E1 checkpoint duplicates a
subset of the focal data. It is optional and excluded from the combined download.
The original local seals and machine environment remain separate. This selection
contains APKs, models, traces and working paths. Keep it private pending a
separate access and redistribution review. No keys, access URLs or account IDs
belong in the public repository.

## Inspect the portable copies

Use a checkout of the revision containing this guide for readback. Set `run_python` to the absolute Python interpreter path described below. Place the external files outside the checkout. The focal ZIP includes the E1 data, so the smaller E1 checkpoint and the initial input ZIP are optional. The separate DeepLab ZIP has a distinct protocol. The ZIPs use a content-addressed layout. Read `index.json` for relative paths and SHA-256 digests. Use the committed receipt from a trusted checkout when restoring. Each destination must be absent.

```sh
set -eu
here="$PWD/work/rebuild-20261215"
pack="${pack:-/path/to/downloads}"
review="$(mktemp -d)"
recorded=/workspace/run-20261215T0544Z
python3 -B "$here/bundle.py" restore "$review/focal-copy" "$pack/focal-20261215.zip" \
  --sha256 d33dd95e6e62925378009885a65c2d7b8662fde16a1522c08bbd77f8216aa327
# Use the experiment's Python 3.11 environment for flatbuffer reads.
"$run_python" -B "$here/readback.py" "$review/focal-copy" "$review/recheck" \
  --recorded-root "$recorded"
```

The restored copy needs no device. `run_python` denotes a Python 3.11.16 environment with the [pinned packages](../../experiment/RUNBOOK.md), including tflite-support 0.4.4, NumPy 1.26.4 and FlatBuffers 25.12.19. To test the isolated E1 checkpoint using Python 3.11+ and the standard library alone, run the following from the same shell with the paths above set.

```sh
python3 -B "$here/bundle.py" restore "$review/early" "$pack/e1-20261215.zip" \
  --sha256 a32bf580e20f4a26dbfd296d1a968b1efc6368162fb39c9a18b082ccf78d0e0e
python3 -B "$here/associations.py" "$review/early" "$review/early.json" --e1-only
```

The complete focal check redirects two digest-pinned Android audit programs to the restored files and fresh output directory. It emits the exact path changes as patches, checks the original install arguments, verifies the P2 build freeze, reads P2 with the relocated models, reconstructs the P3 reference, and joins 1,000 positions per successful getter to both the resource and the raw words. P3 uses a later publisher card and an unversioned list with pinned bytes. Its display-order comparison is narrower than a stable class-ID reference. The E1-only check uses the saved position table without recomputing P3.

The [review repairs](REVIEW_FIXES.md) add E1/E2 invocation/collection checks
before those outcome readers, per-invocation P2 chronology and tar consistency,
and numeric-score agreement with the recorded/raw float32 words. The E1-only
association command remains a partial check; use the complete focal command
for the command and collection chain. Reports from this later reader revision
are recorded separately from the original sealed readback ZIP.

### Recheck P2 only

From the current checkout root, after restoring the focal ZIP above, run the
[maintained reader](../review-fixes-20261021/verify_p2_records.py) with
Python 3.11+ and the standard library. The explicit model directory selects
the restored copies even if the original absolute paths still exist.
This check can also run independently of the full Python environment.
Choose a new report path on every invocation.

```sh
python3 -B work/review-fixes-20261021/verify_p2_records.py \
  --round-root "$review/focal-copy/focal/round" \
  --models "$review/focal-copy/inputs/models" \
  --output "$review/p2-current.json"
```

Keep `focal/readback/p2.json` inside the restored tree unchanged. The
[original coverage failure](CLAIM_EVIDENCE.md#acquisition-and-review-exceptions)
came from a reader expecting a separate launcher. The maintained reader checks
the shared launcher's identity and timing. T30 also requires install success,
clearance of old device evidence and completion of instrumentation for every
configuration. Check the evidence, coverage and historical-outcome sections
separately. The caught deletion failures are expected consumer observations.

### Inspect the separate segmentation case

Use the same checkout and shell variables. Retain the strict failure in `deep/validation/strict.json` together with the controller summary. Run the supplementary check explicitly.

```sh
python3 -B "$here/bundle.py" restore "$review/seg" "$pack/deep-20261215.zip" \
  --sha256 920f7b8c07eaeeb376ca8d7d3dc4eb3ae01d38a0a18b0a97aca9b705a106d2c8
python3 -B work/support770-reconstruction-20261111/verify_results.py \
  --root "$review/seg/deep" --recorded-root "$recorded/deep" \
  --review-logcat-recovery --output "$review/seg-review.json"
```

Read the status inside the report. For this delivery it is
`VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`. A zero exit in this mode
indicates successful cross-checks of the saved device files. The controller's
wrapper collection still failed during logcat retrieval after instrumentation.
The reader checks the stage, command, exit evidence, recovery stream and
extracted files in addition to the device observations. The default mode
continues to fail on this package. Neither check runs the model.

## Run again from sources

For a new run with current guards start at the
[maintained runbook](../../experiment/RUNBOOK.md). The following optional
route selects the **December device sources** with today's P2 checks. Both
routes produce new observations. Neither recovers the lost historical runs.

### Select the December sources

Start at the root of a clean maintained checkout of this guide. It serves
as the reader worktree. Use an external temporary directory for a second,
detached execution worktree. PR #25 was squash-merged, so a clone of main
may lack its exact pre-merge commit. The fetch below assumes `origin` points
to the project. Stop if the commit or tree checks fail.

```sh
set -eu
umask 077
reader_root="$(pwd -P)"
execution_revision=88aed79cccfde6aa9e08ac695384ceca940b05b4
merged_revision=44a5f49423a171e2c2d24e9bd5fd08a56386bfd0
execution_tree=37ef0ea40e9616d55f7af0f2ae16cad6ebecc92f
if ! git cat-file -e "$execution_revision^{commit}" 2>/dev/null
then
    git fetch --no-tags origin refs/pull/25/head
fi
test "$(git rev-parse "$execution_revision^{tree}")" = "$execution_tree"
test "$(git rev-parse "$merged_revision^{tree}")" = "$execution_tree"
december_sources="$(mktemp -d)/execution"
git worktree add --detach "$december_sources" "$execution_revision"
test "$(git -C "$december_sources" rev-parse HEAD)" = "$execution_revision"
git -C "$december_sources" diff --quiet HEAD --
(cd "$december_sources" && sha256sum --check --strict <<'PINS'
e594d17957cf25e356b95701704e99405dedeb5d9c4e144eb71205cb9cc27bf8  experiment/RUNBOOK.md
13d4fece15c8defc4977d4b95be799f7ab8ed8d6cb0571594af330f78c5dfca9  work/review-fixes-20261021/verify_p2_records.py
PINS
)
```

Stay in `reader_root` with `december_sources` set. Keep both worktrees
available through readback. Use the [input tools](../../experiment/inputs/README.md)
with the [versioned original](CLAIM_EVIDENCE.md#acquisition-and-review-exceptions)
and follow the [current runbook](../../experiment/RUNBOOK.md#select-sources-and-paths)
in this shell. It prints the reader revision and SHA-256 values and uses
the historical initializer, staged producers and execution driver. These
producers lack the later generation, collection and retry guards. Record
any differences from the saved commands. Use fresh absolute directories
and preserve failed acquisitions.

The old runbook in the second worktree calls its own `p2-readback`. In
the shared-launcher layout that reader exits 1 and `set -e` can stop the
shell before P3. Preserve the old failure. For an interrupted, unsealed run
follow the [P2 and P3 continuation](../../experiment/RUNBOOK.md#read-back-p2-and-analyze-p3)
with a new stage and output. The saved December run had already completed
P3 separately. For a portable copy use [P2 only](#recheck-p2-only) or
the full readback above without running the device.

### December execution history

The first I06 request returned HTTP 503. A second acquisition into `refs2`
matched all six pins. The offline P3 step and P2 builds ran early while
preparing the device. The P2 execution freeze preceded classifier
instrumentation. The same AVD ran E1 and E2 primary and replay phases
followed by P2, with the E1/E2 app removed before P2. Each E1/E2 condition
ran once per phase using `resume_android_phase.py` from the start. Its
per-condition attempt directories and copied analysis views represent
the same observations. Check `focal/stages/*/command.json`, per-APK logs
and pre-execution source records for exact commands and UTC times.

For the separate reported case use [the bounded generation and runtime procedure](../support770-reconstruction-20261111/README.md) and [protocol](../support770-reconstruction-20261111/PROTOCOL.md) at the execution revision. Replace the historical previous-root argument with this fresh focal directory. Run only after stopping the owned focal emulator. We staged the AGP generation and APKs in advance, used an external Java trust store with the environment's CA certificates, and required functional readiness before instrumentation. Exactly one generator invocation used Gradle 7.5.1 with AGP 7.4.2. Inspect `deep/stages` for commands and logs. Texts copied into the source snapshots, including previous results and run-time estimates, describe their original dates.

## Packaging and access

Creation modes are `bundle.py E1 RUN_ROOT OUT.zip`, `bundle.py focal RUN_ROOT OUT.zip` and `bundle.py deep RUN_ROOT OUT.zip`. This reconstruction uses sibling directories `inputs`, `refs2`, `sourcecheck`, `focal` and `deep`. The selection is specific to this layout. Use a new destination outside the run and source trees. Seal the local DeepLab archive first. Its selected manifest pins all original selected members, including the omitted Gradle transport record with a signed redirect. The portable ZIP index is authoritative for the distributed subset. Check the SHA-256 of every separate download against the receipt.

The smaller selections omit installed SDKs, system images, emulator state, signing keys and build caches. Final classifier APKs, generated code, device observations, input bytes, and the initial failed P2 review are retained outside Git. Re-evaluation outputs can differ in timestamps and absolute paths. Compare their observations and recorded input identities. A locally verified copy does not assure continued storage. Keep an access-controlled second copy, recheck it at the destination, and review licensing, identifying data and access settings before any reviewer deposit. No repository release includes these files.

The repaired selector applies credential and installation exclusions uniformly
to E1, focal and DeepLab selections. The previously sealed DeepLab selection
still contains 21 build-intermediate/cache files; preserve that old package and
its digest. Filename exclusions do not establish absence of arbitrary secrets.
