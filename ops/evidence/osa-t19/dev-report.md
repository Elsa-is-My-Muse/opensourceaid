# osa-t19 dev report — crankyoldgit/IRremoteESP8266 issue #2309

Report written 2026-12-30T15:33Z (local 23:33 CST). All GitHub reads were done via `gh` 2.108.0; no upstream comments, labels, assignments, pushes or PRs were made.

## 1. Issue / policy verification (pre-flight, before coding)

- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2309`:
  `state: open`, `assignees: []`, `comments: 0`, `labels: []`, `created_at: 2026-12-06T23:21:05Z`, `updated_at: 2026-12-06T23:21:05Z`.
- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2309/comments`: empty.
- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2309/timeline --paginate` (filtered for `cross-referenced|assigned|connected|commented`): empty string — no linked PR, no claim.
- Issue body confirms: "master at 1e2f0f3 (23 Aug 2026)", `IRDaikin128::convertMode()` maps `kDry` to `kDaikinDry` (2) instead of `kDaikin128Dry` (1); reverse `toCommonMode()` already uses `kDaikin128Dry`; suggested one-line fix; notes no existing test covers the mapping.
- Competing PR check:
  - `gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search "DAIKIN128 OR convertMode OR kDaikin128Dry OR 2309"` → 0 results.
  - `gh search prs --repo crankyoldgit/IRremoteESP8266 "2309"` → only unrelated merged PR #816 ("Experimental detailed support for Daikin 176 bits").
- Sibling issues filed by the same reporter are separate and out of scope here: #2310 (TOSHIBA_AC), #2311 (HITACHI_AC296), #2312 (TCL112AC), #2313 (HITACHI_AC1) — all open, unassigned, 0 comments; none touches DAIKIN128.
- Repo default branch `master`, HEAD at clone time `1e2f0f3e` (matches the version quoted in the issue), last push `2026-08-23T12:23:51Z`, not archived.
- Policy: read `.github/CONTRIBUTING.md`. It is explicitly "guidelines, not rules"; asks for unit tests covering the change, passing CI (unit tests, cpplint, compilation), referencing issues in commit/PR text, first commit-message line ≤ 72 chars, files ending in newline, C++98-friendly portable code. No AI-assistance clause found (grep for `assisted|generative|llm|artificial|chatgpt|copilot|claude|disclos` in `.github/CONTRIBUTING.md`, repo READMEs → no matches). No `AGENTS.md`, no `.github/pull_request_template.md` (only `.github/ISSUE_TEMPLATE/problem-report.md`). No issue-assignment gate.
- Conclusion: clean, unclaimed, no policy blocker → proceeded.

## 2. Branch / commit

- Clone: `git clone https://github.com/crankyoldgit/IRremoteESP8266.git G:/test/work/upstream/IRremoteESP8266` (full clone, `master` @ `1e2f0f3e`).
- Branch: `osa/osa-t19` created from `master`.
- Commit: `d7f565158d10caaabd08d1a79b70e7d0320f91fd` — "DAIKIN128: Fix IRDaikin128::convertMode() mapping for Dry" (body references `Fixes #2309`).
- Author identity: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (via `git -c`, matching prior osa work). No AI attribution trailer (repo policy does not require one; task said not to add unless required).
- Not pushed; no fork; no PR; no GitHub comments. Hub files untouched (only this report and logs written under `ops/evidence/osa-t19/`).

## 3. Changed files (3 files, +63 / −1)

1. `src/ir_Daikin.cpp` (1 line):
   ```diff
   @@ -2617,7 +2617,7 @@ uint8_t IRDaikin128::convertMode(const stdAc::opmode_t mode) {
   -    case stdAc::opmode_t::kDry: return kDaikinDry;
   +    case stdAc::opmode_t::kDry: return kDaikin128Dry;
   ```
   `kDaikinDry` = `0b010` (2) is the DAIKIN 280-bit constant; for DAIKIN128 `0b10` (2) is `kDaikin128Cool` and `kDaikin128Dry` = `0b00000001` (1). The reverse `IRDaikin128::toCommonMode()` (line 2633) already mapped `kDaikin128Dry → kDry`.
2. `test/ir_Daikin_test.cpp` (+26): new `TEST(TestDaikin128Class, convertMode)` after `OperatingMode`, asserting the full `convertMode()` table (Auto/Cool/Heat/Dry/Fan) and a `toCommonMode(convertMode(x)) == x` round-trip for each stdAc mode.
3. `test/IRac_test.cpp` (+36): new `TEST(TestIRac, Daikin128DryMode)` after the existing `Daikin128` test. Calls `irac.daikin128(&ac, true, kDry, 25, kHigh, kAuto, false, false, false, false, -1, -1)` (the same helper `IRac::sendAc` dispatches to for `DAIKIN128`), asserts `ac.toString()` contains `Mode: 1 (Dry)`, decodes the emitted IR with `IRrecv::decode` and checks `DAIKIN128`/`kDaikin128Bits`, checks `IRAcUtils::resultAcToString()` matches, and checks `IRAcUtils::decodeToState()` yields `r.mode == stdAc::opmode_t::kDry`.

### Adjacent mappings checked (no code change)

- `IRDaikin128::convertMode()` other cases: Cool→`kDaikin128Cool` (2), Heat→`kDaikin128Heat` (8), Fan→`kDaikin128Fan` (4), default→`kDaikin128Auto` (10); `toCommonMode()` reverses all four plus default→kAuto. Consistent.
- The other Daikin class mode converters (`IRDaikinESP` line 485 `kDaikinDry`, `IRDaikin176` `kDaikin176Dry`, `IRDaikin64` `kDaikin64Dry`) are unaffected and unchanged.
- **Out-of-scope observation (pre-existing on master, left untouched):** `IRDaikin128::convertFan(stdAc::fanspeed_t::kMin)` returns `kDaikinFanQuiet` (0x0B, 11) and `toCommonFanSpeed()` matches `kDaikinFanQuiet`, whereas `setFan()`, `getQuiet()` and `toString()` use `kDaikin128FanQuiet` (0x09, 9). So `convertFan(kMin)` falls into `setFan()`'s default (Auto) unless `setQuiet(true)` is also passed (which is why existing `TestIRac.Daikin128` passes: it sets Quiet=true). This looks like a similar copy-paste bug but is outside #2309; recommend a separate issue/PR.

## 4. Build / test environment and exact commands

Host: Windows 11; repo at `G:/test/work/upstream/IRremoteESP8266`. Builds/tests ran in WSL2 Ubuntu 22.04 (`g++ 11.4.0`, GNU Make 4.3).

### Googletest bootstrap (deviation to note)

- Attempted `make -C test install-googletest` in WSL. Its `git clone -b v1.12.x https://github.com/google/googletest.git ../lib/googletest` was extremely slow over the network (~11 MB after 7.5 min, still not complete), so it was stopped.
- Substituted the equivalent source archive: `curl -sL -o lib/gtest.tar.gz https://github.com/google/googletest/archive/refs/heads/v1.12.x.tar.gz` (same `v1.12.x` branch) and extracted it into `lib/googletest/` (which is gitignored via `lib/googletest/` in `.gitignore`; `git status` stayed clean apart from the 3 source files). No other change to the test harness.

### Build location

- The working tree (excluding `.git`, including the extracted `lib/googletest`) was copied to WSL-native `~/osa-t19-build` for build speed:
  `tar --exclude=./.git -cf - . | (cd ~/osa-t19-build && tar -xf -)`.
- Parity of the tested sources with the committed repo working tree was verified with `cmp` for all three changed files after committing → all `same`.
- Driver scripts: `G:/test/work/scripts-osa-t19/red_green.sh`, `full_tests.sh`, `parity.sh`.

### Red run (test code present, `src/ir_Daikin.cpp` line 2620 reverted to `kDaikinDry`)

Command: `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t19/red_green.sh red`
(which runs `make -j16 -C test ir_Daikin_test IRac_test`, then runs the binaries). Full output: `ops/evidence/osa-t19/red.log`.

- `./test/ir_Daikin_test --gtest_filter='TestDaikin128Class.*'` → **15 passed, 1 failed**:
  `TestDaikin128Class.convertMode`: `IRDaikin128::convertMode(stdAc::opmode_t::kDry)` expected `kDaikin128Dry` (01) but got `03` (i.e. binary `10` = `kDaikin128Cool`); round-trip `toCommonMode(convertMode(kDry))` got `kCool` instead of `kDry`.
- `./test/IRac_test --gtest_filter='TestIRac.Daikin128*'` → **1 passed, 1 failed**:
  `TestIRac.Daikin128DryMode`: expected `"… Mode: 1 (Dry) …"`, got `"… Mode: 2 (Cool) …"` (the exact symptom in #2309).
- Full binaries in red: `ir_Daikin_test` 148/149 (only new convertMode test fails), `IRac_test` 86/87 (only new Daikin128DryMode test fails).

### Green run (with fix, `kDaikin128Dry`)

Command: `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t19/red_green.sh green`. Full output: `ops/evidence/osa-t19/green.log`.

- `./test/ir_Daikin_test --gtest_filter='TestDaikin128Class.*'` → **16/16 passed** (includes `TestDaikin128Class.convertMode`), exit 0.
- `./test/IRac_test --gtest_filter='TestIRac.Daikin128*'` → **2/2 passed** (includes `TestIRac.Daikin128DryMode`), exit 0.
- Full `./test/ir_Daikin_test` → **149/149 passed**, exit 0.
- Full `./test/IRac_test` → **87/87 passed**, exit 0 (re-run 3× plus isolated `TestIRac.Daikin160`, all pass — see `ops/evidence/osa-t19/full-tests.log`).
- Compiler flags: `-g -Wall -Wextra -Werror -pthread -std=gnu++11 -DUNIT_TEST -D_IR_LOCALE_=en-AU` (no warnings/errors; `-Werror` clean).

### cpplint (matches `.github/workflows/Lint.yml`)

- `python -m pip install cpplint` → cpplint 2.0.2 (Windows Python 3.13).
- From repo root (picks up `CPPLINT.cfg`: `linelength=80`, `filter=-whitespace/indent_namespace`):
  `python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp src/ir_Daikin.cpp test/ir_Daikin_test.cpp test/IRac_test.cpp`
  → "Done processing" for all three, exit 0, 0 errors/warnings.

## 5. Unverified items / gaps

- No hardware testing (issue is host-only; no IR hardware available).
- Only `ir_Daikin_test` and `IRac_test` were built/run; the full `make -C test run` across all ~60 test files and the Arduino/ESP8266 platform compile (`Build.yml`) were not run locally (unrelated protocol files untouched; cpplint clean).
- googletest was obtained from the `v1.12.x` branch tarball rather than the repo's `make -C test install-googletest` git clone (same upstream branch; clone was too slow on this network).
- Tests were executed in the WSL-native copy `~/osa-t19-build` (byte-identical for the changed files), not in-place under `G:/test/...` (9p filesystem).
- `IRac::sendAc()` itself was not called in the new test; the test calls `IRac::daikin128()`, the helper that `sendAc()`'s `case DAIKIN128` invokes directly.
- No upstream push / PR opened (intentionally; read-only upstream per task).
