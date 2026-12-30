# osa-t22 — Independent verification report

**Task:** crankyoldgit/IRremoteESP8266 issue #2313 — "HITACHI_AC1: setFan() ignores the speed in Heat and Fan mode"
**Verifier:** independent testing worker (did not use the dev's build tree; built a fresh WSL tree `~/osa-t22-verify` from the repo working tree)
**Repo:** `G:/test/work/upstream/IRremoteESP8266-t22`
**Branch / HEAD:** `osa/osa-t22` at `5583211992ef4921d9bc3d56c1b75606789ef1c8` (base `1e2f0f3e`)
**Date (UTC):** 2026-12-31
**Verdict:** **PASS** — ir_Hitachi 68/68, IRac 87/87, cpplint clean, red/green confirmed.

---

## 1. Repository & issue checks

- `git status --porcelain` → empty (clean tree), re-checked after testing: still clean.
- `git rev-parse HEAD` → `5583211992ef4921d9bc3d56c1b75606789ef1c8` (matches task/dev report).
- `git branch --show-current` → `osa/osa-t22`.
- `git log --oneline -3`: `55832119` (fix), `1e2f0f3e` (base, master), `afd43878`.
- Diff stat vs `1e2f0f3e`: 3 files, +98 / -2
  - `src/ir_Hitachi.cpp` +5/-2
  - `test/IRac_test.cpp` +62
  - `test/ir_Hitachi_test.cpp` +31

Issue #2313 via `gh api` (2026-12-31):
- `state`: **open**, `assignee`: null, `assignees`: [], `comments`: 0, `labels`: [], `pull_request`: null, `updated_at`: 2026-12-07T14:20:37Z.
- Issue comments endpoint count → `0`.
- Timeline events → `[]`.
- `gh pr list --state all --search 2313` → `[]`.
- `gh search prs "HITACHI_AC1 fan"` → `[]`.
- No competing PR, no claim/assignment. No upstream writes made.

## 2. Diff inspection

- `IRHitachiAc1::setFan()`: Heat/Fan branch now only forces Low (and returns) when the requested speed is not Low/Med/High; valid speeds fall through (`break`) to the existing validation switch. Matches the issue's suggested fix. Auto/unknown values in Heat/Fan become Low; other modes untouched.
- `test/ir_Hitachi_test.cpp`: extends existing `TestIRHitachiAc1Class.SetAndGetFan` (no new TEST; file still has 68 `TEST(`).
- `test/IRac_test.cpp`: adds `TEST(TestIRac, Hitachi1FanSpeedInHeatAndFanModes)` (86 → 87 `TEST(`), calling `IRac::hitachi1()` for Heat+High and Fan+Medium, checking stored fan, `toString()`, and `IRAcUtils::decodeToState()`.
- No production code changes outside `IRHitachiAc1::setFan()`; no headers/docs touched.

## 3. Environment

- WSL2 Ubuntu 22.04.5 LTS; `g++ (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`; GNU Make 4.3.
- Googletest v1.12.1 (`GOOGLETEST_VERSION 1.12.1` in `CMakeLists.txt`), copied from `~/osa-t19-build/lib/googletest` into `~/osa-t22-verify/lib/googletest` (gitignored path; repo untouched).
- Fresh verification tree `~/osa-t22-verify`: repo working tree copied (excluding `.git` and `lib/googletest`); `cmp` confirmed `src/ir_Hitachi.cpp`, `test/ir_Hitachi_test.cpp`, `test/IRac_test.cpp` byte-identical to the repo.

## 4. Test runs (fixed source, HEAD 55832119)

```text
make -j16 -C test run-ir_Hitachi
  [==========] 68 tests from 20 test suites ran.
  [  PASSED  ] 68 tests.
  make rc=0; compiler output: 0 warnings/errors

make -j16 -C test run-IRac
  [==========] 87 tests from 1 test suite ran.
  [  PASSED  ] 87 tests.
  make rc=0; compiler output: 0 warnings/errors
```

Targeted tests observed running and OK:
- `TestIRHitachiAc1Class.SetAndGetFan` — OK
- `TestIRac.Hitachi1FanSpeedInHeatAndFanModes` — OK

`-Werror` is enabled in `test/Makefile`; build succeeded with zero warnings.

## 5. Red check (pre-fix `src/ir_Hitachi.cpp` from `1e2f0f3e`, temp copy only)

Only the WSL build tree was modified (`git show 1e2f0f3e:src/ir_Hitachi.cpp > ~/osa-t22-verify/src/ir_Hitachi.cpp`); repo was not touched. Rebuilt `ir_Hitachi_test` and `IRac_test` (build rc=0), then:

- `TestIRHitachiAc1Class.SetAndGetFan` → **FAILED** (exit 1 under `set -e`):
  - `ir_Hitachi_test.cpp:1662`: expected High (`\x2`), got Low (`\b`, 8) after Heat + `setFan(High)`.
  - `:1664`: expected Med (`\x4`), got Low (`\b`).
  - `:1677`: expected Med (`\x4`), got Low (`\b`) in Fan mode.
  - `:1679`: expected High (`\x2`), got Low (`\b`) in Fan mode.
- `TestIRac.Hitachi1FanSpeedInHeatAndFanModes` → **FAILED**:
  - `IRac_test.cpp:1068`: `ac.getFan()` returned Low (8) instead of High (2) in Heat.
  - `:1069`: `toString()` contained `Fan: 8 (Low)` instead of `Fan: 2 (High)`.
  - `:1082`: decoded fanspeed `kLow` instead of `kMax`.
  - `:1097`: Fan mode stored Low (8) instead of Med (4).
  - `:1098`: `toString()` contained `Fan: 8 (Low)` instead of `Fan: 4 (Medium)`.

Restored fixed source into the WSL tree and re-ran: `run-ir_Hitachi` 68/68 PASSED, `run-IRac` 87/87 PASSED (`make_rc=0`).

## 6. cpplint

`python -m cpplint` (cpplint 2.0.2, Cpplint fork), run from repo root so `CPPLINT.cfg` applies:

```text
python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp \
  src/ir_Hitachi.cpp test/ir_Hitachi_test.cpp test/IRac_test.cpp
Done processing src/ir_Hitachi.cpp
Done processing test/IRac_test.cpp
Done processing test/ir_Hitachi_test.cpp
rc=0
```

## 7. Notes / gaps

- Baseline test counts on `1e2f0f3e`: `ir_Hitachi_test.cpp` 68, `IRac_test.cpp` 86; at HEAD: 68 and 87. (Dev report notes the issue text's "67/67" differs from the local master baseline of 68.)
- Only `ir_Hitachi_test` and `IRac_test` were built/run, matching the task scope; full `make -C test run` and Arduino/ESP8266 builds were not run.
- No tracked repository files were modified; no commit, push, PR, or issue comment was made.
- WSL test artifacts remain in `~/osa-t22-verify` and `~/run-*.log`, `~/red-*.log`, `~/red-build.log`, `~/final-rerun.log` (outside the repo).
