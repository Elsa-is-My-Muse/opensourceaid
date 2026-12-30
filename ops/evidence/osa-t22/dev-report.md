# osa-t22 — Development report

**Task:** crankyoldgit/IRremoteESP8266 issue #2313 — "HITACHI_AC1: setFan() ignores the speed in Heat and Fan mode"
**Issue:** https://github.com/crankyoldgit/IRremoteESP8266/issues/2313
**Repo clone:** `G:/test/work/upstream/IRremoteESP8266-t22` (separate clone; no other task's clone modified)
**Branch:** `osa/osa-t22` (created from `master` at `1e2f0f3e`, the commit cited in the issue)
**Commit:** `5583211992ef4921d9bc3d56c1b75606789ef1c8`
**Report written (UTC):** 2026-12-30T16:38Z

---

## 1. Issue and policy verification

### 1.1 Issue state (pre-flight and final re-check)

Verified via GitHub API on 2026-12-30 (initial pre-flight at session start; final re-check at
2026-12-30T16:37:54Z). Issue text was read from the API, not from the scout summary.

```bash
gh api repos/crankyoldgit/IRremoteESP8266/issues/2313 \
  --jq '{number,title,state,assignee,assignees,comments,created_at,updated_at,body,labels:[.labels[].name],pull_request}'
```

Result (final re-check):

- `state`: **open**
- `assignees`: `[]` (unassigned)
- `comments`: **0** (`gh api .../issues/2313/comments --jq length` → `0`)
- `labels`: `[]`
- `pull_request`: `null`
- `created_at` / `updated_at`: `2026-12-07T14:20:37Z` (unchanged; no edits/comments since filing)
- Title: "HITACHI_AC1: setFan() ignores the speed in Heat and Fan mode"
- Body confirms the exact symptom:
  - `IRHitachiAc1::setFan()` in Heat/Fan mode always `return`s, so the requested speed is never
    stored; reproduce: `ac.setMode(kHitachiAc1Heat); ac.setFan(kHitachiAc1FanHigh);` expects
    `kHitachiAc1FanHigh` but gets `kHitachiAc1FanLow`. Through `IRac::sendAc()` every Heat/Fan
    message has the same fan speed regardless of `fanspeed`.
  - Expected: Low, Medium and High can be set in Heat and Fan mode; Auto (or unknown) becomes Low.
  - Suggested fix is the same switch-branch change implemented here.

Timeline and competing-PR checks (final re-check):

```bash
gh api repos/crankyoldgit/IRremoteESP8266/issues/2313/timeline --jq '[.[]|{event,actor:.actor.login}]'
# -> []
gh pr list --repo crankyoldgit/IRremoteESP8266 --state all --search "2313" \
  --json number,title,state,headRefName,author,createdAt
# -> []
gh search prs --repo crankyoldgit/IRremoteESP8266 "HITACHI_AC1 fan" --json number,title,state,url
# -> []
gh search issues --repo crankyoldgit/IRremoteESP8266 "HITACHI_AC1 setFan" --json number,title,state,url
# -> only #2313 itself
```

No assignee, no claim comment, no cross-reference, no competing PR. Task is not claimed and no
policy gate blocks work.

### 1.2 Repository contribution policy

Read the full file `G:/test/work/upstream/IRremoteESP8266-t22/.github/CONTRIBUTING.md` (83 lines)
and `.github/workflows/Lint.yml` + `CPPLINT.cfg`.

- L5: guidelines, "not rules". No assignment/claim gate and no issue-comment requirement.
- L69: "Please write or ensure Unit Tests cover the change you are making, if you can." — satisfied
  (native unit test + IRac test).
- L70: files end with a newline; L71–72: avoid platform-dependent code, C98 types where possible —
  the change is portable C++ and reuses existing constants.
- L74: code should pass GitHub Actions testing infrastructure (unit tests, cpplint, basic
  compilation) — cpplint and host unit tests run locally; full CI matrix not run (see Gaps).
- L77–83: commit messages — first line ≤72 chars, reference issues after the first line. Commit
  subject is 55 chars and body ends with `Fixes #2313`.
- **No AI-assistance clause** in `CONTRIBUTING.md` (read in full; also confirmed by the scout
  search for assisted/generative/LLM/artificial/Copilot/Claude/disclosure → no matches).
  Per the task instruction ("no AI attribution unless required"), the commit has **no**
  Co-Authored-By / AI trailer.
- Repo meta at verification: not archived, pushed 2026-08-23T12:23:51Z, 31 open PRs (merge latency
  risk only, not a policy block).

No upstream comments, pushes, or PRs were made. The clone has only `origin`
(`https://github.com/crankyoldgit/IRremoteESP8266.git`); `git status --porcelain` is clean and the
branch is local-only.

---

## 2. Branch and commit

```text
clone:  git clone --no-hardlinks https://github.com/crankyoldgit/IRremoteESP8266.git IRremoteESP8266-t22
base:   master = 1e2f0f3e KELVINATOR: Add Gree YAP2F remote & GSE-50CI A/C as supported models (#2290)
branch: git checkout -b osa/osa-t22 master
commit: 5583211992ef4921d9bc3d56c1b75606789ef1c8
        HITACHI_AC1: Fix setFan() ignoring speed in Heat/Fan modes
        Author: elsa <chenkanghao001@outlook.com> (repo-inherited local git config, unchanged)
        Date:   2026-12-31T00:37:44+08:00
```

Commit message body:

```text
IRHitachiAc1::setFan() returned early in Heat and Fan modes without
storing Low, Medium or High fan speeds. Only Auto (and unknown values)
should become Low in those modes.

Add regression coverage in the HitachiAc1 and IRac unit tests.

Fixes #2313
```

Not pushed.

---

## 3. Changed files and approach

Minimal change: 3 files, +98 / -2. No headers, docs, or other protocol files touched.

### 3.1 `src/ir_Hitachi.cpp` (+5 / -2) — `IRHitachiAc1::setFan()`

Before (master): Heat/Fan branch always returned, only forcing Auto→Low when either the requested
speed or the stored speed was Auto; Low/Medium/High requests were silently dropped.

After (matches the issue's suggested fix):

```cpp
    case kHitachiAc1Heat:
    case kHitachiAc1Fan:  // Auto speed not allowed in these modes.
      if (speed != kHitachiAc1FanLow && speed != kHitachiAc1FanMed &&
          speed != kHitachiAc1FanHigh) {
        _.Fan = kHitachiAc1FanLow;
        return;
      }
      break;
```

Resulting behaviour:

| Mode | Requested speed | Stored |
|---|---|---|
| Heat / Fan | Low, Med, High | requested value (falls through to the existing validation switch) |
| Heat / Fan | Auto, unknown value | Low |
| Auto | any | Auto (unchanged) |
| Dry | any | Low (unchanged) |
| Cool (and other cases) | Auto/Low/Med/High | requested; unknown → Auto (unchanged) |

`setMode()` still calls `setFan(_.Fan)`, so moving from Auto (stored Auto) into Heat/Fan still
yields Low, while a valid stored speed is preserved. `IRac::hitachi1()` (called by `IRac::sendAc()`
for `HITACHI_AC1`) sets mode then fan, so `convertFan()` results now reach the stored state in
Heat/Fan modes.

Note: unknown `speed` values (e.g. 0, 255) in Heat/Fan now become Low; previously the stored value
was left unchanged unless it was Auto. This is exactly the issue's stated expected behaviour
("Auto (or an unknown value) becomes Low").

### 3.2 `test/ir_Hitachi_test.cpp` (+31) — extended `TestIRHitachiAc1Class.SetAndGetFan`

Added assertions (no new TEST, existing Cool/Auto/Dry assertions untouched):

- Auto → Heat: stored fan becomes Low.
- Heat: High, Med, Low accepted and stored; Auto → Low; 255 → Low.
- Auto → Fan: stored fan becomes Low.
- Fan: Med, High, Low accepted and stored; Auto → Low; 0 → Low.

### 3.3 `test/IRac_test.cpp` (+62) — new `TEST(TestIRac, Hitachi1FanSpeedInHeatAndFanModes)`

Calls `IRac::hitachi1()` (the helper invoked directly by `IRac::sendAc()` `case HITACHI_AC1`, same
pattern as the existing `TestIRac.Hitachi1`) for:

- Heat + `stdAc::fanspeed_t::kMax`: `ac.getFan() == kHitachiAc1FanHigh`, `toString()` shows
  `Mode: 9 (Heat), Temp: 22C, Fan: 2 (High)`, and `IRAcUtils::decodeToState()` returns
  `mode == kHeat`, `fanspeed == kMax`.
- Fan + `stdAc::fanspeed_t::kMedium`: `ac.getFan() == kHitachiAc1FanMed`, `toString()` shows
  `Mode: 4 (Fan), Temp: 22C, Fan: 4 (Medium)`, and `decodeToState()` returns `mode == kFan`,
  `fanspeed == kMedium`.

(`ac._irsend.reset()` is called before the second send because the test harness output buffer
accumulates across sends.)

---

## 4. Build / test environment and exact commands

- Host: Windows 11. Builds/tests ran in WSL2 Ubuntu 22.04 (`g++ 11.4.0-1ubuntu1~22.04.5`,
  GNU Make 4.3).
- Googletest: v1.12.1 (`GOOGLETEST_VERSION 1.12.1`) copied from the existing osa-t19 WSL build
  tree `~/osa-t19-build/lib/googletest`, which was extracted from the `v1.12.x` branch tarball
  (`https://github.com/google/googletest/archive/refs/heads/v1.12.x.tar.gz`) because
  `make -C test install-googletest` (git clone) was too slow on this network (see osa-t19 report).
  It was placed at `~/osa-t22-build/lib/googletest` (gitignored via `lib/googletest/` in
  `.gitignore`; repo working tree stayed clean).
- WSL-native build tree: `~/osa-t22-build` — working tree (excluding `.git` and the previous
  `lib/googletest`) copied with
  `tar --exclude=./.git --exclude=./lib/googletest -cf - . | (cd ~/osa-t22-build && tar -xf -)`.
- Driver scripts (in `G:/test/work/scripts-osa-t22/`):
  - `setup.sh` — prepare `~/osa-t22-build` and copy googletest.
  - `red_green.sh red|green` — copies `src/ir_Hitachi.cpp` from the repo; for `red` restores
    `master:src/ir_Hitachi.cpp`; builds `make -j16 -C test ir_Hitachi_test IRac_test` and runs
    filtered + full binaries; writes `red.log` / `green.log` to this evidence directory.
  - `parity.sh` — `cmp` of the 3 changed files between build tree and repo.

Commands executed:

```bash
MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t22/setup.sh
MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t22/red_green.sh red
MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t22/red_green.sh green
MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t22/parity.sh
cd G:/test/work/upstream/IRremoteESP8266-t22
python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp \
  src/ir_Hitachi.cpp test/ir_Hitachi_test.cpp test/IRac_test.cpp
```

Compiler flags from `test/Makefile`: `-DUNIT_TEST -D_IR_LOCALE_=en-AU -g -Wall -Wextra -Werror
-pthread -std=gnu++11` (no warnings/errors; `-Werror` clean).

### 4.1 Red run (new tests + `master` version of `src/ir_Hitachi.cpp`)

Log: `ops/evidence/osa-t22/red.log`. `make rc=0` (tests compile against the buggy source).

- `./test/ir_Hitachi_test --gtest_filter='TestIRHitachiAc1Class.*'` → **9 passed, 1 failed**:
  `TestIRHitachiAc1Class.SetAndGetFan` — `ir_Hitachi_test.cpp:1679`: expected
  `kHitachiAc1FanHigh` (2) but `ac.getFan()` was `'\b'` (8, `kHitachiAc1FanLow`).
  Exit code 1.
- `./test/IRac_test --gtest_filter='TestIRac.Hitachi1*'` → **1 passed, 1 failed**:
  `TestIRac.Hitachi1FanSpeedInHeatAndFanModes` — Heat+High stored `Fan: 8 (Low)` instead of
  `Fan: 2 (High)` and decoded `fanspeed == kLow`; Fan+Medium stored `Fan: 8 (Low)` instead of
  `Fan: 4 (Medium)` and decoded `fanspeed == kLow`. Exit code 1.
- Full `./test/ir_Hitachi_test` → **67 passed, 1 failed** (68 tests, exit 1).
- Full `./test/IRac_test` → **86 passed, 1 failed** (87 tests, exit 1).

### 4.2 Green run (new tests + fixed `src/ir_Hitachi.cpp`)

Log: `ops/evidence/osa-t22/green.log`. `make rc=0`, `-Werror` clean.

- `./test/ir_Hitachi_test --gtest_filter='TestIRHitachiAc1Class.*'` → **10/10 passed**, exit 0
  (includes `SetAndGetFan`).
- `./test/IRac_test --gtest_filter='TestIRac.Hitachi1*'` → **2/2 passed**, exit 0 (includes
  `Hitachi1FanSpeedInHeatAndFanModes`).
- Full `./test/ir_Hitachi_test` → **68/68 passed** (20 test suites, 9 ms), exit 0.
- Full `./test/IRac_test` → **87/87 passed** (19 ms), exit 0.
- Final re-run after commit (`ops/evidence/osa-t22/final-tests.log`):
  `ir_Hitachi_test` 68/68, `IRac_test` 87/87, isolated
  `TestIRac.Hitachi1FanSpeedInHeatAndFanModes` 1/1, all `[  PASSED  ]`.

Baseline counts on this clone's `master`: `test/ir_Hitachi_test.cpp` has 68 `TEST(` cases and
`test/IRac_test.cpp` has 86 `TEST(` cases. The issue text said "67/67" for ir_Hitachi; the local
master baseline is 68 tests, all of which still pass (no new TEST was added to that file — an
existing test was extended).

### 4.3 cpplint

Log: `ops/evidence/osa-t22/cpplint.log`. Software: `cpplint 2.0.2` (Cpplint fork), Windows Python
3.13.7, run from the repo root so `CPPLINT.cfg` (`linelength=80`,
`filter=-whitespace/indent_namespace`) applies, using the same extension/header options as
`.github/workflows/Lint.yml`:

```bash
python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp \
  src/ir_Hitachi.cpp test/ir_Hitachi_test.cpp test/IRac_test.cpp
# Done processing src/ir_Hitachi.cpp
# Done processing test/IRac_test.cpp
# Done processing test/ir_Hitachi_test.cpp
# rc=0
```

### 4.4 Parity / repository state

```bash
MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t22/parity.sh
# same: src/ir_Hitachi.cpp
# same: test/ir_Hitachi_test.cpp
# same: test/IRac_test.cpp
# 5583211992ef4921d9bc3d56c1b75606789ef1c8
```

`git status --porcelain` in `G:/test/work/upstream/IRremoteESP8266-t22` is empty; branch
`osa/osa-t22` at `55832119`; not pushed.

### 4.5 Evidence files

- `G:/test/opensourceaid/ops/evidence/osa-t22/dev-report.md` (this file)
- `G:/test/opensourceaid/ops/evidence/osa-t22/red.log`
- `G:/test/opensourceaid/ops/evidence/osa-t22/green.log`
- `G:/test/opensourceaid/ops/evidence/osa-t22/final-tests.log`
- `G:/test/opensourceaid/ops/evidence/osa-t22/cpplint.log`

---

## 5. Gaps and notes

- Only `ir_Hitachi_test` and `IRac_test` were built/run (the two test files covering
  `IRHitachiAc1` and `IRac`). The full `make -C test run` across all ~60 test binaries, the
  Arduino/ESP8266 platform compile (`Build.yml`), and pylint were **not** run locally; the change
  only touches `IRHitachiAc1::setFan()` and the two test files, and cpplint is clean.
- No hardware/real-device testing (host-only logic bug; no IR hardware available).
- Googletest was not re-downloaded for t22: the v1.12.1 tree already in the osa-t19 WSL build
  directory (from the `v1.12.x` branch tarball per the osa-t19 report) was copied into the t22
  WSL build tree; it is gitignored and not part of the commit.
- Tests ran in the WSL-native copy `~/osa-t22-build`, not in-place on the 9p-mounted `G:` path;
  byte-identical parity of the three changed files was verified with `cmp` after committing.
- The IRac regression calls `IRac::hitachi1()` directly (the helper that `IRac::sendAc()` invokes
  for `HITACHI_AC1`), matching the style of the existing `TestIRac.Hitachi1`; `sendAc()` itself is
  not called in the test.
- No upstream comment, push, or PR was created (task constraint). Branch `osa/osa-t22` exists only
  in the local clone `G:/test/work/upstream/IRremoteESP8266-t22`.
- Commit has no AI attribution per the task instruction; `.github/CONTRIBUTING.md` has no
  AI-disclosure requirement.
