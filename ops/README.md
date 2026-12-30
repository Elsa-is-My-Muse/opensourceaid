# OpenSourceAid operations — Phase 1 cold start

This directory holds the volunteer team's operating model and persistent task
ledger. It is deliberately stdlib-only and lives next to `scripts/`, so it can be
validated and tested like the rest of the hub.

| File | Purpose |
| --- | --- |
| `team.json` | The 10 team roles (Manager ×1, Scout ×2, Developer ×3, Documenter ×1, Tester ×1, Reviewer ×1, Registrar ×1): responsibilities, permissions, inputs/outputs, dependencies, handoff format, failure policy and concurrency rules. |
| `tasks.json` | Persistent task ledger: status, owner, lease, retry count, dependencies, evidence, approval record. |
| `candidates.json` | Research pool (100 candidate projects) and deep evaluations (30). |
| `approvals/` | Human approval checklist per upstream PR (created before any submission). |
| `evidence/` | Test and review evidence per task (commands, outputs, versions). |
| `reports/` | Daily report (`daily-YYYY-MM-DD.md`). |

## Role summary

| Role | Count | Model | May write | Must not |
| --- | ---: | --- | --- | --- |
| Manager | 1 | deepseek-flash[1m] | `ops/tasks.json`, reports, approval checklists | push/comment upstream; mark done without evidence |
| Scout A (embedded & industrial) | 1 | deepseek-flash[1m] | candidate records | edit code; contact maintainers |
| Scout B (dev tools & AI agent tools) | 1 | deepseek-flash[1m] | candidate records | edit code; contact maintainers |
| Developer 1–3 | 3 | deepseek-flash[1m] | files in the task worktree | `git push`; open PRs; use private data/credentials |
| Documenter | 1 | deepseek-flash[1m] | docs in task worktree, approval checklists | cosmetic/typo-only PRs |
| Tester | 1 | deepseek-flash[1m] | test evidence | edit the patch under test; call SKIP a PASS |
| Reviewer | 1 | Codex `gpt-6.3-astra` (Claude fallback) | review report | edit the patch under review |
| Registrar | 1 | deepseek-flash[1m] | `data/contributions.json` + generated files | mark open PRs merged; invent statistics |

Full definitions (including inputs, dependencies, handoff and failure policy) are
in `team.json`.

## Task lifecycle

`pending → ready → in_progress → testing → review → awaiting_owner_approval → done`

Side exits: `blocked` (needs a decision or an unavailable environment), `failed`
(retries exhausted), `cancelled`. Only `in_progress` or later states can be
claimed; every transition is checked by `scripts/ops.py`.

```bash
python scripts/ops.py validate
python scripts/ops.py add --id osa-0001 --title "..." --kind development \
  --role developer-1 --repo owner/project --issue 42 --priority 1
python scripts/ops.py claim --id osa-0001 --owner developer-1
python scripts/ops.py update --id osa-0001 --status testing --evidence ops/evidence/osa-0001/tests.md
python scripts/ops.py retry --id osa-0001 --reason "upstream test fails on Windows"
python scripts/ops.py next --role developer-1
python scripts/ops.py daily --write
```

## Failure handling and retry

- Every task allows at most **3 automatic retries** (`max_retries: 3`).
  `ops.py retry` refuses a fourth attempt; the task must then be marked `failed`
  and escalated to the Manager and owner.
- Retries record the reason in the task notes, so a resumed session can see why
  an attempt failed.
- A task that cannot reproduce the issue, cannot build locally, or hits a
  rate limit is set `blocked` (not `failed`) with the exact error, and resumed
  when the blocker clears.
- Orca worker failures follow the Orca recovery guidance: inspect the dispatch
  first, never blind-rerun a start, and never automatically retry an upstream
  write action.
- Upstream write actions (PR, issue, comment, label) are outside the retry
  system entirely: they require a recorded owner approval and are performed by
  the owner or after explicit approval.

## Handoff contract

Each handoff carries the task id, upstream repo/issue, branch
`osa/<task-id>`, artifact paths, exact verification commands and their output,
and a list of what was **not** verified. Handoffs are recorded as task notes
(`ops.py update --note ... --evidence ...`) so they survive interruption.

## Concurrency and conflict handling

- Maximum **10 active tasks** (`concurrency_rules.max_active_tasks`) and **4 concurrent worker agents** (`runtime.max_concurrent_bots`) — both in `team.json`; the task cap is enforced by `ops.py validate`.
- One owner role per task; leases default to 120 minutes and can be reclaimed by
  the Manager with an audit note.
- One task, one branch (`osa/<task-id>`), one isolated worktree/checkout; two
  developers never edit the same task branch.
- De-duplication key is `repo#issue` (or `repo#pr`), case-insensitive, checked
  against all active/reserved tasks and `data/contributions.json`. A second task
  for the same upstream issue is refused by `ops.py add`.
- Shared generated files (`data/contributions.json`, `CONTRIBUTIONS.md`,
  `HALL_OF_FAME.md`, `docs/data.json`, `docs/badges/`) are written only by the
  Registrar, one task at a time, always followed by
  `python scripts/validate.py`, `python scripts/build.py --check` and the test
  suite.
- Before working a candidate task, check the upstream issue's assignees, recent
  comments and linked PRs; if someone is already on it, cancel the task instead
  of duplicating work.

## Approval gate

No upstream PR, issue, comment, or announcement is sent without the owner's
explicit approval. The Documenter/Manager produce `ops/approvals/<task-id>.md`
containing: upstream link, proposed PR title/body, the exact diff summary,
reproduction steps, test commands and output, review verdict, AI-policy check,
and the residual risks. Submitting is a separate, owner-approved step; a
submitted PR is never counted as merged until the upstream repository shows it
merged.
