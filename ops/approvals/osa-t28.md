# Approval checklist — osa-t28

**Status: AWAITING OWNER / HUMAN ACTION — Codex APPROVE on `9e490ddb`; tests PASS; EVerest policy requires a human-written PR description and human verification before submission.**

| Field | Value |
| --- | --- |
| Upstream repo | EVerest/EVerest |
| Upstream issue | https://github.com/EVerest/EVerest/issues/3726 |
| Task | osa-t28 — libocpp ChangeConfiguration accepts SupplyVoltage=0 causing FLT_MAX/0W |
| Branch / commit | `osa/osa-t28` at `9e490ddb` (base from dev report), local clone `G:\test\work\upstream\EVerest`; fork branch `Elsa-is-My-Muse/everest-core:fix/supply-voltage-zero` (pushed) |
| Diff scope | See `ops/evidence/osa-t28/dev-report.md` (v16 config backends/schemas + profile schedule guard + tests) |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t28/review.md`); optional hardening for simultaneous negative voltage + phase count |
| Test evidence | `ops/evidence/osa-t28/tests.md`, `dev-report.md` |
| Upstream PR | Not opened yet — human prerequisite below |

## Summary of the patch

- Rejects nonpositive `SupplyVoltage` in both OCPP 1.6 config backends and schemas; defensively guards `supply_voltage <= 0` in `convert_intermediate_into_schedule()` so no division by zero/FLT_MAX/0W; adds focused tests (5 tests fail on baseline, pass with fix).

## Verification

- WSL Ubuntu 22.04: focused 5/5, broader 368 passed/3 skipped, composite 24 passed/1 skipped, full `libocpp_unit_tests` 2171 passed/9 skipped/0 failed (2180 total).
- Baseline build fails all 5 focused tests with exact issue symptoms.
- DCO `Signed-off-by` in commit; issue open/unassigned/0 comments; new unrelated PR #3729 touches two same v16 files but different conformance scope.

## Human prerequisite before submission (EVerest policy)

- EVerest `AGENTS.md` / `contributing.rst`: contribution must be reviewed and verified by a human contributor; AI-generated contributions require a human-written PR description and human accountability. A human must review the diff, write the PR description/commit/PR actions, and decide whether to submit (or coordinate with #3729).

## Follow-up

- Draft PR material for the human to rewrite: `ops/submission/pr-bodies/osa-t28-everest-3726.md`.
- If owner approves and submits: open PR from `Elsa-is-My-Muse:fix/supply-voltage-zero` against `main` with a human-written description, then register in `data/contributions.json`.
