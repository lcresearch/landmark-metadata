# Private backup verified on 15 December 2026 UTC

The December portable selection is backed up in Cloudflare R2 Standard.
Authorized maintainers can open the R2 dashboard, select the private bucket
`landmark-metadata-evidence` and open the `2026-12-15/` prefix.
Download both objects to a new directory outside Git.

| Object | Bytes | Trusted checksum reference |
|---|---:|---|
| `landmark-evidence-20261215.zip` | 489,321,023 | [ARCHIVE.sha256](ARCHIVE.sha256) |
| `ARCHIVE.sha256` | 97 | Compare with the committed file at `211a10aee476b16592f20e069d03751e4d1d1d6e` |

Use the [verification and restoration commands](README.md#verify-the-private-backup)
from a trusted checkout. The archive contains the two portable evidence selections,
review reports with the earlier source snapshot, and the rendered draft.
[DELIVERY.sha256](DELIVERY.sha256) pins all four payloads. The separate E1 checkpoint
duplicates data included in the focal selection. Local machine images, the two
larger local seals and missing historical records are outside this backup.

## Verification record

- R2 completed the 59-part upload at 08:21:25 UTC. The transfer read all
  489,321,023 bytes back in 59 ranges and compared them with the source.
  The reassembled SHA-256 was
  `fd5003b651215461c947c11e4c87fe33e9e7e4d966254c4c7f6ba1326113dffc`.
  The separately downloaded checksum matched the committed checksum file.
- Anonymous download requests were denied. The temporary authenticated transfer
  Worker was disabled and deleted. A subsequent bucket check showed two Standard
  objects, managed public access disabled and zero custom domains.
- Extracted the downloaded copy into a fresh directory on the transfer host.
  All four payloads, 435 review-member checksums and six pinned reports matched.
  The readers restored and verified 1,820 focal files and 299 segmentation files.
- Android and preservation reports differed only in review timestamps.
  P3 display-order comparisons and the association report were byte-identical.
  P3 results differed only in creation time. The new P2 report differed in 117
  absolute input path prefixes. Substituting the extraction root alone reproduced
  its bytes, including all 356 checks and file digests.
- The supplementary segmentation report matched byte for byte, including
  `VERIFIED_DEVICE_RECORDS_COLLECTION_INCOMPLETE`. The failed logcat collection
  and failed strict readback remain documented in the [claim map](CLAIM_EVIDENCE.md).

The [original evidence index](evidence-index.json) and the reports inside the ZIP
record the earlier local-only state. This later receipt records the backup.
The review checked saved bytes without rerunning inference. Human review,
redistribution rights and a reviewer-facing deposit remain separate decisions.
The account owner controls retention. No public URL or archival DOI was created.
