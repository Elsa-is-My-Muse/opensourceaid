# osa-t09 dev report — EVerest/EVerest issue #1136 "PowerMeter: list supported measurements"

## Status: STOPPED in pre-flight — existing open competing PR #2936 claims/fixes the issue

No branch was created, no clone was made, no code was changed or committed, and nothing was
written upstream (no comments, labels, assignments, pushes or PRs).

## 1. Issue verification (2026-12-30)

Command:

```
gh api repos/EVerest/EVerest/issues/1136
```

Result:
- Title: "Improve PowerMeter so that it can list out the supported measurements"
- URL: https://github.com/EVerest/EVerest/issues/1136
- `state`: `open`, `closed_at: null`, not locked
- `assignees: []` (issue itself is not assigned)
- `labels`: `enhancement`, `help wanted`; type `Feature`
- reporter: `mlitre`, created `2025-04-17T09:00:48Z`, updated `2026-09-26T08:47:46Z`
- `comments: 1`
- Body asks for an additional interface / manifest `supported_measurements` provide so the
  list of supported measurands can be set and synchronized, most likely in `GenericPowerMeter`.

### Comments

Command: `gh api repos/EVerest/EVerest/issues/1136/comments`

- One comment, `Tarekchehahde`, `2026-09-26T08:47:46Z`:
  > Opened a PR that adds `Capabilities.supported_measurements` and has GenericPowermeter
  > publish the list from its register model on start-up:
  > https://github.com/EVerest/EVerest/pull/2936

### Timeline

Command: `gh api repos/EVerest/EVerest/issues/1136/timeline`

- `labeled` enhancement `2025-04-17`; `issue_type_added` Feature; `labeled` help wanted
  `2025-04-17`; added to project v2 and project status changes by `Pietfried`
  (`2025-08-12`, `2025-10-21`).
- `cross-referenced` event on `2026-09-26T08:47:34Z`: PR **#2936**
  "feat(powermeter): publish supported measurements" by `Tarekchehahde`,
  body states `Fixes #1136`.
- `commented` by `Tarekchehahde` (the comment above).
- No `closed`, `assigned` or `unlabeled` events on the issue itself.

## 2. Competing PR verification

Commands:

```
gh api repos/EVerest/EVerest/pulls/2936 --jq '{number,title,state,merged,merged_at,draft,created_at,updated_at,closed_at,mergeable,mergeable_state,comments,commits,additions,deletions,changed_files,head:.head.label,base:.base.label}'
gh api repos/EVerest/EVerest/pulls/2936/reviews --jq '.[] | {user:.user.login,state,submitted_at,body:(.body[0:300])}'
gh api repos/EVerest/EVerest/pulls/2936/commits --jq '.[] | {sha:.sha[0:10],date:.commit.author.date,msg:.commit.message}'
gh pr checks 2936 --repo EVerest/EVerest
gh search prs --repo EVerest/EVerest "1136" --json number,title,state,url,author
gh search prs --repo EVerest/EVerest "supported_measurements" --json number,title,state,url,author
gh search prs --repo EVerest/EVerest "powermeter" --state open --json number,title,author,createdAt,url
```

Result for PR #2936:
- URL: https://github.com/EVerest/EVerest/pull/2936
- `state`: `open`, `merged: false`, `closed_at: null`, not draft
- head: `Tarekchehahde:fix/issue-1136-powermeter-supported-measurements`, base `main`
- created `2026-09-26T08:47:33Z`, updated `2026-11-09T07:25:20Z`
- 2 commits, 19 changed files, +419 / -42
- `mergeable: false`, `mergeable_state: dirty` (needs rebase/conflict resolution, but still open)
- Commits:
  1. `1491d03952` `2026-09-26` — `feat(powermeter): publish supported measurements`
     (adds `Capabilities.supported_measurements`, `GenericPowermeter` publishes list from
     register model on start-up)
  2. `48d4c51af1` `2026-11-08` — `fix(powermeter): rename measurement terminology to measurand`
     (addresses review feedback: `Measurement` -> `Measurand`,
     `supported_measurements` -> `supported_measurands`, generated API/codecs/docs/hash updates)
- Review: `barsnick`, `CHANGES_REQUESTED`, `2026-09-30T09:13:15Z`:
  "My impression is that the word \"measurand\" is the term mostly used ... You also need to
  re-clang-format your code to pass the CI." The author pushed a follow-up commit on
  `2026-11-08` addressing the terminology feedback, so the PR is actively maintained.
- PR timeline: assigned to `mlitre` by `Pietfried` on `2026-09-29`; labeled
  `documentation`, `enhancement`, `post-release`, `interfaces`, `AsyncAPI`,
  `HardwareDrivers`, `size/L`; one bot comment from `codacy-production` (28 medium UnusedCode
  alerts, `2026-10-27`); last labeling event `2026-11-09`.
- Checks: only `label pr` pass (no build/test checks currently attached to the PR).

Other searches:
- `gh search prs --repo EVerest/EVerest "1136"` → only PR #2936 (open).
- `gh search prs --repo EVerest/EVerest "supported_measurements"` → `[]`.
- Open powermeter PRs include #2965 (`feat(powermeter_consumer_API): add consumer API module
  for powermeter`, unrelated to listing supported measurements) and #2505
  (`Add RsModDefMeter`, unrelated); PR #2936 is the only PR implementing #1136.

## 3. Policy verification

- `CONTRIBUTING.md` delegates to `docs/source/project/contributing.rst`.
- `AGENTS.md` / `CLAUDE.md` exist in the repo root and describe agent build/test mechanics
  and point to `docs/source/project/contributing.rst` for contributor and AI policy.
- `docs/source/project/contributing.rst` section "AI-generated Contributions": EVerest aligns
  with the Linux Foundation position on generative AI; "Every contribution must be reviewed
  and verified by a human contributor prior to submission." No outright prohibition, but the
  contribution must be human-reviewed; it also requires tests/docs, license headers, DCO
  sign-off, and linking an issue in `Ready` status for feature PRs.
- PR template (`.github/pull_request_template.md`) requires a human-written description and
  DCO sign-off and confirmation the contribution docs were read.
- Policy does not forbid the task outright, but the pre-flight rule on competing PRs is
  decisive here.

## 4. Stop decision

Per the task's pre-flight rule: "If the issue is assigned/claimed, has a competing PR, or
AI policy forbids this, stop and report why."

Issue #1136 has an open, non-draft, actively maintained competing PR #2936 whose body says
`Fixes #1136` and which implements exactly the requested feature (adds the supported
measurements/measurands list to the powermeter `Capabilities` and publishes it from
`GenericPowermeter`). The issue author `mlitre` is assigned on the PR. Implementing a
parallel change would duplicate/conflict with the existing work and violate the pre-flight
condition.

Therefore work stopped before creating a branch or modifying any code.

## 5. Branch / commit / changed files

- Branch: none created (`osa/osa-t09` not created).
- Commit: none.
- Changed repository files: none.
- Hub file written: `G:/test/opensourceaid/ops/evidence/osa-t09/dev-report.md` (this report).

## 6. Commands not run / unverified

- No clone was performed (`G:/test/work/upstream/EVerest` does not exist); not needed given
  the stop decision.
- No build, tests, formatting, or lint were run; no implementation was attempted.
- Upstream API state was observed at `2026-12-30` (local time); PR #2936 could change after
  this report. Its `mergeable_state` is `dirty` (merge conflicts), which a maintainer/author
  would need to resolve, or the PR may be closed/abandoned later, at which point the issue
  could be reconsidered.
