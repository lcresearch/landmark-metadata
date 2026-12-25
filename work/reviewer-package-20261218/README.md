# Minimal private reviewer candidate

T12–T14 select the bytes needed to reproduce Table I and inspect the P2
deletion traces. Rights review remains open under T15. T16 keeps this
candidate local, with no reviewer access or R2 update.

The source directory contains the exporter, standalone verifier and the
candidate's own instructions. Raw observations and the resulting ZIP stay
outside Git. The current manuscript remains unchanged.

The [validation report](VALIDATION.md) and [machine-readable receipt](VALIDATION.json)
record the frozen source revision, local archive path and both recipient checks.
The [candidate checksum](CANDIDATE.sha256) identifies the 547,892-byte ZIP.

## Selection

| Included | Purpose |
|---|---|
| Ten original P2 collection streams | Preserve all ten configurations, including unsuccessful calls |
| Sixteen category lists inside those streams | Recompute list, score-rank, index and external-reference comparisons |
| Ten raw tensors inside the wrapper streams | Check recorded float32 words and equality by input |
| Two prescribed RGB inputs | Check the 18 input observations against exact bytes and formulas |
| External label list and two publisher cards | Inspect the stated display-order rule and background offset |
| Historical input inventory | Match recorded model/reference/input digests to the earlier pins |
| Four Python files and a manifest | Verify/extract the selection and reuse the existing calculations |

The streams also contain their device result records, input copies and
three deletion failures. Task deletion has no input observation. The selection
preserves every member exactly, including timestamps, AVD fingerprint and app
UIDs. It is not redacted or approved for redistribution.

The input inventory's old local paths and PRESENT statuses are historical.
Models, APKs, graph/buffer checks, build logs, E1/E2 replays and the segmentation
case are outside this candidate. The loaded model hash is a recorded identity.
The cards and label file do not independently reproduce the complete graph
bridge. See the [candidate instructions](BUNDLE_README.md) for these limits.

## Build from the sealed source

Use Python 3.11 or newer and Git in this checkout. Obtain the original
`focal-20261215.zip` using the existing private-backup restore instructions.
The exporter verifies its complete pinned digest and every selected object,
then compares each collection member with the separately indexed device copy.

Set `source_archive` to that file and `private_directory` to a new private
directory outside Git. The archive records the exact source revision in its
manifest. A checkout of `main` alone may lack the original PR commit after
a squash merge. The following commands retrieve the PR history if needed
and verify the recorded commit before building. They assume that `origin`
points to this GitHub repository.

```sh
set -eu
revision=4960a1f35b9fff4e2ad58e160e005818045ef7ed
if ! git cat-file -e "$revision^{commit}" 2>/dev/null
then
    git fetch --no-tags origin refs/pull/32/head
fi
git cat-file -e "$revision^{commit}"
python3 -B work/reviewer-package-20261218/build_bundle.py "$source_archive" \
    --revision "$revision" --output "$private_directory/table-i-candidate.zip" \
    > "$private_directory/build-receipt.json"
sums="$(pwd)/work/reviewer-package-20261218/CANDIDATE.sha256"
(cd "$private_directory" && sha256sum -c "$sums")
```

The ZIP order, file modes and archive timestamps are fixed. The included
collection streams retain their own original bytes. The exporter requires its
executing source to match the chosen revision. The reader does not require Git
or the full source archive.

## Check without the full archive

Copy only the ZIP, its trusted checksum and `verify_bundle.py` into a fresh
directory. The [embedded commands](BUNDLE_README.md#extract-and-verify)
use `candidate.zip` as the recipient's local name for `table-i-candidate.zip`.
The extraction command verifies the ZIP checksum before any destination write,
then checks the member set and per-file digests. The check command recomputes
eight successful pairs and inspects deletion's earlier and later failures.

## Recheck a historical candidate with the maintained reader

The pinned ZIP contains its original verifier and calculation modules. To
apply the [T29 and T35 checks](../../docs/T29_T36_REPAIRS.md) to the same
bytes, use the current checkout alongside the trusted extraction above.
Set `destination` to its absolute path and `private_directory` to a fresh
private output directory outside the checkout and the extraction.

```sh
set -eu
umask 077
python3 -I -S -B work/reviewer-package-20261218/verify_bundle.py check "$destination" \
    > "$private_directory/maintained.json"
python3 -I -S -B "$destination/code/verify_bundle.py" check "$destination" \
    > "$private_directory/historical.json"
cmp "$private_directory/historical.json" "$private_directory/maintained.json"
```

The first invocation reports `Using checkout calculation modules` on stderr.
The second uses the historical code. Keep both outputs outside the extraction
so the member inventory stays intact. Investigate any difference before use.

The output's `rank` section uses the same schema and serialization as the
existing score-order reader. Validation compares its SHA-256 with
`bda0ad281a3ebb379526aa83f73a25c0cd91abdd0ec4a3b11d0e05ea3de60381`.

Hash checks establish consistency relative to the supplied receipt. Without the
original archive, the candidate cannot authenticate its own origin or execution.
No new model execution is involved.
