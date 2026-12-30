## Summary

Phase 1 cold-start operations for OpenSourceAid: team model, persistent task ledger, research pool, evidence trail, and registration of two new verified upstream PRs.

### Highlights

- **Team & operations** (`ops/team.json`, `ops/README.md`, `scripts/ops.py`, `tests/test_ops.py`): 10-role team model (Manager ×1, Scout ×2, Developer ×3, Documenter, Tester, Reviewer, Registrar) with permissions, handoff, failure policy, concurrency rules; stdlib task ledger with lifecycle states, leases, `repo#issue` de-duplication, bounded retries and daily reports (11 new tests).
- **Research pool** (`ops/candidates.json`): 100 candidate projects with GitHub API evidence, 30 deep evaluations (unclaimed issues, competing PRs, AI policies, feasibility) and a 10-task shortlist.
- **Verified contributions registered** (`data/contributions.json`, generated stats):
  - `pylessard/python-can-isotp#168` — ISO-TP `recv()` waits for an in-progress reception (open; reviewed by Codex).
  - `pylessard/python-udsoncan#323` — UDS response code classification fixes for #321/#322 (open; reviewed by Codex).
  - Existing records unchanged (LocalDoc #19 merged, pegainfer #1385 open).
- **Task ledger, evidence and approval checklists** (`ops/tasks.json`, `ops/evidence/`, `ops/approvals/`, `ops/submission/`): every task has reproduction, test commands/results, independent Codex review and an owner approval checklist; upstream write actions are gated on owner approval.

### Not included / still pending

- `smolagents#3535`: fix prepared and approved, PR held until a maintainer assigns the issue (upstream policy); interest comment posted.
- `modelcontextprotocol/python-sdk#4132`: fix prepared and approved, held until a maintainer assigns the issue or adds `help wanted` (upstream policy forbids agent assignment comments).
- `osa-t06` cancelled (transient upstream CI failures, not reproducible); `osa-t04/05/07/08/09/10` remain ready with noted blockers.

### Verification

- `python scripts/validate.py`, `python scripts/build.py --check`, `python -m unittest discover -s tests` (28 tests OK).
- Each upstream patch has task-specific test evidence in `ops/evidence/<task>/tests.md` and an independent Codex review in `ops/evidence/<task>/review.md`.
