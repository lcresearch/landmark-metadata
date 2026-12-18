# T12–T14 validation

18 December 2026 UTC · [Machine-readable receipt](VALIDATION.json) · [Candidate checksum](CANDIDATE.sha256)

**The local private candidate passes extraction, checksum and recomputation
checks.** It is 547,892 bytes, contains 23 ZIP members and expands to 6,072,912
payload bytes. The original source archive is 433,259,757 bytes. Both remain
outside Git.

The frozen exporter source revision is
`4960a1f35b9fff4e2ad58e160e005818045ef7ed`.
The resulting ZIP SHA-256 is
`b87a6d80052a8add51f357626a9ec8ce2c63e7da3a7e97f0b32f11e7b4ec8197`.
Its manifest SHA-256 is
`4f02165acb300ac181b164eb5bd170e10392d15caf8433de9787522beac20008`.

## Selection and provenance

The exporter verified the complete original focal archive against its recorded
digest, selected ten unmodified P2 collection streams and compared their
54 device members with the separately indexed copies. The two RGB inputs
and three reference bodies retain their original bytes. Code and the historical
identity inventory came from the frozen Git revision.

The manifest records each selected source path, length and SHA-256, along with
the current manuscript identity. It is a selection receipt, not a new device
execution record. Checking its source declarations independently requires the
original archive. The candidate preserves old timestamps, AVD identifiers and
the historical inventory's paths. No redaction or distribution review is claimed.

## Isolated recipient checks

The coordinator ran the copied verifier in a new directory with only the ZIP,
bootstrap verifier and test command file. Bubblewrap created new namespaces
and mounted the system Python runtime and that directory. The process could
not see `/workspace`, `/home`, the repository or the full focal archive.
Only the loopback network interface was present.

Python 3.13.5 ran with `-I -S -B`, excluding user paths, site initialization
and bytecode writes. The verifier checked the external ZIP digest before
creating the extraction directory. All 23 files extracted and all 22 manifest
checksum lines passed. The package then recomputed the observations using only
its own code and data.

A separate agent repeated extraction and readback in another fresh recipient
directory with the same isolation and supplied checksum. Both results were
byte-identical. These are two automated checks on the same host.

| Observation | Recomputed result |
|---|---|
| Collection configurations | 10 |
| Reached input observations | 18 |
| Returned category lists | 16 |
| Wrapper raw tensors | 10 |
| Successful paired comparisons | 8 |
| Deletion exceptions | Two wrapper getter failures and one Task initialization failure |
| Raw preservation | All ten wrapper tensors equal the original tensor for their input |
| Table I | All list, rank, index and reference counts reproduce |

Serializing the `rank` result with the established reader's JSON formatting
gives SHA-256
`bda0ad281a3ebb379526aa83f73a25c0cd91abdd0ec4a3b11d0e05ea3de60381`.
This equals the existing complete-archive score-order report. The complete
new readback JSON, including coverage and deletion traces, has SHA-256
`511451670c88f7f380a8ed916653641a6e022f2a25b1acecfca17314287808f0`.

## Rebuild and rejection checks

A second export from the same frozen revision produced a byte-identical ZIP
on CPython 3.12.14 with zlib 1.3.2. An attempted write over the existing candidate
failed and left its bytes unchanged. A same-length source file with the wrong
digest was rejected before any output was created.

All 358 repository tests passed, including 46 new synthetic tests. They cover
missing or extra data, corrupted hashes, duplicate ZIP/tar paths, links and path
traversal, unexpected tar extensions, existing destinations, malformed scores,
wrong identities, altered raw words and spurious deletion returns. Synthetic
tests contain no private raw observations.

The selection and code review found no blocking issue. It confirmed that the
copied readers' full-archive entry points are not called by the standalone
path. Models and APKs remain excluded, so reported model identities do not
constitute a new check of their bytes. The reference cards and strings support
inspection of the stated mapping rule; the complete graph bridge remains
outside this candidate.

## Reproduce the isolated check

The [build and reader instructions](README.md) also work without Bubblewrap.
The additional isolation below records the validation environment. It is not
required to use the Python reader.

Prepare an absent output directory inside a private recipient directory
containing only the ZIP and copied verifier. Run the commands below with the
receipt's `archive_sha256`.

```sh
bwrap --unshare-all --new-session --die-with-parent \
    --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
    --proc /proc --dev /dev --tmpfs /tmp \
    --bind "$recipient_directory" /work --chdir /work \
    --clearenv --setenv PATH /usr/bin:/bin \
    /usr/bin/python3 -I -S -B verify_bundle.py extract candidate.zip extracted \
    --sha256 "$archive_sha256"

bwrap --unshare-all --new-session --die-with-parent \
    --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
    --proc /proc --dev /dev --tmpfs /tmp \
    --bind "$recipient_directory" /work --chdir /work \
    --clearenv --setenv PATH /usr/bin:/bin \
    /usr/bin/python3 -I -S -B extracted/code/verify_bundle.py check extracted \
    > "$recipient_directory/recomputed.json"
```

No Android build or inference ran. T15 and T16 remain open for privacy,
redistribution and reviewer access, including any new R2 upload. The original
private backup remains unchanged. No candidate was published or shared with
reviewers, and human verification remains pending.
