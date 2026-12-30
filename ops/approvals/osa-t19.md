# Approval checklist — osa-t19

**Status: SUBMITTED — PR https://github.com/crankyoldgit/IRremoteESP8266/pull/2320 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | crankyoldgit/IRremoteESP8266 |
| Upstream issue | https://github.com/crankyoldgit/IRremoteESP8266/issues/2309 |
| Task | osa-t19 — DAIKIN128: IRac sends Dry as Cool (convertMode returns kDaikinDry) |
| Branch / commit | `osa/osa-t19` at `d7f56515` (base `1e2f0f3e`), local clone `G:\test\work\upstream\IRremoteESP8266`; fork branch `Elsa-is-My-Muse:fix/daikin128-dry-mode` |
| Diff scope | `src/ir_Daikin.cpp` (+1/-1), `test/ir_Daikin_test.cpp` (+26), `test/IRac_test.cpp` (+36) — 3 files, 63 insertions / 1 deletion |
| Developer | developer-3 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t19/review.md`) |
| Upstream PR | https://github.com/crankyoldgit/IRremoteESP8266/pull/2320 (OPEN) |
| Test evidence | `ops/evidence/osa-t19/tests.md`, `ops/evidence/osa-t19/dev-report.md` |

## Summary of the patch

- `IRDaikin128::convertMode()` maps `kDry` to `kDaikin128Dry` (1) instead of `kDaikinDry` (2, which is Cool on DAIKIN128); `toCommonMode()` already used `kDaikin128Dry`.
- Added `TestDaikin128Class.convertMode` round-trip test and `TestIRac.Daikin128DryMode` public API test.

## Verification

- WSL Ubuntu 22.04 g++ 11.4: `make -C test run-ir_Daikin` 149/149, `run-IRac` 87/87, cpplint 0 errors.
- New tests fail on base (`1e2f0f3e`) and pass on HEAD; issue #2309 open/unassigned, no competing PR.
- Pre-existing unrelated IRDaikin128 fan-speed constant mismatch left out of scope.

## AI / contribution policy check

- `.github/CONTRIBUTING.md` has no AI prohibition; no assignment gate; PR references issue and includes unit tests. PR discloses AI assistance and human ownership.

## Follow-up

- Track https://github.com/crankyoldgit/IRremoteESP8266/pull/2320 for maintainer feedback; update `data/contributions.json` status when merged/closed.
