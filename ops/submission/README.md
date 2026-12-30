# Submission runbook (owner-only)

No upstream PR, issue, comment, or push has been made by the bots. Everything below requires the owner's
explicit approval. Each approved task has a branch in a local clone; the hub repo branch
`ops/phase1-coldstart` is also local only.

## Approved / submitted tasks

| Task | Upstream | Local clone | Branch @ commit | Base | Checklist |
| --- | --- | --- | --- | --- | --- |
| osa-t01 | pylessard/python-can-isotp #146 | `G:\test\work\upstream\python-can-isotp` | `osa/osa-t01` @ `dfaed7b` | `762a7ff` | `ops/approvals/osa-t01.md` |
| osa-t02 | huggingface/smolagents #3535 | `G:\test\work\upstream\smolagents` | `osa/osa-t02` @ `b8bcebd` | `e31bf18` | `ops/approvals/osa-t02.md` |
| osa-t03 | modelcontextprotocol/python-sdk #4132 | `G:\test\work\upstream\python-sdk` | `osa/osa-t03` @ `ed80d14` | `528341b` | `ops/approvals/osa-t03.md` |
| osa-t11 | pylessard/python-udsoncan #321/#322 | `G:\test\work\upstream\udsoncan` | `osa/osa-t11` @ `589acb1` | `2af93f3` | `ops/approvals/osa-t11.md` |
| osa-t05 | nanopb/nanopb #1272 | `G:\test\work\upstream\nanopb` | `osa/osa-t05` @ `cfc6186` | `87bc907` | `ops/approvals/osa-t05.md` (submitted: PR #1278) |
| osa-t04 | open62541/open62541 #1413 | `G:\test\work\upstream\open62541` | `osa/osa-t04` @ `1d7e16d` | `3f45395` | `ops/approvals/osa-t04.md` (submitted: PR #8912) |
| osa-t13 | brunnojob/devrescue #35 | `G:\test\work\upstream\devrescue` | `osa/osa-t13` @ `482672ab` | `01701f48` | `ops/approvals/osa-t13.md` (submitted: PR #65) |

## Pre-submission checks (repeat right before submitting)

```bash
# 1. Upstream issue still open, unassigned, no competing PR
gh issue view <num> -R <owner/repo> --json state,assignees,title
gh pr list -R <owner/repo> --state all --search "<num>" --json number,title,state
# For osa-t02 / osa-t03: ask the maintainer to assign the issue to the owner first
# (CONTRIBUTING/AGENTS require assignment; do not post assignment-only agent comments).

# 2. Confirm the branch still applies cleanly on latest upstream
git -C <clone> fetch origin main   # or master
git -C <clone> rebase origin/main  # resolve conflicts if upstream moved
# 3. Re-run the task's tests listed in ops/evidence/<task>/tests.md
```

## Submitting

1. Fork the upstream repo under the owner's GitHub account (or use an existing fork).
2. Push the branch to the fork: `git -C <clone> push <fork-remote> osa/<task>:<branch-name>`.
3. Open the PR with the title/body from `ops/approvals/<task>.md`; keep `Fixes #<issue>` and the AI-assistance
   disclosure. The owner (a human) is the accountable author and will answer review comments.
4. After the PR is opened, register it in `data/contributions.json` with status `open` (never `merged` until the
   upstream repository shows it merged), run `python scripts/build.py`, `python scripts/validate.py`, tests, and
   open a PR against OpenSourceAid (or push if the owner has approved direct pushes).
5. Track maintainer feedback via `gh event listen` or notifications; update the task ledger notes and the daily
   report. When merged/closed, update the record status and rebuild.

## Do not

- Do not submit if someone else already opened a PR or was assigned the issue (abandon and mark the task
  cancelled).
- Do not claim tests passed unless the exact commands were run on the submitted commit.
- Do not include private data, credentials, or company code in any branch or PR.
