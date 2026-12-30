# Approval checklist — osa-t22

**Status: SUBMITTED — PR https://github.com/crankyoldgit/IRremoteESP8266/pull/2322 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | crankyoldgit/IRremoteESP8266 |
| Upstream issue | https://github.com/crankyoldgit/IRremoteESP8266/issues/2313 |
| Task | osa-t22 — HITACHI_AC1 setFan ignores speed in Heat/Fan modes |
| Branch / commit | `osa/osa-t22` at `55832119` (base `1e2f0f3e`), local clone `G:\test\work\upstream\IRremoteESP8266-t22`; fork branch `Elsa-is-My-Muse:fix/hitachi-ac1-fan-speed` |
| Diff scope | `src/ir_Hitachi.cpp` (+7/-2), `test/ir_Hitachi_test.cpp` (+31), `test/IRac_test.cpp` (+62) — 3 files, 98 insertions / 2 deletions |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t22/review.md`) |
| Upstream PR | https://github.com/crankyoldgit/IRremoteESP8266/pull/2322 (OPEN) |
| Test evidence | `ops/evidence/osa-t22/tests.md`, `ops/evidence/osa-t22/dev-report.md` |

## Summary of the patch

- `IRHitachiAc1::setFan()` now stores Low/Medium/High in Heat/Fan modes (Auto/unknown falls back to Low); other modes unchanged.
- Added Hitachi and IRac regression tests; new tests fail on unpatched source.

## Verification

- WSL Ubuntu 22.04 g++ 11.4, googletest v1.12.1: `run-ir_Hitachi` 68/68, `run-IRac` 87/87; cpplint exit 0.
- Issue #2313 open/unassigned/0 comments, no competing PR. Full suite/Arduino builds not run.

## Follow-up

- Track https://github.com/crankyoldgit/IRremoteESP8266/pull/2322 for maintainer feedback; update `data/contributions.json` status when merged/closed.
