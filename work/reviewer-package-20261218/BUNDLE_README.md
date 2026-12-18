# Private Table I reviewer candidate

This selection supports saved-byte checks of the separate December Android
classifier comparison. It contains ten original collection streams, with
16 decoded category lists, ten raw wrapper tensors and all deletion exceptions,
plus the two synthetic inputs, display reference and two publisher model cards.

Each collection is unchanged from the sealed focal archive. The manifest
records its original logical path and the identities of its device members.
The exporter compared those members with their separately indexed device
copies before making this selection.

## Extract and verify

Use Python 3.11 or newer. The scripts require only the standard library.
No Android SDK, emulator, network connection or complete source checkout is
needed after obtaining this candidate and its verifier.

Obtain the archive SHA-256 and verifier from the accompanying repository
receipt. From outside the extracted directory, run the commands below. Set
`archive_sha256` to the receipt value and `destination` to an absent directory.

```sh
python3 -I -B verify_bundle.py extract candidate.zip "$destination" --sha256 "$archive_sha256"
python3 -I -B "$destination/code/verify_bundle.py" check "$destination" > recomputed.json
```

The first command verifies the complete ZIP digest, member paths and hashes
before extraction. The second checks the extracted file inventory and checksums,
the original collection members, input bytes, reported model identities,
returned score words, indices, labels and failure stages.

The `rank` section of `recomputed.json` reproduces the existing score-rank
comparison. Each row identifies a condition and input and reports differences
by list position, stable descending score rank and class index. It also compares
each API separately with the display reference. The accompanying coverage and
deletion results explain the missing pair. Scores use the recorded float32
words. Task's raw tensor was not observed.

## Inspect the observations

The ten `data/wrapper/*.tar` and `data/task/*.tar` files are the original
binary collection streams. A standard tar reader can list or display their
members without running inference. Each contains `result.json`. Successful
calls include an `*-decoded.json` file for each input. The wrapper also includes
`*-output-0.f32` with 1,000 little-endian float32 words per input.

Wrapper deletion retains both inputs and raw outputs, followed by getter
exceptions and no decoded list. Task deletion retains its initialization
exception, nested cause and stack. It never reaches either input.

`data/reference.txt` includes the initial background entry. The comparison
removes that entry, mapping zero-based output position i to one-based line i+2.
The model cards provide the publisher's parent and background instructions.
The later catalog snapshot and unversioned reference URL retain their limits.

## Scope

The candidate verifies consistency of these selected records and reproduces
the table arithmetic. The loaded model digest is checked against the supplied
identity inventory. Models, APKs, graph comparisons, generated Java, build logs,
E1/E2 replays and the separate segmentation experiment are outside this selection.
It cannot independently establish packaged model bytes, the complete graph
bridge, compilation, authenticated execution or prediction accuracy.

`data/identities.json` is an unchanged historical input inventory. Its old
local paths and PRESENT statuses identify the earlier inventory. They do not
state that those files are included here or still available. The reader uses
the byte identities and source URLs.

The manifest links records to the original archive by path and checksum.
Checking that link without trusting the exporter requires the original archive.
A checksum verifies identity relative to a trusted receipt; the package does
not authenticate its own scientific provenance.

The original private archive remains intact. This is a local private candidate.
Human verification, privacy and redistribution review, reviewer delivery and
publication approval remain pending. Do not treat this candidate as an approved
public supplement. The selection and calculations performed no new inference.
