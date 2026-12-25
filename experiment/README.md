# Current focal experiment

Start with the [runbook](RUNBOOK.md). This is the maintained source path for
E1/E2, the paired Android P2 comparison and the six-reference P3 core. Use the
[December reconstruction](../work/rebuild-20261215/README.md) for the current
paper. The [November results](../work/focal-rerun-20261110/RESULTS.md) describe
an earlier run. Both collections predate the [T29–T36 changes](../docs/T29_T36_REPAIRS.md).

| Area | Responsibility |
|---|---|
| [inputs](inputs/README.md) | Recover the five pinned model conditions, two RGB inputs and six reference bodies outside Git |
| [run](run/) | Initialize, record environment, collect/resume stages, compare P3 and package evidence |
| [android](android/) | Selected E1/E2 harness, producer, build, collector and independent audits |
| [p2](p2/) | Paired wrapper/Task harnesses, producer, build, collection and normalization |
| [shared](shared/) | One identical subprocess/logging helper staged for both consumers |
| [model](model/) | Shared model parsing/mutation helpers and one code-generation helper |
| [toolchain](toolchain/) | Fixed SDK/JDK/Java prerequisite restore and dependency locks |
| [source-map.json](source-map.json) | Exact source-to-external-run mapping, 31 destinations from 26 distinct files |

`initialize.py` reads the input/reference pins, stages only the listed producers,
and calls the [Android adapter](../scripts/initialize_android_run.py). The
adapter retains its local-input provenance, functional-readiness and port guards.
Historical producers retain their bytes. The [staging adapter](run/stage_guards.py)
applies checked changes to external Python copies before recording their hashes.
It sorts extra JARs and connects [generation checks](run/generation_check.py)
and [ADB completion checks](run/adb_completion.py) to both paths. Generated Java
is untouched. Run the producers in their staged external layout so these checks
and the recorded path substitutions apply.

The previous initializer copied complete Hand/corpus and E1/E2 source suites.
It now stages no Hand campaign, E4/E5 checker, historical report writer or sealing
script. The identical generator and subprocess/logging helper are each stored once and
staged where each consumer needs them.

P2 evidence readback remains at
[verify_p2_records.py](../work/review-fixes-20261021/verify_p2_records.py).
Other saved-evidence readers and their trusted parser sources are described in
[support](../support/README.md); they are not extra steps of the focal experiment.

Source-copy tests cover the staged inventory, local imports, preserved producer
bytes, absent inputs and occupied destinations. Use a fresh external root for
each run. For a stopped E1/E2 stage follow the [recovery procedure](RUNBOOK.md#interrupted-e1-or-e2-collection)
to retain complete observations, including consumer failures.
