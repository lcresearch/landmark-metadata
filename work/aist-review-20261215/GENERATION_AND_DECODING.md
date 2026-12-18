# Which bytes and which decoder?

18 December 2026 · T06–T07 · [Paper sections II–III and V](manuscript/paper.tex) · [Claim ledger](../rebuild-20261215/CLAIM_EVIDENCE.md)

## T06 · The temporary copy and the file used for generation

The structural check (`S`) and the generator start with the same classifier
variant. The populator writes its own temporary file. The generator reads
the variant saved **before** population. The APK includes that saved variant.

1. [E1 preparation](../../experiment/android/prepare_e1.py#L22-L55)
   writes `model.tflite`, then extracts the variant's own `TFLITE_METADATA`
   buffer. [E2](../../experiment/android/prepare_e2.py#L21-L22) calls the
   same function. The harness calls `MetadataPopulator.with_model_buffer(data)`,
   `load_metadata_buffer(metadata_data)` and `populate()`. E1/E2 gate generation
   on success. [P2](../../experiment/p2/prepare.py#L12-L23) separately records
   metadata display, attempts population and invokes generation outside that
   status check. All observed attempts succeeded.
2. Support 0.4.4 [copies the buffer to a temporary file](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/metadata/python/metadata.py#L645-L683).
   Loading checks [tensor and metadata counts](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/metadata/python/metadata.py#L610-L642).
   Population checks [referenced filenames against packed and supplied files](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/metadata/python/metadata.py#L361-L399).
   The classifier has one output metadata entry and the named file exists
   even when only 999 lines remain. These checks establish neither the
   decoder's label count (`D`) nor the ordered mapping (`I`).
3. No caller forwards `get_model_buffer()`. The [generator subprocess](../../experiment/model/codegen_one.py#L7-L14)
   passes `model.read_bytes()` to `AndroidJavaGenerator.generate`. The
   [E1/E2](../../experiment/android/build_android.py#L26-L38) and
   [P2](../../experiment/p2/build.py#L19-L26) builds copy the variant to
   `assets/model.tflite`. The generated classifier loads output 0's first
   associated file at runtime (`ContractModel.java` lines 97–99).

| Saved run | Successful population checks | Wrapper generation commands | Matching APK assets |
|---|---:|---:|---:|
| E1 | 4 | 4 | 4 |
| E2 | 4 | 4 | 4 |
| P2 | 5 | 5 | 10 |

P2 packages each model twice, once for the wrapper and once for Task.
The 13 generation records cover five distinct model digests and one Java
digest. The comparison uses exact command paths, frozen scripts, saved files
and APK entries. We have no separate trace inside the native generator or
retained populator output. We make no byte-equality claim about that copy.

### Recompute the command and asset links

Use the [private restore instructions](../rebuild-20261215/README.md#verify-the-private-backup)
and the [full readback](../rebuild-20261215/README.md#inspect-the-portable-copies)
for the device checks. From the repository root, with `pack` set to the
directory of the restored ZIPs and Python 3.11 or newer, run

```sh
set -eu
out="$(mktemp -d)"
python3 -B work/aist-review-20261215/generation_inputs.py "$pack/focal-20261215.zip" > "$out/generation-inputs.json"
printf '%s  %s\n' 8050478ce9337e7662dfc3b796bc5450266856cb38f2d95d479fc13b0c3d319e "$out/generation-inputs.json" | sha256sum -c -
python3 -B -m unittest discover -s tests -p test_aist_generation_inputs.py -v
```

The [reader](generation_inputs.py) checks the [ZIP receipt](../rebuild-20261215/evidence-index.json),
frozen preparation, generation and build scripts, input pins, per-variant
rows in `static-results.json`, `logs/codegen.command.json`, `codegen-status.json`,
generated source, compiler arguments and model assets.

For all 13 wrapper compilations, the reader compares the full `javac` command.
It expects the phase's API-30 `android.jar` followed by the ten JAR paths in
`focal/round/P2/dependencies/resolved-lock.json` in wrapper order. Each
E1/E2 `build-results.json` dependency map must match those paths and recorded
SHA-256 values. This compares saved records. The focal ZIP lacks some of the
JARs needed to rehash every compiler input.

Separately, on 18 December we rehashed all ten JARs in the local build
workspace. Their digests matched the lock. Both local API-30 platform JARs
had SHA-256 `96ccfdc84d15fad4e22d76cbb8ef38b150a4b56327957067875ca7e18113a424`.
The ZIP reader does not require access to that workspace.

The [synthetic tests](../../tests/test_aist_generation_inputs.py) need no private
data. The December scripts in the ZIP are authoritative for execution.
Staged paths and an E1 provenance string differ from the repository templates. The archived Android and P2 copies of `codegen_one.py`
match the [repository script](../../experiment/model/codegen_one.py) at SHA-256
`e4a2ef490591691ec6518c2d957fe7511cc3b89562574497cdd8fa82c6c7252e`.
The local Support `metadata.py` matched the cited source at SHA-256
`3d3f151330bb23af8abf6ca366a2008606da94dfc9b66edb67ed4952cd25e067`.

## T07 · What links the segmentation case to #770?

[The March 2022 report](https://github.com/tensorflow/tflite-support/issues/770)
names `LiteModelDeeplabv31Metadata2`, shape `[1,257,257,21]`, 21 labels
and the failing getter. The [project member's reply](https://github.com/tensorflow/tflite-support/issues/770#issuecomment-1108777779)
advises against that Android Studio import and recommends Task Library.

The [example README](https://github.com/tensorflow/examples/blob/2cd83cb865498a4d5edda2d2bdbd827d21c272fd/lite/examples/image_segmentation/android/README.md#L8)
names DeepLabV3 `metadata/2`. Its [download script](https://github.com/tensorflow/examples/blob/2cd83cb865498a4d5edda2d2bdbd827d21c272fd/lite/examples/image_segmentation/android/app/download_models.gradle#L1-L9)
gives the URL recorded in `deep/model-download/attempt-1.json`. The
2,780,051-byte file acquired on 15 December 2026 has SHA-256
`9711334db2b01d5894feb8ed0f5cb3e97d125b8d229f8d8692f625801818f5ef`.
The recorded HTTP `Last-Modified` date is 14 October 2022, after the report.
This does not establish a change in content. The reporter's digest, exact
toolchain and input remain unknown. The reconstruction used an
[explicit local filename](../support770-reconstruction-20261111/prepare_generation.py#L40-L41),
so the generated class name cannot independently identify the historical bytes.

### Where the two getters fail

Both generated wrappers pass a label list and a postprocessed tensor to
Support 0.4.4. The [list constructor](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/TensorLabel.java#L74-L105)
selects the first axis of size greater than one, counting from zero.
At line 104 it calls the `Map` overload, which checks the label count against
the selected dimension at lines 86–88. Both failure stacks include
`TensorLabel.java:86` followed by `TensorLabel.java:104`.

| Wrapper input to the decoder | Labels | Axis 1 | Observed result |
|---|---:|---|---|
| EfficientNet original `[1,1000]` | 1,000 | 1,000 classes | Getter returned categories |
| EfficientNet deletion `[1,1000]` | 999 | 1,000 classes | Constructor rejected the shortened list |
| DeepLabV3 unchanged `[1,257,257,21]` | 21 | 257 spatial positions | Constructor rejected the list despite 21 classes on axis 3 |

In both failing traces the constructor throws before
[`getCategoryList()`](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/TensorLabel.java#L189-L215).
That method recomputes the axis, requires it to be final and checks the
label count against the flat score count. For the segmentation tensor,
axis 1 differs from final axis 3. We identified this later condition by
inspection. Neither getter reached it. We did not test a caller that
explicitly supplies an axis-to-label map.

### Verify the source and failure boundary

Use the [segmentation instructions](../rebuild-20261215/README.md#inspect-the-separate-segmentation-case)
alongside the focal readback. Check the following files in the restored copies.

- `focal/android/E1/variants/label_deletion/generated/src/main/java/org/example/contract/ContractModel.java`
  line 47 and `deep/project/app/build/generated/ml_source_out/debug/org/example/support770/ml/LiteModelDeeplabv31Metadata2.java`
  line 108 show the constructor followed by conversion. DEX disassembly of the
  deletion and segmentation wrapper APKs confirms this call order. The wrappers use `DequantizeOp`
  and DeepLab also uses `NormalizeOp`. These operations preserve shape.
- `deep/generation-freeze.json`, `deep/stages/agp-generation/command.json`
  and `deep/runtime-freeze.json` identify the model, Gradle 7.5.1 task
  `:app:generateDebugMlModelClass` and generated source. AGP 7.4.2 generated
  the class. The December run did not exercise the Android Studio GUI.
- `deep/executions/wrapper/partial-device/result.json` and the E1 deletion
  device records place both exceptions in `TensorLabel.<init>`. The
  DeepLab wrapper log timed out. The strict check still fails. The current
  reader reports `Incomplete collection: wrapper`, while the archived strict
  report records `FileNotFoundError`. The opt-in readback verifies the
  fallback bytes and retains `VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`.
  Task returned a pixel mask and 21 labels, a different output contract.
- For a bytecode check use Android Build Tools 35.0.0 and JDK 17 with the
  same `review` paths as the restore instructions. Set `dexdump` to the
  Build Tools executable and put `javap` on PATH. The Support API JAR
  has SHA-256 `15d59ab34528d75908306432715e522a278f781ba6f4802d6b41917a5838a59d`.

```sh
"$dexdump" -d "$review/focal-copy/focal/android/E1/variants/label_deletion/build/consumer.apk" > "$out/classifier.dex.txt"
"$dexdump" -d "$review/seg/deep/build/wrapper/consumer.apk" > "$out/segmentation.dex.txt"
jar="$review/seg/deep/runtime-dependencies/wrapper/classpaths/6/tensorflow-lite-support-api-0.4.4.jar"
javap -c -l -p -classpath "$jar" org.tensorflow.lite.support.label.TensorLabel \
  org.tensorflow.lite.support.common.ops.DequantizeOp \
  org.tensorflow.lite.support.common.ops.NormalizeOp > "$out/decoder.txt"
```

These are automated checks on stored records. Human H2 and H6 decisions
remain [pending](../rebuild-20261215/ARTIFACT_HANDOFF.md).
