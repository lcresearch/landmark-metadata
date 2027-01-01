# AIST 2027 short paper review and revision

1 January 2027. [Current manuscript source](manuscript/paper.tex) · [Table I and score ranks](SCORE_ORDER.md) · [List, index and reference checks](EVIDENCE.md) · [Original source](../rebuild-20261215/manuscript/paper.tex) · [Unsigned handoff](../rebuild-20261215/ARTIFACT_HANDOFF.md)

For author review, use the [current index](../../docs/CURRENT_MANUSCRIPT.json)
and the [unsigned H1–H7 checklist](../rebuild-20261215/ARTIFACT_HANDOFF.md).
The review table below covers the 15 December baseline. The
[second round and technical audit](REVIEW_20261216.md) predate this revision.

## T48 · Current author review copy

Section IV-A now explains why a migration test can report a difference
even after matching every class. In the eight pairs of Android lists,
all 8,000 aligned names and float32 score words agreed. We rebuilt the
categories on a host JVM. Support 0.4.4's
[`Category.equals`](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/Category.java#L91-L108)
also compares stored indices, which differed in every pair. It returned
false in both directions for all 8,000 pairs. Copying each wrapper category
with only its index changed from −1 to its original list position made
every pair equal. Keep the score comparison separate because the method
[allows small score differences](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/Category.java#L29-L32).

The [wrapper collector](../../experiment/p2/ContractInstrumentation.java#L92-L96)
recorded the list position, index, label and score. Its empty display name
comes from the [constructor](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/Category.java#L48-L64)
used by [TensorLabel](https://github.com/tensorflow/tflite-support/blob/133228616ca14e1b64c03f6a0ea8610f41a60783/tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/label/TensorLabel.java#L189-L203).
The [Task collector](../../experiment/p2/TaskInstrumentation.java#L33)
recorded an empty display name and the class index for each entry on head
zero. The APKs ran separately. All equality calls ran offline on JDK
17.0.12+7. The two tables and the Android observations are unchanged.

**Public check.** Run the [Java comparison](CategoryEquality.java) with one
invented pair from the repository root. Use JDK 17 and a temporary
directory outside Git. The [dependency lock](../../experiment/toolchain/android-prerequisites.lock.json)
pins both the AAR and its JAR.

```sh
set -eu
out="$(mktemp -d)"
src=work/aist-review-20261215
curl -fsSL https://repo.maven.apache.org/maven2/org/tensorflow/tensorflow-lite-support-api/0.4.4/tensorflow-lite-support-api-0.4.4.aar -o "$out/support.aar"
printf '%s  %s\n' 072481f7f3822074996a06afb1d784efd8287319b38e3e48572bb299079298e4 "$out/support.aar" | sha256sum -c -
unzip -p "$out/support.aar" classes.jar > "$out/support.jar"
printf '%s  %s\n' 15d59ab34528d75908306432715e522a278f781ba6f4802d6b41917a5838a59d "$out/support.jar" | sha256sum -c -
java -cp "$out/support.jar" "$src/CategoryEquality.java"
```

**Private H5 check.** With Python 3.11 and JDK 17, set `pack` as in the
[H5 checklist](../rebuild-20261215/ARTIFACT_HANDOFF.md#h5-comparisons).
The [reader](check_categories.py) verifies the full ZIP and P2 JAR,
checks the saved fields against the wrapper tensor and passes the aligned
pairs to Java in memory. Deletion produced no pair. Neither command loads a
model. The public example tests the library rule alone.

```sh
python3 -B work/aist-review-20261215/check_categories.py "$pack/focal-20261215.zip"
```

## T44 · Previous author review copy

Section II now distinguishes the emulator settings from the inference
options. In the [sealed focal ZIP](../rebuild-20261215/README.md#verify-the-private-backup),
`focal/android/scripts/start_emulator.py` sets `hw.cpu.ncore=2`. The
[wrapper](../../experiment/p2/ContractInstrumentation.java#L64)
and [Task](../../experiment/p2/TaskInstrumentation.java#L29) harnesses
each request `setNumThreads(1)`. These settings describe the configuration.
We did not measure thread scheduling.

The [H5 command](../rebuild-20261215/ARTIFACT_HANDOFF.md#h5-comparisons)
reproduced the T43 digest. An independent agent checked the 45 Table II
data cells against the saved models, host records, APKs and collection
streams. Neither table changed. Both the placeholder PDF and the five-line
author trial fit four pages with 34 distinct external links matching the
source. No new inference ran. The [author decisions](#author-decisions-before-submission)
remain open.

## T42 · Previous author review copy

[Testing Label Preservation Across Android Classifier APIs](manuscript/paper.tex)
asks how to compare results when an API migration must preserve the name
at each class index. Here, classes with equal scores may change rank.
The wrapper's category index field is −1. Save list positions before
sorting and pair them with Task's class indices. Compare names with a
previous release for continuity, or with the publisher-linked list to
check the published strings. The two APIs can agree on a changed file.

The [execution record](https://github.com/lcresearch/landmark-metadata/blob/71cdca0386fd0fdaf9e16bae9caba5c0f216c43c/work/rebuild-20261215/README.md#L180-L189)
resolves a timing error in T41. The ten paired APKs were built and frozen
before classifier instrumentation. We ran them after the eight wrapper APKs
and their replays. The [harness](../../experiment/p2/ContractInstrumentation.java#L80-L94)
used package-private access for the raw wrapper tensor and a public getter
for the categories. Class index 904 belongs to output tensor 0.

Table II keeps population ($S$), decoder compatibility ($D$) and reference
agreement ($I$) separate. Preservation ($P$) remains a check on the
intervention in Section II. Both numbered tables and the Codex disclosure
match T41 byte for byte.
The [index](../../docs/CURRENT_MANUSCRIPT.json) identifies the four-page PDF.
The five-line author trial also fits four pages. All 34 distinct external PDF
links match the source. The [nine papers and six primary source groups](#research-and-primary-sources)
support the same claims as in T41. Independent agent checks leave
[human verification](#author-decisions-before-submission) open.

### When the rank check misses both swaps

We chose both pairs **after** seeing the [ties on gray](SCORE_ORDER.md#results-from-the-sealed-lists).
Starting from the original package, we copied the saved wrapper return in
memory and exchanged only the names at 133 and 788, and at 828 and 925.
Task returned both pairs in the reverse of the wrapper's stable score order.
After the swaps, names at each rank matched even though the class indices
at those four ranks still differed. The exact multiset of score words and
names stayed the same.

| Comparison with the untouched Task list | Unequal names by rank | Unequal names by class index | Unequal score words by either method |
|---|---:|---:|---:|
| Original wrapper return | 4 | 0 | 0 |
| Edited wrapper copy | 0 | 4 | 0 |

Table I uses the original observations throughout. This example changed
no files or Android results. A separate agent checked the same calculation
from the full focal archive. Both routes use the same run. The tie order
in other configurations may differ.

Run the [synthetic regression](../../tests/test_aist_score_order.py#L208)
from the repository root with Python 3.11 or later. It uses invented names
and scores with two reversed ties at different positions from the device case.

```sh
python3 -B tests/test_aist_score_order.py -v TiedNameTest
```

To check the saved returns, set `candidate` to the local path of the
[original private ZIP](#check-the-new-column-from-the-small-private-zip).
The command verifies the ZIP and the eight pairs before editing a copy.

```sh
python3 -B - "$candidate" <<'PY'
import io, sys
from pathlib import Path
from zipfile import ZipFile

src = Path("work/aist-review-20261215")
review = Path("work/reviewer-package-20261218")
sys.path.insert(0, str(review))
import verify_bundle as v

pin, _ = (review / "CANDIDATE.sha256").read_text().split()
data = Path(sys.argv[1]).read_bytes()
v.require(v.digest(data) == pin, "Wrong private ZIP")
with ZipFile(io.BytesIO(data)) as z:
    payloads = {name: z.read(name) for name in z.namelist()}
manifest, streams = v.validate_payloads(payloads)
report = v.review_payloads(payloads, manifest, streams, src)
v.require(report["counts"]["successful_pairs"] == 8, "Pair coverage")

from copy import deepcopy
sys.path.insert(0, str(src))
from score_order import compare_ranks
w = streams['wrapper', 'original']
saved = v.loads(w['gray127-decoded.json'])
task = v.loads(streams['task', 'original']['gray127-decoded.json'])
raw = w['gray127-output-0.f32']
ref = payloads['data/reference.txt'].decode().splitlines()[1:]
edited = deepcopy(saved)
for i, j in [(133, 788), (828, 925)]:
    a, b = edited[i], edited[j]
    assert a['score_float_bits'] == b['score_float_bits']
    assert a['label'] != b['label']
    a['label'], b['label'] = b['label'], a['label']
for entries in [saved, edited]:
    r = compare_ranks(entries, task, raw, ref)
    print(r['sorted_label_differences'], r['aligned_label_differences'],
          r['wrapper_reference_differences'], r['task_reference_differences'],
          r['sorted_score_word_differences'], r['aligned_score_word_differences'],
          r['score_word_label_multisets_equal'])
    print(r['wrapper_ties'])
PY
```

For each list the six counts are name differences by rank, by class index,
wrapper versus reference and Task versus reference, then score word
differences by rank and by class index. The boolean compares multisets.
The next line gives the tie groups. The two result lines start with
`4 0 0 0 0 0 True` and `0 4 4 0 0 0 True`. SHA-256 of the four lines
including the final LF was
`bb33cf2e630bb05667931a9f0bab3769d554dd2bf05d598173d56fffc633c730`.

The agent review flagged two remaining concerns for submission. The device
lists are private, and the practical value of this example depends on the
reader's need to test label continuity across an API or package update.

## T41 · Previous author review copy

*Testing Label Preservation Across Android Classifier APIs* opens with a
specific regression test. The score at 904 stays fixed while both APIs
change its name from “window screen” to “window shade.” On the gray
input, the wrapper returns “bittern” before “shoe shop” in tensor order.
Our stable sort preserves their order at a tie. Task reverses it. The paper
now identifies who sorted the list and when, and states the assumption
that the class order should stay fixed across releases.

We checked the named examples in the local [16-list selection](#check-the-new-column-from-the-small-private-zip).
Both tables and the Codex disclosure match T40 byte for byte. The [T41 index](https://github.com/lcresearch/landmark-metadata/blob/71cdca0386fd0fdaf9e16bae9caba5c0f216c43c/docs/CURRENT_MANUSCRIPT.json)
identifies the four-page render, including the references. The five-line
byline trial also fits four pages. All 34 distinct external PDF targets match
the TeX links. A real byline still needs a layout check. Separate AI
readers reviewed the text and citations. [Human review](#author-decisions-before-submission)
remains open.

### Research and primary sources

The nine research papers below address different parts of the comparison.
We checked the passages indicated in the linked versions. The bibliography
identifies the published works. For Barr et al. we checked the publication
record and abstract only. The author copies can differ from the versions of record.

| Paper | Passage and use in this draft |
|---|---|
| [Barr et al., TSE 2015](https://doi.org/10.1109/TSE.2014.2372785) | The abstract defines the oracle problem. Here the expected result is a display name for an index. |
| [Chen et al., ICSE 2021](https://arxiv.org/pdf/2101.04930v2#page=7) | Section V-A, example (a) describes a Core ML conversion error with two labels for one score. Our Android runs locate rejection at construction or category access. |
| [Openja et al., ICSME 2022](https://arxiv.org/pdf/2206.14322v1) | Section IV-A and Table II compare predictions after conversion. Our rotation keeps the winning index fixed on each input. |
| [Jiang et al., EMSE 2025](https://arxiv.org/pdf/2310.01642v3) | Section 7.2.1 and Fig. 7 describe DARA's use of architecture features to assess model naming. Both class orders here share a graph. |
| [McSherry and Najork, ECIR 2008](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ecir2008.pdf) | The abstract explains averaging retrieval measures over tie orders. The Android comparison asks which index each name came from. |
| [Wang et al., ICSE 2022](https://www.cs.purdue.edu/homes/lintan/publications/eagle-icse22.pdf) | EAGLE, Fig. 1, transposes an RNN output to compare layouts. Here we match wrapper positions to Task indices. |
| [Li et al., TOSEM 2026](https://arxiv.org/pdf/2406.07944v2#page=5) | DLLens, Section 2.2 and Table 1, describe agreement on an incorrect answer across backends. Both Android consumers in our comparison read the same file. |
| [Liu et al., ASPLOS 2023](https://arxiv.org/pdf/2207.13066v2) | NNSmith's introduction describes a comparison with a reference implementation. Numerical equality leaves the display strings unspecified. |
| [Wong et al., SE4SafeML 2023](https://arxiv.org/pdf/2309.01379v1) | MLGuard, Section 3 and Listing 1, proposes contracts including a probability-sum check. A label permutation leaves that sum unchanged. |

The other six references identify the Support implementation, Android
examples, classifier, publisher cards and label list, issue #770 with its
reply, and this study's materials. The PDF links individual files within
those entries. See the [official tests and exception handler](T26_NOVELTY_SIGNIFICANCE.md),
[model and generation checks](GENERATION_AND_DECODING.md), [reference order](EVIDENCE.md),
[rank analysis](SCORE_ORDER.md), [fixed comparison](FIXED_BASELINE.md) and
[public commands](PUBLIC_CHECKS.md). Historical drafts also linked the
[display codelab](https://codelabs.developers.google.com/codelabs/recognize-flowers-with-tensorflow-on-android#6)
and [wrapper generation guide](https://developers.google.com/edge/litert/android/metadata/codegen).

## Earlier revisions

The 17 December revision cites the [verified evidence snapshot](https://github.com/lcresearch/landmark-metadata/blob/00c049c454c27b55b524290d313283ddc7058eec/work/aist-review-20261215/EVIDENCE.md).
That commit covers list order, class index and the external reference.
The [rank supplement](SCORE_ORDER.md) in this checkout recomputes the
additional column. A stable descending sort of the wrapper leaves four
unequal labels on gray and none on the pattern. Both gray ties appear in the
opposite order in Task. Use the manuscript and supplement in this checkout.

The [generation and decoder audit](GENERATION_AND_DECODING.md) traces
the classifier's saved bytes separately from the temporary population copy.
The 18 December revision checks the recorded wrapper classpaths and locates
the count check in the `Map` constructor called by the `List` constructor.
Section V distinguishes a shortened class list from a decoder selecting a
spatial axis. RQ1 asks which public call rejects the
mismatch. Both wrapper harnesses record the label count before inference and
continue with 999 labels. See C4, C5 and C9 in the [ledger](../rebuild-20261215/CLAIM_EVIDENCE.md).
This revision uses the saved records. We ran no new inference.

The [file comparison](PACKAGE_CHECKS.md) reproduces the first two rows of
Table II using public inputs. Section VI distinguishes an exact-file policy
from review of an updated mapping. The contribution is evidence of which
operation fails and how to interpret agreement between consumers that read
the same file. Both static checks already distinguish the two label edits.

**Editorial recommendation.** Continue with a short testing paper. The most
useful result for a reviewer is the choice of comparison. Even on the original
asset, comparing categories in the order two APIs return them can suggest a
disagreement. Once the keys are aligned, the APIs can still agree on the same
changed labels. A team approving a vocabulary change needs an authority outside
the two returns. The existing Support label-count check is prior work.

## T40 · Previous author review copy

Table I now tests a migration decision. If both APIs read the rotated
package, matching by class index exposes zero differences. Keeping either
API on the original exposes 999 per input with identical score bits.
The [fixed comparison](FIXED_BASELINE.md) reuses 16 saved lists. It tests
stability against an earlier release. Approving the order itself still
requires an expectation chosen outside the two returns.

After a simulated review and a technical read, we clarified the column
headings, input layout, thread count and Task settings. The
[public checks](PUBLIC_CHECKS.md) cover the first three rows of Table II,
graph preservation, generation and a separate JVM probe on synthetic
scores. The new column uses the private P2 archive. The [smaller private
selection](#check-the-new-column-from-the-small-private-zip) also suffices. We ran no new Android calls or model inference.

Use the [T40 index](https://github.com/lcresearch/landmark-metadata/blob/245b3228c11ebe7e88ec9916dbdf4562b7b77af3/docs/CURRENT_MANUSCRIPT.json) for that revision’s
source and PDF identities. Both the one-line placeholder and a five-line
trial fit four pages with 21 references. The two tables occupy pages 2
and 3. Table II is unchanged from T38. All fonts are embedded and all 30
distinct PDF link targets match the source. The
[author decisions](#author-decisions-before-submission) remain open.

### Check the new column from the small private ZIP

The frozen reader predates the new column. We checked the same comparisons
using the [maintained verifier](../reviewer-package-20261218/verify_bundle.py)
and the original 547,892-byte selection. The verifier checks the ten collection
streams, input bytes, wrapper positions and Task indices before pairing.
This route needs neither the full archive nor any code from the ZIP.
It still requires private returns. [T16](../reviewer-package-20261218/RIGHTS_AND_ACCESS.md)
keeps the selection local.

From the repository root, set `candidate` to the local path of
`table-i-candidate.zip`. Use Python 3.11 or later.

```sh
python3 -B - "$candidate" <<'PY'
import io, sys
from pathlib import Path
from zipfile import ZipFile

src = Path("work/aist-review-20261215")
review = Path("work/reviewer-package-20261218")
sys.path.insert(0, str(review))
import verify_bundle as v

pin, _ = (review / "CANDIDATE.sha256").read_text().split()
data = Path(sys.argv[1]).read_bytes()
v.require(v.digest(data) == pin, "Wrong private ZIP")
with ZipFile(io.BytesIO(data)) as z:
    payloads = {name: z.read(name) for name in z.namelist()}
manifest, streams = v.validate_payloads(payloads)
report = v.review_payloads(payloads, manifest, streams, src)
v.require(report["counts"]["successful_pairs"] == 8, "Pair coverage")

def keyed(arm, package, image):
    entries = v.loads(streams[arm, package][image + "-decoded.json"])
    if arm == "task":
        entries = sorted(entries[0]["categories"], key=lambda e: e["category_index_field"])
    return [(e["score_float_bits"], e["label"]) for e in entries]

for fixed, other in (("wrapper", "task"), ("task", "wrapper")):
    for row in report["rank"]["rows"]:
        package, image = row["condition"], row["image"]
        left = keyed(fixed, "original", image)
        right = keyed(other, package, image)
        v.require(len(left) == len(right) == 1000, "Incomplete lists")
        v.require(all(a[0] == b[0] for a, b in zip(left, right)), "Different scores")
        print(fixed, package, image, sum(a[1] != b[1] for a, b in zip(left, right)))
PY
```

The 16 output lines exactly matched the [full archive readback](FIXED_BASELINE.md)
on 25 December 2026. SHA-256 of stdout including the final LF was
`1c29db47ee7a614282c3206c522825ee89adaa2072b59b837a3172b2faada053`.
Both routes read the same observations. The small ZIP lacks model and
build artifacts, so it cannot establish graph or executable identity.

## T38 · Previous author review copy

The [revision record](T38_REVISION.md) follows the [T37 independent agent
audit](T37_AUDIT.md). The article asks which checks to use when migrating
an Android classifier. The wrapper exposes −1 in its index field. Matching
its verified tensor positions to Task indices resolves the apparent rank
differences on gray. Both APIs can still agree at every index on a changed
mapping. In the saved runs a reference lookup at the observed winner caught
the change. This checks the name associated with an index, without judging
the model's prediction.

Section VI adds a [synthetic example](SCORE_ORDER.md#t37--what-does-checking-only-five-names-cover)
with a shared edit outside the first five entries. Section VII identifies
the existing Support tests that already check expected class indices, scores
and names. The strict #770 collection failure, shared-launcher correction,
private records and unsigned author decisions remain explicit.

See the [archived T38 index](https://github.com/lcresearch/landmark-metadata/blob/76991c53a52ac48f51ca2e0253a91d89dc505dd8/docs/CURRENT_MANUSCRIPT.json).
Confirm the authors, byline and Codex disclosure, then repeat the
[layout check](#rebuild-the-candidate). Both placeholder layouts have four
pages including 21 references. The two tables match T27 exactly.

## T27 · Previous author review copy

This revision applies the [T26 review](T26_NOVELTY_SIGNIFICANCE.md) to the
[T27 source](https://github.com/lcresearch/landmark-metadata/blob/dba835c692c6381e2da7befaa9f6088154f5e89f/work/aist-review-20261215/manuscript/paper.tex). Its abstract and §IV
compare the rows in Table I. For a fixed input, position, rank and index give
the same three disagreement counts in all four successful conditions. The
external reference separates the rotation from the controls.

- **Rank and reference.** Sections I and VI distinguish display regression
  from checking the full mapping. In the [eight saved pairs](SCORE_ORDER.md)
  the top five labels agreed across APIs after sorting. Checking the first
  label against the reference caught rotation on both inputs. The test used
  full lists. We made no calls capped at five.
- **Diagnosis.** Section III compares the Task 0.4.0 example's log statement
  with our Task 0.4.4 trace. It would omit the cause identifying the label
  count. Section V credits the original #770 reporter's axis diagnosis.
- **Related work.** Section VII compares the study with DLLens and Support's
  MobileNet regression test. It retains the limits of count checks, the
  public file comparison and the need for private Android records. The
  [rank supplement](https://github.com/lcresearch/landmark-metadata/blob/d07fc28d4abf4e20b9f3a8f6befe5a4d8a74e641/work/aist-review-20261215/SCORE_ORDER.md)
  is now linked directly. The Codex disclosure includes example inspection
  and related-work checks.

The two table sources match T20 byte for byte. The four saved reports match
their recorded digests. Both the one-line and five-line placeholder renders
fit four pages including 21 references. Tables I and II appear on pages 2
and 3. All fonts are embedded and all 26 distinct PDF link targets match the
TeX URLs. No new inference or change to the
[local-only decision](../reviewer-package-20261218/RIGHTS_AND_ACCESS.md#local-retention-decision)
occurred. Replace the placeholder, confirm the disclosure and repeat the
[build](#rebuild-the-candidate) before submission. H1–H7 remain unsigned.

## T20 · Author review copy

The [19 December source](https://github.com/lcresearch/landmark-metadata/blob/0d0bf8ffb13b261ef92b00994d0a842bf6e29cd6/work/aist-review-20261215/manuscript/paper.tex)
was the target of T26. Its abstract leads with the original gray input. A comparison by list
position, stable score rank and class index gives 999, four and zero unequal
labels, respectively. With rotation, the APIs agree by index and each differs
from the external order at 999 indices. The two results motivate separate
checks for correspondence and expected names.

| [T17 concern](T17_REVIEW.md#recommended-edits-for-the-next-author-revision) | Change in the paper |
|---|---|
| Recovering class indices | §§IV and VI retain the wrapper's original positions because this decoder emits tensor order. Task supplies head-zero indices. Require complete, unique keys or report partial coverage. Leave the mapping unresolved without explicit indices or verified order. The background offset applies to this reference. |
| Ties and repeated names | §VI uses a hypothetical exchange at 133 and 788. The original gray scores tie and the labels differ. No such device intervention was run. A top-label check already detects the actual rotation. |
| Originality | §§VI–VII distinguish a developer-supplied contract, an offline count or order check, and observations at the existing APIs. Preflight remains supporting context. |
| Support #770 | §V identifies both failing wrappers and the successful segmentation Task. The prior report concerns an unsupported route. The later conversion check comes from source inspection. The failed collection and separately verified fallback remain visible. |
| Evidence access | §VII identifies the public file checks and the private returns and traces required for Table I and failure inspection. The [T16 decision](../reviewer-package-20261218/RIGHTS_AND_ACCESS.md#local-retention-decision) still applies. |

The [previous paper](https://github.com/lcresearch/landmark-metadata/blob/09785869d8c7ce19a298039bbfa82bee2e77c6fa/work/aist-review-20261215/manuscript/paper.tex)
is the version described by the [19 December T19 check](https://github.com/lcresearch/landmark-metadata/blob/dba835c692c6381e2da7befaa9f6088154f5e89f/work/aist-review-20261215/T19_VENUE.md#paper-and-author-checks).
T20 adds an acknowledgments section identifying OpenAI Codex, programming,
execution and source inspection in §§II–V, analysis for both tables, drafting
and revision of the abstract and §§I–VIII, and simulated reviews. The author
block remains a placeholder at the owner's request.

**Before submission**, insert the confirmed author names in order, affiliations,
cities, countries and contact details. Confirm the disclosure with the authors.
Repeat the [build](#rebuild-the-candidate) and record the final source and PDF
digests for [H7](../rebuild-20261215/ARTIFACT_HANDOFF.md). All human decisions
remain pending.

### Checks on 19 December

- The three [saved-return reports](SCORE_ORDER.md#recompute-from-the-private-backup)
  and the [file comparison](PACKAGE_CHECKS.md#cross-check-with-the-preserved-inputs)
  reproduced all four recorded SHA-256 values. The original gray returns and
  external lines 135 and 790 confirm “bittern” and “shoe shop” at the tied
  indices. The two P2 wrapper stacks and Task cause agree with §III.
- The [segmentation records](GENERATION_AND_DECODING.md#verify-the-source-and-failure-boundary)
  retain a failed strict check. The fallback stack and the Task mask with
  21 labels agree with §V. No model ran during this revision.
- Both table environments and all 21 bibliography entries are byte-identical
  to the previous source. The [index](../../docs/CURRENT_MANUSCRIPT.json)
  retains the earlier PDF identity under `earlier_candidates`. Tables I and II appear on pages 2
  and 3. All fonts are embedded. A separate trial with four affiliation and
  contact lines below the placeholder also fit four pages. Recheck once the
  actual author layout is known.

## First review round on 15 December

Three separate sessions of the same AI model reviewed the same four-page PDF,
without the project conversation or each other's reviews. Each received the
[workshop criteria](https://conf.researchr.org/home/icst-2027/aist-2027) and a
different emphasis. The call lists relevance, originality and potential for
discussion. The vote labels below are an informal simulation. They carry no
acceptance probability, independent human verification or venue endorsement.
The sessions judged the paper as presented. They did not inspect the private
archive or score this revision.

The reviewed PDF is `paper-20261215.pdf` from the [previous delivery](../rebuild-20261215/DELIVERY.sha256),
SHA-256 `38f603ece8e30ffbc480bcb8b0daf26f028786f97531fad2ff3529ebcfbd20c9`.
The source digest is `da2d816ba86b55d7fca139ffa56f35a1ea4d169b6707e161c39c9185fc25c03b`.
Page references in the review table refer to that version.

| Emphasis and informal vote | What the reviewer found convincing | Main objection and requested change |
|---|---|---|
| Originality and relevance · weak accept | pp. 1–2. The real getter and nested Task cause make the stage contrast concrete. Unset indices and duplicate names matter to testers. | p. 3, Table II. The count rule is known and a top-one label check catches this rotation. Distinguish count checks from public access. Consider a swap outside the observed top five and improve evidence access. |
| Validity · weak accept | pp. 1–2. Controls, reversal and preserved code support a bounded counterexample with two inputs. | p. 2, III-B–C. Specify the exact join and coverage requirements, including truncated outputs. Separate the observed top-one result from the logical benefit of inspecting all positions. Make the reference and claim map inspectable. |
| Discussion potential · weak reject | pp. 2–3. Both APIs can agree at every index even though both disagree with the supplied order. This has direct implications for differential tests. | pp. 1–3. The central result was buried, the source of the reference needed qualification, and the unsupported segmentation case took too much space. Lead with the shared change, fix the broken call sequence and show a decision a release team faces. |

## Response in the candidate

| Concern | Response and remaining limit |
|---|---|
| Contribution beyond known checks | Abstract and §§I, IV lead with two ways an API comparison can mislead. Table I compares eight same-package pairs three ways, keeps either API on the original for the [fixed comparison](FIXED_BASELINE.md), and checks each API against the reference. The post hoc readback uses existing P2 lists and the P3 reference. It adds no models or executions. |
| Strong static baselines | [Table II](PACKAGE_CHECKS.md) compares SHA-256 of the complete model with the original and the ordered resource with the external strings. The restored package matches the strings but differs in eight timestamp bytes. The receiver of a new package must decide which changes to allow. |
| Which operation fails | §§II–III give the generated call sequence and separate Task call, outer error and nested diagnosis. Table II separates resource length from getter access. The interpreter integrations still differ. |
| Association and coverage | §§IV, V and VII spell out wrapper position, Task index, complete key sets, repeated names and background offset. §V distinguishes the [offline swaps](#when-the-rank-check-misses-both-swaps) from the synthetic example outside the first five ranks. We make no claim of superior detection for the observed rotation. |
| Evidence access | The [guide](EVIDENCE.md) links a public source for the reference arithmetic and an offline reader for the saved returns. The [public host route](PUBLIC_CHECKS.md) covers only the first three rows of Table II. Device observations remain private. Redistribution remains unresolved and the selected records stay local. |
| Space and scope | §VI retains #770 as a separate decoder-axis example, including the failed strict collection check. §V covers checks before release. The paper makes no E5 effectiveness claim. The December reconstruction excluded Hand and external screening. Their historical results stay outside this candidate. |

The main remaining rejection risk is significance. A skeptical reader may
still find both edits predictable. The paper separates three decisions about
package identity, vocabulary approval and the public call a release must support. It makes
no claim about the frequency of that situation in deployment.

## Author decisions before submission

The [T10–T11 review](REVIEW_20261218.md) checks the full render, references,
tables and PR #31 source. It records two presentation corrections and 312
passing tests. The separate agent checks found no blocking issue within
their recorded scope. The author decisions below remain unsigned.

1. **H4.** Follow the catalog parent and artifact comparison in
   [C8](../rebuild-20261215/CLAIM_EVIDENCE.md). Check the external file,
   background instruction and date limitation. If the bridge is insufficient,
   limit the abstract, Table I and conclusion to baseline-relative changes.
2. **H5.** Use [the eight pairs](EVIDENCE.md) and inspect the
   [wrapper](../../experiment/p2/ContractInstrumentation.java) and
   [Task collector](../../experiment/p2/TaskInstrumentation.java). Verify the
   raw comparison covers the wrapper alone. Recheck [the two tied pairs](SCORE_ORDER.md)
   in each gray list. Verify both directions of the [fixed comparison](FIXED_BASELINE.md)
   and trace the two deletion failures. Recompute the [offline swaps](#when-the-rank-check-misses-both-swaps)
   on a copy only. Keep them out of the eight recorded pairs. Check the
   [JVM equality comparison](#t48--current-author-review-copy) separately.
3. **H1–H3 and H6.** Check execution identity, preservation, controls and
   reversals. Reproduce [the two file checks](PACKAGE_CHECKS.md) and inspect
   the timestamp offsets. Check the generator command paths and model assets.
   Inspect #770's acquisition date, constructor stack, fallback record and
   retained collection failure before deciding whether to keep that example.
4. **H7.** Decide access rights, citations, author details, AI disclosure and
   [venue logistics](T19_VENUE.md). Verify the AIST selection in ICST EasyChair,
   the cutoff, presenter and registration cost. Repeat the build with the final
   authors and acknowledgments.

All seven checks remain unsigned. Record the exact source digest under review
in the [author form](../rebuild-20261215/ARTIFACT_HANDOFF.md). The original
private archive contains the earlier PDF. Its receipt cannot attest to the new
candidate.

## Rebuild the candidate

Use IEEEtran in conference mode. Run from the repository root with the class
on the TeX search path. Keep build products outside the checkout.

```sh
set -eu
out="$(mktemp -d)"
for pass in 1 2
do
    pdflatex -interaction=nonstopmode -halt-on-error -file-line-error \
        -output-directory="$out" work/aist-review-20261215/manuscript/paper.tex > "$out/pass$pass.txt"
done
pdfinfo "$out/paper.pdf"
```

The checked render uses pdfTeX 1.40.26 and IEEEtran.cls SHA-256
`da751920a317ed318b7b5cd7fa585a6cc7d28502d457856382e9be24b10a3bd7`.
It has four pages including references, with a placeholder author block.
The second pass produced no undefined references, overfull or underfull boxes.
The [index](../../docs/CURRENT_MANUSCRIPT.json) records this render and its source
under `aist_short_candidate`. The top-level path, byte count and SHA-256 identify
the same TeX source. Rebuilt PDF identifiers and timestamps can vary. Record the
digest of the exact file inspected.
