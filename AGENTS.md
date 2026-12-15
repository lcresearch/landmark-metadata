# Project continuation and repository policy

The user chose `https://github.com/lcresearch/landmark-metadata` as the ongoing
home for this research project's **source code and necessary text documents**.
Their latest scope correction is authoritative: **do not upload SDKs,
emulators, or build products; source only**.

At the start of project work, read `MEMORY.md`, `TODO.md`, and
`docs/DECISIONS.md`. Consult the current manuscript and source index in README.

## What to save here

- First-party experiment, mutation, harness, checker, audit and build scripts.
- Manuscript source, source configuration, dependency lock text, and protocols.
- TODO updates and concise user-facing notes about findings, decisions, their
  rationale, evidence locations, limitations, and next steps.
- After meaningful authorized project work, commit these source/doc changes on
  a feature branch, push that branch, and open a pull request. Verify the remote
  branch and PR, then provide the PR link for the user's review.
- Never push directly to `main` or the default branch, including through GitHub
  API ref updates. Do not merge or enable auto-merge without an explicit user
  instruction. This PR-only rule supersedes the earlier direct-sync workflow
  and applies to code, manuscript, TODO, memory and policy changes alike.
- When the user authorizes a merge, use **Squash and merge** by default
  (`merge_method: squash`). Do not substitute a merge commit or rebase merge
  unless the user explicitly requests it. Merge the reviewed head SHA and verify
  the resulting single-parent commit on the default branch.
- Do not promise unattended background synchronization or cross-session recall
  without reading the repository. Do not overwrite unrelated remote changes or
  force-push.

## What stays outside Git

SDKs, installed dependencies, virtual environments, emulator images/state,
model assets, generated wrapper outputs, APKs/classes/DEX, raw tensors/results,
execution logs, rendered papers/figures, archives, keys and credentials.
Record external evidence paths/digests when useful, but never claim that a
source-only import is a complete archived experiment. Do not upload excluded
files to Releases or LFS as a workaround for the user's scope.

## Private evidence storage

Use the [storage decision](docs/DECISIONS.md#private-evidence-storage) for
future experiment packages. Keep the code, checksum manifests and recovery
instructions in GitHub through a PR. Use private Cloudflare R2 Standard for
authorized evidence backups. Give each run a fresh object prefix and preserve
earlier objects. Exclude credentials, signed URLs and machine installations.

Mark a backup verified only after downloading it, comparing SHA-256 against
the Git receipt and testing restoration in a fresh directory. Record gaps
and failures in the run receipt. Keep reviewer access and publication separate.

## Research integrity

- Historical imports remain byte-preserved in the working tree or the fixed Git
  archive described by `archive/manifest.json`. The user authorized removing old
  source copies from the active tree in the 11 November code cleanup. Do not
  rewrite archived bytes or import hashes; verify the archived Git blobs. Current
  focal code belongs in `experiment/`, auxiliary readers in their maintained
  areas. Never rewrite sealed external evidence.
- Keep structural acceptance S, reference-backed association I, and selected
  decoder compatibility D separate. P checks intervention preservation.
- Recheck claims against actual artifacts before strengthening them. Textual
  summaries in this repository do not replace the excluded execution evidence.
- E5 remains a supporting tool; the audited five-condition comparison showed
  no additional rejection over the matched simple baseline or Task initialization.
- Human audit is pending. Automated audits and fresh agent builds are not human
  verification. Do not count mutations/aliases/inputs as independent models.
- Preserve negative and incomplete results. Do not claim prevalence, task
  accuracy, natural EfficientNet defects or production crashes from these data.

For imported scripts, original absolute workspace paths and external evidence
dependencies remain intentional historical facts. Do not advertise a portable,
self-contained reproduction until those prerequisites have actually been made
available and tested. Run syntax/source checks without executing experiments
unless the active task calls for execution.
