# T39 · Check the classifier without an Android device

This public route reproduces **the first three rows of Table II** and the
graph and Java source comparisons. It also exercises the real Support
decoder on synthetic scores. It uses the publisher's model and label file.
There is no need for private records, an Android SDK or an emulator.

**Scope.** The JVM calls the library directly. It neither compiles nor runs
the generated wrapper. Only the Android observations establish when each
API failed, the actual score order, and what each API returned. Those
records remain private. For the two file checks alone, use
[Python without third-party dependencies](PACKAGE_CHECKS.md#reproduce-with-public-inputs).

## Run the public checks

Use Linux x86_64 with glibc, CPython 3.11 with venv and
a pip that supports manylinux_2_27 wheels, and JDK 17 with both `java`
and `javac` on PATH. Run from the repository root. Choose a scratch
directory outside Git. The commands below use the system temporary directory.
Allow network access for PyPI, Google Storage and Maven Central. Stop on
a version or hash mismatch. Keep the output outside the checkout.

```sh
set -eu
out="$(mktemp -d)"
src=work/aist-review-20261215
python3.11 -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" - <<'PY' > "$out/wheels.txt"
import json
from pathlib import Path

for wheel in json.loads(Path("docs/reproduction/toolchain.json").read_bytes())["python_wheels"]:
    name, version = wheel["filename"].split("-")[:2]
    print(f"{name}=={version} --hash=sha256:{wheel['local']['expected_sha256']}")
PY
"$py" -m pip install --no-cache-dir --only-binary=:all: --no-deps --no-compile --require-hashes -r "$out/wheels.txt"
"$py" -m pip check
"$py" -B "$src/public_host.py" "$out/check"
printf '%s  %s\n' 5cdc05aafbf173fcf8101b9a8a43828582619fcef91662f1d379fec12c0a4dc7 "$out/check/report.json" | sha256sum -c -
cat "$out/check/report.json"
```

The [driver](public_host.py) checks all eleven [wheel versions](../../experiment/toolchain/requirements.lock).
The installation above verifies their [SHA-256 pins](../../docs/reproduction/toolchain.json).
The driver checks both [AAR and classes.jar digests](../../experiment/toolchain/android-prerequisites.lock.json)
for Lite API 2.13.0 and Support API 0.4.4. It refuses to reuse an output
directory and writes the report only after all checks succeed. To rerun,
select another output directory and keep the installed environment.

## What to inspect

1. **Identity and preservation.** The [reconstructor](../../experiment/inputs/recover_inputs.py)
   checks each model and associated file against the [input inventory](../../docs/reproduction/inputs.json).
   The [file checks](package_checks.py) compare the full package with the
   original and the ordered strings with the external list after dropping
   background. This uses the [specified reference](EVIDENCE.md#public-check-of-the-reference-arithmetic).
   The [catalog and graph comparison](REVIEW_20261216.md#h4--where-the-label-order-comes-from)
   separately supports the choice of this reference.
2. **Structural acceptance.** For each saved variant the driver compares
   its canonical graph digest, every non-metadata buffer, metadata digest
   and output shape. It calls Support 0.4.4's `MetadataPopulator` with the
   variant's bytes and embedded metadata, then calls `populate()`.
3. **Generation.** Each [generator process](../../experiment/model/codegen_one.py)
   receives the saved variant. Check the output under
   `$out/check/original/generated/src/main/java/org/example/contract/ContractModel.java`.
   Lines 46–58 connect the getter and its probability buffer to output 0.
   Lines 93–99 load the output's first associated file. The five sources
   must match the [December Java pin](../rebuild-20261215/evidence-index.json).
4. **Isolated decoding.** [PublicDecoder.java](PublicDecoder.java) reads
   the only ZIP member with `FileUtil.loadLabels`. It creates a float32
   tensor of shape [1,1000] with values i/1024, setting entry 6 equal to
   entry 5 to include a tie. It calls the `TensorLabel` list constructor
   and, if reached, `getCategoryList()`. It checks every category's
   label, score bits, position and index field (−1). It compares labels
   against the separately downloaded list. This bypasses the generated
   preprocessing, inference and postprocessing. The synthetic scores are
   independent of the classifier.

## Results on 25 December 2026 UTC

A fresh virtual environment used glibc 2.41, CPython 3.11.16, pip 24.0,
Support 0.4.4 and
Temurin 17.0.12+7 with `javac --release 8`. Two fresh output directories
gave the same report hash shown above. All five packages passed population,
had shape [1,1000] and matched all 165 non-metadata buffers.

| Package | File equals original | Packaged order vs. reference | Labels loaded on JVM | Isolated JVM result | Returned names differing from reference |
|---|---|---|---:|---|---:|
| Original | Yes | Match | 1,000 | Returned | 0 |
| Description | No | Match | 1,000 | Returned | 0 |
| Deletion | No | Last missing | 999 | Constructor exception | No list |
| Rotation | No | 999 differ | 1,000 | Returned | 999 |
| Restoration | No | Match | 1,000 | Returned | 0 |

The constructor threw `IllegalArgumentException` with message
`Label number 999 mismatch the shape on axis 1`. The probe treats any
other exception or stage as an error. The aggregate digests are

- Canonical graph for all five packages — `73e57df01115600419abb72de4b2c3257200e12eb205d335bcbfc203a589bee8`
- Each generated Java source (9,161 bytes) — `60c1fb6022891cc2bd41b5bacdd2194361eb0ca40e37da2eddf6cba963279670`

For offline tests with artificial data, see the [rank and shared edit examples](SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
and [host check regressions](../../tests/test_aist_public_host.py).
The separate [fixed baseline analysis](FIXED_BASELINE.md) requires the
original device records.
