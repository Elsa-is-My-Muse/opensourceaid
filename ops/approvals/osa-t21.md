# Approval checklist — osa-t21

**Status: SUBMITTED — PR https://github.com/crankyoldgit/IRremoteESP8266/pull/2321 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | crankyoldgit/IRremoteESP8266 |
| Upstream issue | https://github.com/crankyoldgit/IRremoteESP8266/issues/2312 |
| Task | osa-t21 — TCL112AC Quiet cannot be turned off via IRac |
| Branch / commit | `osa/osa-t21` at `1e9dbbd1` (base `1e2f0f3e`), local clone `G:\test\work\upstream\IRremoteESP8266-t21`; fork branch `Elsa-is-My-Muse:fix/tcl112ac-quiet-off` |
| Diff scope | 6 files in `src/` and `test/` (+268/-11) |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (GZ055BE1 normal-frame model forced); round 2: **APPROVE** on `1e9dbbd1` (`ops/evidence/osa-t21/review-round2.md`) |
| Upstream PR | https://github.com/crankyoldgit/IRremoteESP8266/pull/2321 (OPEN) |
| Test evidence | `ops/evidence/osa-t21/tests.md`, `ops/evidence/osa-t21/dev-report.md` |

## Summary of the patch

- Added `IRTcl112Ac::setQuiet(bool on, bool prev)` transition handling and previous-state propagation from `IRac::sendAc`, enabling Quiet off through `IRac`.
- Fixed GZ055BE1 normal-frame model preservation after Quiet transitions (stateReset byte-12 bit, no forced `isTcl = true`), keeping default TCL/TAC09CHSD behavior.
- Added GoogleTest coverage for two-frame Quiet transitions, GZ055BE1 model 2 decode at offset 229, stateless behavior, and existing expectations.

## Verification

- WSL Ubuntu 22.04 g++ 11.4: `run-ir_Tcl` 25/25, `run-IRac` 88/88, `run-ir_Teknopoint` 3/3; cpplint clean.
- New tests fail against pre-fix code; no hardware testing.

## Follow-up

- Track https://github.com/crankyoldgit/IRremoteESP8266/pull/2321 for maintainer feedback; update `data/contributions.json` status when merged/closed.
