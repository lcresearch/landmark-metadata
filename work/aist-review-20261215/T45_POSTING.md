# T45 · Public copies of the AIST draft

**Author review before T21.** On 28 December 2026, all 15 distinct TeX
versions at the [AIST manuscript path](https://github.com/lcresearch/landmark-metadata/blob/e4e555d34b541225e3ede50e9d9f6a105cc322f4/work/aist-review-20261215/manuscript/paper.tex)
were publicly retrievable. One unauthenticated download per version matched
its SHA-256 in the [T44 index](https://github.com/lcresearch/landmark-metadata/blob/e4e555d34b541225e3ede50e9d9f6a105cc322f4/docs/CURRENT_MANUSCRIPT.json).
No submission or human decision has been recorded.

## What the authors should check

1. **Identify the copies.** Record the proposed submission's source and PDF
   digests, the primary public URL, earlier drafts of the same work and
   any copies outside this repository. Check other manuscript paths for
   overlapping material. Byte differences alone cannot establish separate
   works or prior publication.
2. **Check where each version is posted.** IEEE's [conference posting guide](https://conferences.ieeeauthorcenter.ieee.org/get-published/post-your-paper/#preprint)
   lists permitted preprint locations and says posting there does not count
   as prior publication. The [PSPB manual](https://pspb.ieee.org/images/files/PSPB/opsmanual.pdf)
   (25 June 2026, §8.1.9.A–D, pp. 98–100) distinguishes author or employer
   control of a repository from third-party hosting. Confirm who owns and
   controls this repository and which provision applies. Neither source
   specifically addresses GitHub TeX or immutable commit links.
3. **Resolve the notice and its timing.** The posting guide calls for a
   first-screen notice in its section covering authors who plan to submit
   or have already submitted. The [conference submission policy](https://conferences.ieeeauthorcenter.ieee.org/author-ethics/guidelines-and-policies/submission-policies/)
   (§3.B) specifies **upon submission**. The prescribed text says submission
   has already occurred. Resolve this timing question before using it.
   Consider direct source views and historical links, which a README edit
   cannot update. Check similar publications and simultaneous submissions
   separately under §1 and the [AIST call](https://conf.researchr.org/home/icst-2027/aist-2027#call-Call-for-Papers).
4. **If accepted**, §3.B directs authors to give IEEE the primary posting URL
   and add the IEEE copyright notice to previously posted versions of the
   paper. Check the publishing agreement, applicable exceptions and
   [accepted paper rules](https://conferences.ieeeauthorcenter.ieee.org/get-published/post-your-paper/#accepted)
   for replacing preprints and adding the DOI. Record the decision in
   [H7](../rebuild-20261215/ARTIFACT_HANDOFF.md#unsigned-review-entry).
   Keep the private evidence under [T16](../reviewer-package-20261218/RIGHTS_AND_ACCESS.md#local-retention-decision).

## Scope of the check

The public repository had 50 branch tips at the start of this check, before
the T45 branch. Their histories contained 160 distinct commits. All 49 PR
head commits were among the branch tips. The [public releases list](https://github.com/lcresearch/landmark-metadata/releases)
and tag list were empty. GitHub Pages and the wiki were disabled.

| Scope | Observed on 28 December |
|---|---|
| Main at `e4e555d` | 18 TeX paths, including 16 files containing a document class declaration and two table fragments |
| AIST path on branch tips | 24 tips, 12 distinct source digests. Only main and `codex/t44-aist-submission-check` had the T44 bytes. |
| AIST path in history | 12 distinct source digests reachable from main, plus three more below |
| Files ending in `.pdf` | None found in the Git trees reachable from those branches |

The three additional versions are [the initial review copy](https://github.com/lcresearch/landmark-metadata/blob/54c5e2f49d2214bcc859539aa4336b4bef81cd7c/work/aist-review-20261215/manuscript/paper.tex),
[the T06–T07 draft](https://github.com/lcresearch/landmark-metadata/blob/51251bdd0e75c6796ddba6fd47b9197ce9a8eb9e/work/aist-review-20261215/manuscript/paper.tex)
and [the T09 draft](https://github.com/lcresearch/landmark-metadata/blob/9cf5035201d1df2a4f82619aa5e8c0cc1d745535/work/aist-review-20261215/manuscript/paper.tex).
This check does not enumerate excerpts, PR discussions, cached copies or
sites outside the repository. The index names local PDFs. Those filenames
do not show that anyone posted a PDF.

## Refresh before submission

Run from a shell with Git and Python 3.11+. The temporary bare clone reads
public branches without touching the working checkout. The command lists
Git objects and links. Check public access separately. Compare the output
with the dated inventory. Branch counts can change even when the manuscript
does not. The last column lists the tips with each version. A dash means
the version was found only in history.

```sh
set -eu
out="$(mktemp -d)"
git clone --bare --quiet https://github.com/lcresearch/landmark-metadata.git "$out/public.git"
cd "$out/public.git"
python3 -B - <<'PY'
import hashlib, json, subprocess
from collections import defaultdict

def git(*args):
    return subprocess.check_output(['git', *args])

base = 'e4e555d34b541225e3ede50e9d9f6a105cc322f4'
index = json.loads(git('show', base + ':docs/CURRENT_MANUSCRIPT.json'))
path = index['repository_path']
a = index['aist_short_candidate']
pins = {v['source_sha256']: v['commit'] for v in
        [a['reviewed_candidate'], *a['earlier_candidates'], a['previous_candidate']]}
pins[index['sha256']] = base
tips = git('for-each-ref', '--format=%(refname)', 'refs/heads').decode().splitlines()
commits = git('rev-list', '--branches').decode().splitlines()
versions, pdfs = {}, set()
at_tip = defaultdict(list)
for ref in [*tips, *commits]:
    for item in git('ls-tree', '-r', '-z', ref).split(b'\0'):
        if not item:
            continue
        meta, name = item.split(b'\t', 1)
        if name.lower().endswith(b'.pdf'):
            pdfs.add(name)
        if name == path.encode():
            blob = meta.split()[2].decode()
            if blob not in versions:
                digest = hashlib.sha256(git('cat-file', 'blob', blob)).hexdigest()
                versions[blob] = (digest, git('rev-parse', ref).decode().strip())
            if ref.startswith('refs/heads/'):
                at_tip[blob].append(ref.removeprefix('refs/heads/'))
print('Branches, commits, AIST versions, PDF paths', len(tips), len(commits),
      len(versions), len(pdfs))
for name in sorted(pdfs):
    print('PDF path', name)
for blob, (digest, commit) in sorted(versions.items()):
    rev = pins.get(digest, commit)
    url = f'https://github.com/lcresearch/landmark-metadata/blob/{rev}/{path}'
    print('T44 inventory' if digest in pins else 'New', digest, url, at_tip[blob] or '-')
print('Missing from current branches', sorted(set(pins) - {v[0] for v in versions.values()}))
PY
```
