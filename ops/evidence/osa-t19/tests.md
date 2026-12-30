# osa-t19 independent verification · DAIKIN128 Dry mode · #2309

Verdict: **PASS**

Verified 2026-12-30 by an independent tester (read-only against the repository; no tracked files modified, no commit/push/PR/comment).

## 1. Repository state

- Repo: `G:/test/work/upstream/IRremoteESP8266`, branch `osa/osa-t19`.
- `git status --porcelain`: empty (clean tree; `lib/googletest` is gitignored).
- `HEAD` = `d7f565158d10caaabd08d1a79b70e7d0320f91fd` (matches required commit).
- `git diff --stat 1e2f0f3e..HEAD`: 3 files changed, 63 insertions(+), 1 deletion(-)
  (`src/ir_Daikin.cpp` 1 line, `test/ir_Daikin_test.cpp` +26, `test/IRac_test.cpp` +36).

## 2. Issue #2309 status (gh api, read-only)

- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2309`: `state: open`, `assignees: []`, `comments: 0`, `labels: []`, `created_at: 2026-12-06T23:21:05Z`, `updated_at: 2026-12-06T23:21:05Z`.
- Comments count: 0.
- Timeline events filtered for `cross-referenced|assigned|connected|commented`: none.
- Competing PRs: `gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search 'DAIKIN128 OR convertMode OR kDaikin128Dry OR 2309'` → no results.
- Matches the dev report's preflight.

## 3. Test execution (independent, fresh copy)

Setup: fresh copy of the working tree (excluding `.git`, including the already-present `lib/googletest` from googletest `v1.12.x`) to WSL2 Ubuntu 22.04 path `~/osa-t19-verify`. SHA-256 of the three changed files in the WSL copy equals the repo files (parity confirmed).

Commands (in WSL, `~/osa-t19-verify`):

| Command | Result |
|---|---|
| `make -j16 -C test run-ir_Daikin` | **149/149 passed**, exit 0 |
| `make -j16 -C test run-IRac` | **87/87 passed**, exit 0 |
| `./test/ir_Daikin_test --gtest_filter="TestDaikin128Class.convertMode"` | **1/1 passed** |
| `./test/IRac_test --gtest_filter="TestIRac.Daikin128DryMode"` | **1/1 passed** |
| `./test/IRac_test --gtest_filter="TestIRac.Daikin128*"` | **2/2 passed** |

Total new tests confirmed passing: 2/2. Full suites: 149 + 87 = 236 tests, 236 passed, 0 failed.

## 4. cpplint

From repo root (Windows Python 3.13.7, cpplint 2.0.2), per dev report / Lint workflow:

`python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp src/ir_Daikin.cpp test/ir_Daikin_test.cpp test/IRac_test.cpp`

Output: "Done processing" for all three files, exit 0, 0 errors/warnings.

Note: `make -C test run-cpplint` was not used because the WSL environment has no cpplint module; the equivalent direct cpplint invocation from the dev report was used instead.

## 5. Red check (base source, outside repo)

Copied the WSL build tree to `~/osa-t19-red`, replaced only `src/ir_Daikin.cpp` with `git show 1e2f0f3e:src/ir_Daikin.cpp` (base version), keeping the HEAD test files, and rebuilt `ir_Daikin_test` and `IRac_test` (build exit 0). No repo files were touched.

- `TestDaikin128Class.*`: **15 passed, 1 failed** — `TestDaikin128Class.convertMode` fails at `test/ir_Daikin_test.cpp:2779` (expected `kDaikin128Dry` = 1, got `kDaikinDry` = 2) and `:2792` round-trip returns the wrong stdAc mode. Full `ir_Daikin_test`: 148/149 passed.
- `TestIRac.Daikin128*`: **1 passed, 1 failed** — `TestIRac.Daikin128DryMode` fails at `test/IRac_test.cpp:415` with `Mode: 2 (Cool)` instead of `Mode: 1 (Dry)`. Full `IRac_test`: 86/87 passed.

So both new tests fail on base and pass on HEAD. (Confirms review note: base returned `kDaikinDry` = decimal 2, not `03`; minor doc typo in dev-report.md:68 only.)

## 6. Diff correctness

- `src/ir_Daikin.cpp:2620`: `kDry` now returns `kDaikin128Dry` (`0b00000001` = 1, `src/ir_Daikin.h:565`). Previously returned `kDaikinDry` (`0b010` = 2, `src/ir_Daikin.h:142`), which aliases `kDaikin128Cool` (`0b00000010` = 2, `src/ir_Daikin.h:566`). Reverse `toCommonMode()` (`src/ir_Daikin.cpp:2633`) already maps `kDaikin128Dry → kDry`. Other modes consistent.
- `test/ir_Daikin_test.cpp`: new `TestDaikin128Class.convertMode` checks all five native constants and round-trips each stdAc mode; `toCommonMode(convertMode(x)) == x` holds for Auto/Cool/Heat/Dry/Fan.
- `test/IRac_test.cpp`: new `TestIRac.Daikin128DryMode` calls `irac.daikin128(...)` (the helper invoked by `IRac::sendAc()` case `DAIKIN128` at `src/IRac.cpp:3250`), asserts the Dry string, decodes the simulated IR frame, checks protocol `DAIKIN128` / `kDaikin128Bits` / decoded string, and asserts `decodeToState()` yields `kDry`.
- Out-of-scope pre-existing observation (unchanged from base): `IRDaikin128::convertFan(kMin)` returns `kDaikinFanQuiet` (11) while `setFan`/`toString` expect `kDaikin128FanQuiet` (9); unrelated to #2309 and not introduced by this patch.

## 7. Limits

- Only `ir_Daikin_test` and `IRac_test` were built/run; the full ~60-file test suite and ESP8266/Arduino builds were not run (change is 1 line in an already-compiled protocol; lint clean).
- googletest was the pre-fetched `v1.12.x` tree already in `lib/googletest` (gitignored); no network bootstrap was performed.
- No hardware testing.
