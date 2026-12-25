# Current focal runbook

Use this guide from the **maintained checkout** for a new execution. For
saved evidence only, use the [December readback](../work/rebuild-20261215/README.md#inspect-the-portable-copies).
The [December source option](../work/rebuild-20261215/README.md#run-again-from-sources)
sets a second worktree for the older producers. In either case, keep the
current checkout open for P2 verification. Record both revisions. The commands
below describe a prospective run. The preserved Android observations predate
the current collection and generation checks.

## Select sources and paths

Use a Linux x86_64 host with network access, Python 3.11+ and port 5554 free.
The software emulator uses `-accel off`. Read the [protocol](run/PROTOCOL.md)
and [toolchain lock](toolchain/android-prerequisites.lock.json). Prepare the
five model conditions, two RGB inputs and six references with the
[input tools](inputs/README.md). Set the three paths below to absolute paths
outside both checkouts. Choose an absent run directory. Keep colons and line
breaks out of the run path. For the historical producer also avoid apostrophes
and backslashes because that version substitutes paths into Python literals.

Start in a clean shell at the maintained repository root. For a current run,
leave `december_sources` unset. For the historical source option keep its
verified value in this shell. Set `run_root`, `input_root` and `reference_root`
to the same paths when resuming a stopped run.

```sh
set -eu
umask 077
reader_root="$(pwd -P)"
repo_root="${december_sources:-$reader_root}"
run_root=/path/outside/repository/new-focal-run
input_root=/path/outside/repository/new-inputs
reference_root=/path/outside/repository/new-references
driver="$repo_root/experiment/run"
reader=work/review-fixes-20261021/verify_p2_records.py
git -C "$repo_root" rev-parse HEAD
git -C "$repo_root" diff --quiet HEAD --
git -C "$reader_root" rev-parse HEAD
git -C "$reader_root" diff --quiet HEAD --
git -C "$reader_root" ls-files --error-unmatch "$reader" \
  experiment/run/adb_completion.py support/collected_evidence.py
sha256sum "$reader_root/$reader" "$reader_root/experiment/run/adb_completion.py" \
  "$reader_root/support/collected_evidence.py"
run_python="$run_root/hand/.venv/bin/python"
android_scripts="$run_root/android/scripts"
p2_scripts="$run_root/round/P2/scripts"
stage() {
  stage_label="$1"
  shift
  python3 -B "$driver/stage.py" --root "$run_root" --label "$stage_label" -- "$@"
}
```

Preserve the printed identities with the run. For a stopped run recheck those
identities, retain the existing logs and follow the relevant continuation
instructions below. Run initialization only once.

## Fresh collection

Read each stage's logs and stop on a failed prerequisite. Before compiling,
verify generation for every condition. Check the generator process status,
`codegen-status.json` success and a nonempty expected `ContractModel.java`.
Two missing sources cannot establish equality. The maintained staging
guards enforce these conditions. The historical producer lacks those guards.

```sh
python3 -B "$driver/initialize.py" --root "$run_root" \
  --inputs "$input_root" --references "$reference_root"
stage python-bootstrap python3 "$driver/bootstrap_python.py" --root "$run_root"
stage record-environment python3 "$driver/record_environment.py" --root "$run_root"
stage android-prerequisites python3 \
  "$repo_root/experiment/toolchain/restore_prerequisites.py" \
  --root "$run_root/android" --hand "$run_root/hand" --repo "$repo_root"
stage android-prerequisite-recheck python3 \
  "$repo_root/experiment/toolchain/restore_prerequisites.py" \
  --root "$run_root/android" --hand "$run_root/hand" --repo "$repo_root" --verify-cache
stage e1-prepare "$run_python" "$android_scripts/prepare_e1.py"
stage e1-build "$run_python" "$android_scripts/build_android.py" --experiment E1
stage android-boot python3 "$android_scripts/start_emulator.py"
stage e1-primary python3 "$driver/resume_android_phase.py" --root "$run_root" --experiment E1 --run primary
stage e1-replay python3 "$driver/resume_android_phase.py" --root "$run_root" --experiment E1 --run replay
stage e1-summary "$run_python" "$android_scripts/summarize_android.py" --experiment E1
stage e2-prepare "$run_python" "$android_scripts/prepare_e2.py"
stage e2-build "$run_python" "$android_scripts/build_android.py" --experiment E2
stage e2-primary python3 "$driver/resume_android_phase.py" --root "$run_root" --experiment E2 --run primary
stage e2-replay python3 "$driver/resume_android_phase.py" --root "$run_root" --experiment E2 --run replay
stage e2-summary "$run_python" "$android_scripts/summarize_android.py" --experiment E2
stage android-audit "$run_python" "$android_scripts/audit_android_results.py"
stage p2-fetch python3 "$p2_scripts/fetch_dependencies.py"
stage p2-dependency-pins python3 "$driver/verify_p2_dependencies.py" --root "$run_root"
stage p2-prepare "$run_python" "$p2_scripts/prepare.py"
stage p2-build "$run_python" "$p2_scripts/build.py"
stage p2-versions "$run_python" "$p2_scripts/capture_versions.py"
stage p2-freeze "$run_python" "$p2_scripts/freeze_execution_inputs.py"
```

Inspect all ten P2 build records for successful compilation and packaging.
The historical builder can exit zero while recording failed configurations.
Reuse the E1/E2 AVD. Uninstall only this run's E1/E2 test package before P2.
P2 signs the same package name with its own disposable key, so an in-place
update would conflict.
Preserve the uninstall command and result.

```sh
run_adb="$run_root/android/sdk/platform-tools/adb"
stage p2-remove-e1-app "$run_adb" -s emulator-5554 uninstall org.example.contract.consumer
stage p2-readiness python3 "$android_scripts/check_android_ready.py" \
  --adb "$run_adb" --serial emulator-5554 \
  --evidence "$run_root/round/P2/prerequisites/functional-readiness.json" --timeout 90
stage p2-primary "$run_python" "$p2_scripts/run.py"
stage p2-analysis "$run_python" "$p2_scripts/analyze.py"
stage p2-normalize "$run_python" "$p2_scripts/normalize_results.py"
```

## Read back P2 and analyze P3

Run these stages once for a new collection. Use the reader in `reader_root`
even for the older device code. T30 checks install confirmation, clearance
of the previous device files and instrumentation completion alongside the
recorded commands and collection. A zero ADB exit alone cannot certify those
steps. A completed harness can still report a caught consumer exception.

If the **old** `p2-readback` stopped an earlier script, retain its stage and
`readback/p2.json`. Inspect the failure. The known shared-launcher mismatch
lists only `scripts/start_emulator.py` missing from P2 coverage. The verified
launcher is under `android/scripts`. Investigate any other discrepancy. For a
stopped, unsealed run restore the shell settings above, skip collection and
start below with a fresh stage and report. If the shell exited under `set -e`,
P3 may still be pending. Run the P3 line only when both `stages/p3-core` and
`p3-core` are absent. If either already exists, inspect the saved attempt.
For a sealed run [read the restored files separately](../work/rebuild-20261215/README.md#inspect-the-portable-copies).

```sh
stage p2-readback-current python3 -B "$reader_root/$reader" \
  --round-root "$run_root/round" --models "$input_root/models" \
  --output "$run_root/readback/p2-current.json"
```

```sh
stage p3-core "$run_python" "$driver/analyze_p3_core.py" \
  --inputs "$input_root" --references "$reference_root" --output "$run_root/p3-core"
```

Inspect each audit report. Stop only the emulator owned by this run after
collection and preserve that command. Once all stages finish, invoke the
archive helper directly.

```sh
python3 "$driver/package_evidence.py" --root "$run_root" \
  --inputs "$input_root" --references "$reference_root" \
  --archive /path/outside/repository/new-focal-evidence.tar.gz
```

Use `stages/*/command.json`, per-build and per-execution logs and
`commands-executed.sh` to recover timing and command arguments. The December
run prepared P2 and ran P3 early. Device instrumentation was serial.

## Interrupted E1 or E2 collection

Only the maintained driver supports the following retry procedure. Confirm the
previous collector and its children have stopped. Inspect the stage record and
resolve the interruption first. A terminal failed or timed-out attempt must
retain its command, start and end times and failure status. Stop and inspect
any `RUNNING`, missing, conflicting or ambiguous records. Keep a completed
consumer failure as an observation.

For example, after a failed `e1-primary` in an unsealed run, reuse the exact
command and working directory with a fresh stage name.

```sh
test "$repo_root" = "$reader_root"
stage e1-primary-attempt2 python3 "$driver/resume_android_phase.py" \
  --root "$run_root" --experiment E1 --run primary
```

If another recovery is necessary use `e1-primary-attempt3`, then sequential
numbers. Apply the same convention to `e1-replay`, `e2-primary` and `e2-replay`
with each phase's original command. The driver examines existing attempts
before collecting missing conditions. Preserve the attempt directories,
analysis views and provenance together. Resume at the next unexecuted stage
after successful recovery. Do not transplant these retries into a run started
by the December driver.
