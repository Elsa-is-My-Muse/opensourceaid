# osa-t17 Developer Report — eclipse-threadx/threadx issue #947

**BLOCKER / STATUS: DO NOT SUBMIT AS-IS — a competing maintainer PR appeared upstream after pre-flight.**
See "Blocker: competing upstream PR #951" below. All work is local only; nothing was pushed,
commented, labelled, assigned, or opened upstream.

## 1. Issue verification and policy check

### 1.1 Pre-flight (ran before coding, ~2026-12-30T15:21Z)

Commands (read-only, `gh` 2.108.0):

```sh
gh issue view 947 --repo eclipse-threadx/threadx --json number,title,state,author,assignees,labels,createdAt,updatedAt,body,comments,closedAt
gh api repos/eclipse-threadx/threadx/issues/947/timeline --paginate
gh pr list -R eclipse-threadx/threadx --state open --limit 50 --json number,title,author,createdAt,headRefName
gh search prs --repo eclipse-threadx/threadx "947"
gh search prs --repo eclipse-threadx/threadx "tx_timer_deactivate OR expired list OR timer deactivate"
```

Result at pre-flight:

- Issue #947: `state: OPEN`, author `fdesbiens` (Frédéric Desbiens), `assignees: []`,
  `comments: []`, labels `[bug]`, created/updated `2026-12-30T15:00:49Z`.
- Timeline: only one event, `labeled fdesbiens 2026-12-30T15:00:50Z`. No assignment, no
  cross-reference.
- Open PRs at that time: #950, #949 (both fdesbiens, unrelated issues), #942, #859, #841, #310.
  Both PR searches returned 0 results. No competing or claimed work existed.
- Work therefore proceeded.

### 1.2 Final re-check (2026-12-30T15:51:01Z, read-only)

Commands: same as above plus `gh pr view 951 --repo eclipse-threadx/threadx --json ...`.

Result:

- Issue #947 is still `OPEN`, `assignees: []`, 0 comments, label `bug`.
- Timeline now contains
  `cross-referenced fdesbiens https://github.com/eclipse-threadx/threadx/pull/951 2026-12-30T15:30:52Z`.
- Open PRs now include:
  - **#951** `fdesbiens`, created `2026-12-30T15:30:51Z`, base `dev`, head
    `fix/timer-expired-list-ticks`, title "Fixed the remaining time of timers stopped in the
    expired list", body starts "Fixes #947".
  - #952 `fdesbiens`, created `2026-12-30T15:30:56Z`, "Fixed long timers losing their time when
    an interrupt stops them" (this is for #948).
- `gh search prs --repo eclipse-threadx/threadx "947"` returns `#951 open Fixed the remaining
  time of timers stopped in the expired list`.

### 1.3 Repository policy (CONTRIBUTING.md on `origin/dev`)

- PRs must target `dev` (master is the release branch). Default branch on GitHub is `master`;
  `origin/dev` was verified as the integration branch and used as the branch base.
- AI-assisted contributions are explicitly welcome with attribution:
  - New C/assembly files: new-file copyright header with the AI Disclosure paragraph and
    `SPDX-License-Identifier: MIT and CC0-1.0`.
  - Edited existing C/assembly files: the fixed line
    `Portions of this file were generated with AI assistance.` (at most one per file, existing
    comment marker). All four kernel files edited here already carried this line (and the
    2026-present Eclipse ThreadX copyright), so no header change was needed.
  - Commit trailer: `Assisted-by: <product> (<model_and_version>) <email>`; `Co-Authored-By`
    must not be used for AI attribution. Used:
    `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>` (product per
    accepted list; model string as reported by the harness settings `Configured
    model=deepseek-flash[1m]`).
- ECA must be signed by the human contributor, and the commit Author email must match the
  Eclipse account. Local git identity is `elsa <chenkanghao001@outlook.com>`; ECA status was
  not and cannot be verified from here (human prerequisite before any PR).
- Coding rules: C99, surrounding style, no `goto`, no new dependencies, MISRA as practical.
- CONTRIBUTING asks contributors to leave an intent comment on the issue and says new behaviour
  needs regression tests. No upstream comment was posted (upstream writes require owner
  approval per hub policy; and a maintainer PR now claims the issue). No API/behaviour change
  requiring docs.

## 2. Repository / branch / commit

- Clone: `G:/test/work/upstream/threadx` from
  `https://github.com/eclipse-threadx/threadx.git`. Default branch `master`
  (`b2868c3d`, release 6.5.2.202603b); integration branch `origin/dev` at
  `c11a76026114f345e78827d28a17713a53a7d946` ("Stopped the timer information test failing on a
  stray timer interrupt (#945)").
- Branch: `osa/osa-t17` created from `origin/dev` (`git checkout -b osa/osa-t17 origin/dev`),
  tracking `origin/dev`, one commit ahead, **not pushed**, no upstream branch/PR.
- Commit: `f8a35cebf5a5d2e96667e00ec0f9554b37ae0025`
  - Subject: `Fixed the remaining time of timers waiting in the expired list` (61 chars,
    past tense).
  - Body: `Fixes #947`; cause, fix, test results; wrapped at 88 columns; ends with the
    `Assisted-by` trailer above.
  - Author/committer: `elsa <chenkanghao001@outlook.com>`.

## 3. Root cause and fix

Root cause (matches the issue): when timers share a timer-list entry, the timer processing
code detaches the whole circular list from the slot and only set
`tx_timer_internal_list_head = &expired_timers` on the first timer (and on each new head as
it was removed from the list in the processing loop). Any timer third or later in the expired
list still pointed its `list_head` into the active timer-list array. While an earlier timer's
expiration function (or an ISR, or in the SMP/`TX_TIMER_PROCESS_IN_ISR` variants) called
`tx_timer_deactivate` or `tx_timer_info_get`, the service saw `list_head` inside
`[_tx_timer_list_start, _tx_timer_list_end)`, treated the waiting timer as still active on
the timer wheel, and computed its remaining time from the stale slot position (yielding 100
instead of 68, or 32 instead of 10 in the issue's examples).

Fix (minimal, pointer-correction approach): when the detached list is moved to the local
`expired_timers` head, walk the whole circular list once (interrupts still disabled) and set
`tx_timer_internal_list_head = &expired_timers` on every timer in it. The now-redundant
"next timer's list head" assignment in the processing loop was removed. `tx_timer_deactivate`
and `tx_timer_info_get` already have correct non-active-list handling for a timer waiting in
the expired list, and that branch is now reached for every position in the list.

Applied identically in all four copies of the logic:
`common/src/tx_timer_thread_entry.c`, `common/src/tx_timer_expiration_process.c`
(`TX_TIMER_PROCESS_IN_ISR` path), `common_smp/src/tx_timer_thread_entry.c`,
`common_smp/src/tx_timer_expiration_process.c`. No other copies of the expired-list logic
exist (`grep -rn "&expired_timers"`).

## 4. Changed files (8)

| File | Change |
|---|---|
| `common/src/tx_timer_thread_entry.c` | +12/-6: point every expired-list timer's `list_head` at local head; drop redundant next-head update |
| `common/src/tx_timer_expiration_process.c` | +12/-6: same, `TX_TIMER_PROCESS_IN_ISR` path |
| `common_smp/src/tx_timer_thread_entry.c` | +12/-6: same, SMP timer thread |
| `common_smp/src/tx_timer_expiration_process.c` | +12/-6: same, SMP ISR path |
| `test/tx/regression/threadx_timer_expired_list_test.c` | new, 378 lines: regression test |
| `test/smp/regression/threadx_timer_expired_list_test.c` | new, 378 lines: identical copy for SMP suite |
| `test/tx/cmake/regression/CMakeLists.txt` | +1: register the new test |
| `test/smp/cmake/regression/CMakeLists.txt` | +1: register the new test |

### Regression test design (`threadx_timer_expired_list_test.c`)

- Four timers created in order, all activated in the same tick so they share a timer-list
  entry: timer 0 (first), timer 1 (second), timers 2 and 3 (third and fourth — "third or
  later"). While timer 0's expiration function runs, it queries (`tx_timer_info_get`),
  deactivates and restarts timers 2 and 3.
- Case 1 (issue repro 1, one-shot): timers 0/1 = 32/100 ticks, timers 2/3 = 100 ticks.
  Expects waiting timers to report `active == TRUE`, remaining 68; after deactivate
  `active == FALSE`, remaining 68; all four expire once, timers 2/3 at tick 100.
- Case 2 (issue repro 2, periodic): all four 10 ticks periodic. At tick 10 timers 2/3 must
  report `active == TRUE`, remaining 0 while waiting; after deactivate `active == FALSE`,
  remaining 10; timers 2/3 first expire at tick 20; by tick 55 counters are 0/1 = 5, 2/3 = 4.
- Each case repeats up to 10 passes (same pattern as #943/#945) and requires exact values, so a
  stray simulator tick causes a retry while a real error fails every pass. On the unfixed code
  it fails with `ERROR #5` after 10 passes (~14 s); with the fix it passes in ~2 s.

## 5. Build/test environment and adjustments

Host: Windows 11 + WSL2 Ubuntu 22.04 (`Linux elsa 6.18.58.1-microsoft-standard-WSL2`,
x86_64, 16 cores). Tools: `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`,
`ninja 1.10.1`, `python3 3.10.12`, `gcovr 8.6` (`/home/elsa/.local/bin/gcovr`).
Reference host compiler per CONTRIBUTING is GCC 14 on Linux; upstream CI runner is
ubuntu-24.04. **All runtime verification below used GCC 11.4 on Ubuntu 22.04, not GCC 14.**

Adjustments needed (none committed to the branch):

1. **Symlinked `run.sh` on the Windows drive.** `test/tx/cmake/run.sh` and
   `test/smp/cmake/run.sh` are git symlinks (mode 120000) to
   `../../../scripts/cmake_bootstrap.sh`. The clone on `G:/` was checked out by Windows git
   without symlinks, so `bash scripts/build_tx.sh` failed with
   `.../test/tx/cmake/run.sh: line 1: ../../../scripts/cmake_bootstrap.sh: No such file or directory`.
   Workaround: a WSL-native clone (`git clone -b osa/osa-t17 /mnt/g/test/work/upstream/threadx ~/threadx-work`),
   where the symlinks are real, and the scripts were invoked from
   `test/tx/cmake` / `test/smp/cmake` (`CC=$HOME/bin/gcc32 TX_COVERAGE=OFF ./run.sh build ...`).
2. **32-bit multilib not installed and no passwordless sudo.** The test CMakeLists hard-codes
   `-m32` for non-MSVC. `gcc -m32` failed on missing `Scrt1.o`/`crti.o`/`libgcc`. Downloaded
   `libc6-dev-i386` (2.35-0ubuntu3.20) and `lib32gcc-11-dev` (11.4.0-1ubuntu1~22.04.5) via
   `apt-get download` and extracted them with `dpkg-deb -x` into `~/multilib`; rewrote
   `~/multilib/usr/lib32/libc.so` linker script paths. Created wrapper `~/bin/gcc32`
   (source kept at `G:/test/work/gcc32-wrapper.sh`) that runs `/usr/bin/gcc -m32` with
   `-B`/`-isystem`/`-L` pointing at the extracted files; invocations containing `-m64`
   (the native64 `thread_stack_alignment` targets) are passed to plain `gcc`.
3. **`MAP_ANONYMOUS` under strict C99 on glibc 2.35.** Without further adjustment, 5 unrelated
   `module_manager` host-test targets failed to compile (`MAP_ANONYMOUS undeclared` with
   `-std=c99` on glibc 2.35): `threadx_module_manager_load_bounds_test` and the four
   `threadx_module_manager_cortex_a35*_properties_test` targets. Adding `-D_DEFAULT_SOURCE` in
   the wrapper cleared all 5; it is a local environment workaround for the older glibc, not a
   project change. With the wrapper, `run.sh build all` reported 0 failed targets in both
   suites.

## 6. Exact commands and results

All commands below ran in the WSL-native clone `~/threadx-work` with
`CC=$HOME/bin/gcc32 TX_COVERAGE=OFF`, unless noted.

### 6.1 Red/green on the new test (thread path, single-core)

```sh
# Unfixed kernel (new test + CMakeLists only):
cd ~/threadx-work/test/tx/cmake && CC=$HOME/bin/gcc32 TX_COVERAGE=OFF ./run.sh build default_build_coverage
cd build/default_build_coverage && ctest -R threadx_timer_expired_list_test --output-on-failure
```
Result: `Running Timer Expired List Test..................................... ERROR #5`;
`0% tests passed, 1 tests failed out of 1` (14.17 s; 10 passes exhausted).

```sh
# With fix:
cd ~/threadx-work/test/tx/cmake && CC=$HOME/bin/gcc32 TX_COVERAGE=OFF ./run.sh build default_build_coverage
cd build/default_build_coverage && ctest -R "threadx_timer" --output-on-failure
```
Result: `100% tests passed, 0 tests failed out of 8`; new test `Passed 1.98 sec`.

### 6.2 Red/green on the new test (SMP)

Result: unfixed `common_smp/src/tx_timer_thread_entry.c` +
`common_smp/src/tx_timer_expiration_process.c` → `ERROR #5`, 0/1 passed; restored fixed files
→ `Tests Passed: 1 Tests Failed: 0`.

### 6.3 `TX_TIMER_PROCESS_IN_ISR` variant

Created `~/tx_user_isr.h` (copy of `common/inc/tx_user_sample.h` plus
`#define TX_TIMER_PROCESS_IN_ISR`), configured a separate build without modifying the tree:

```sh
cd ~/threadx-work/test/tx/cmake
CC=$HOME/bin/gcc32 cmake -Bbuild_isr -GNinja -DBUILD_SHARED_LIBS=ON \
  -DCMAKE_TOOLCHAIN_FILE=$HOME/threadx-work/cmake/linux.cmake \
  -DCMAKE_BUILD_TYPE=default_build_coverage -DTX_COVERAGE=OFF \
  -DTX_USER_FILE=$HOME/tx_user_isr.h .
CC=$HOME/bin/gcc32 cmake --build build_isr --target threadx_timer_expired_list_test \
  threadx_timer_information_test threadx_timer_activate_deactivate_test
```
Verified `build_isr/threadx/custom_inc/tx_user.h` ends with `#define TX_TIMER_PROCESS_IN_ISR`
and `nm build_isr/threadx/libthreadx.so` contains no `_tx_timer_thread_entry` symbol (timer
thread compiled out).

Results (direct execution): `threadx_timer_expired_list_test`,
`threadx_timer_information_test`, `threadx_timer_activate_deactivate_test` all
`Tests Passed: 1 Tests Failed: 0`. Red check: reverting only
`common/src/tx_timer_expiration_process.c` to HEAD and rebuilding produced
`Tests Passed: 0 Tests Failed: 1`; restoring the fixed file produced
`Tests Passed: 1 Tests Failed: 0`. (No SMP-specific ISR variant was run; this covers the
single-core ISR path.)

### 6.4 Full single-core (ThreadX) matrix

```sh
cd ~/threadx-work/test/tx/cmake && CC=$HOME/bin/gcc32 TX_COVERAGE=OFF ./run.sh build all
```
Result: `exit=0`, 0 `FAILED` targets across all 7 configurations.

Tests (per build directory, `CTEST_PARALLEL_LEVEL=1 ctest --timeout 1500 --repeat until-pass:2 --output-on-failure`):

| Configuration | Result | Time |
|---|---|---|
| `default_build_coverage` | 152/152 passed | 46.3 s |
| `disable_notify_callbacks_build` | 146/146 passed | 44.1 s |
| `stack_checking_build` | 147/147 passed | 48.7 s |
| `stack_checking_rand_fill_build` | 147/147 passed | 45.9 s |
| `trace_build` | 147/147 passed | 48.9 s |
| `misra_build` | 113/113 passed | 31.3 s |
| `misra_trace_build` | 113/113 passed | 32.2 s |

Total 965/965 tests passed (includes the new test in every configuration).

### 6.5 Full SMP matrix

```sh
cd ~/threadx-work/test/smp/cmake && CC=$HOME/bin/gcc32 TX_COVERAGE=OFF ./run.sh build all
```
Result: `build_exit=0`, 0 `FAILED` targets across all 5 configurations.

| Configuration | Result | Time |
|---|---|---|
| `default_build_coverage` | 126/126 passed | 70.2 s |
| `disable_notify_callbacks_build` | 124/124 passed | 67.0 s |
| `stack_checking_build` | 124/124 passed | 67.9 s |
| `stack_checking_rand_fill_build` | 124/124 passed | 68.5 s |
| `trace_build` | 124/124 passed | 68.7 s |

Total 622/622 tests passed (includes the new test in every configuration). Unlike PR #951's
author, no `threadx_smp_time_slice_test` flake was observed in this environment.

### 6.6 Coverage spot-check (not the full merged gate)

- `CC=$HOME/bin/gcc32 GCOV=gcov bash coverage.sh default_build_coverage` in `test/tx/cmake`:
  parsed `coverage_report/per_configuration/default_build_coverage.xml` — modified files:
  `tx_timer_thread_entry.c` 122 lines / 0 uncovered; `tx_timer_expiration_process.c`
  10 lines (thread-mode path only) / 0 uncovered; `tx_timer_deactivate.c` 72 / 0;
  `tx_timer_info_get.c` 70 / 0.
- ISR build (`build_isr`), gcovr over
  `build_isr/threadx/CMakeFiles/threadx.dir/common/src`:
  `common/src/tx_timer_expiration_process.c` 56 lines / 0 uncovered.
- Did **not** run the full `TX_COVERAGE=ON` multi-configuration merged 99% gate.

### 6.7 Repository checks (fresh WSL clone `~/threadx-verify` of commit `f8a35ceb`)

- `bash scripts/check_ai_disclosure.sh` → `AI disclosure check passed.` (exit 0).
- `bash scripts/check_restricted_notices.sh` → `Restricted notice check passed.` (exit 0).
- `bash scripts/count_assisted_by.sh --list HEAD` → first line
  `f8a35ceb  Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>`.
- `bash scripts/sdl_check.sh` → exit 1 on pre-existing `memcpy` uses in unrelated
  `ports/risc-v32/.../example_build/...` and `ports_module/cortex_a53/.../txm_a53_roots.c`.
  Not part of `repo_checks.yml` and untouched by this commit.
- Fresh clone build check of the committed state: `run.sh build default_build_coverage`
  exit 0, 0 failed targets; `ctest -R threadx_timer` → 8/8 passed.

## 7. Blocker: competing upstream PR #951

- At pre-flight (~15:21Z) the issue was open, unassigned, 0 comments, no timeline
  cross-reference, no matching PR.
- At 2026-12-30T15:30:51Z, maintainer **fdesbiens** opened PR **#951** ("Fixed the remaining
  time of timers stopped in the expired list", base `dev`, head
  `fix/timer-expired-list-ticks`, commit `465984ce15d5a4a1bd28d11395ea92191b085d76`), whose
  body begins `Fixes #947` and explicitly references the issue.
- PR #951 touches `common/src/tx_timer_deactivate.c`, `common/src/tx_timer_info_get.c` and
  their `common_smp/` copies (walk the timers sharing a list to find the head, instead of
  correcting pointers when the list is detached), and adds
  `test/tx/regression/threadx_timer_expired_list_test.c` and
  `test/smp/regression/threadx_timer_expired_list_test.c` — the **same test file name** as
  this branch, plus `testcontrol.c` and RH850/RISC-V/RX regression CMakeLists changes.
- PR #951's description says the pointer-correction approach used by this branch "was
  considered and rejected because it would add that cost to timer processing itself".
- Consequence: this branch is a duplicate of an open maintainer PR that takes a different,
  preferred approach; merging both would also collide on the new test file path.
  Per the task's pre-flight rule ("if claimed/assigned/competing PR exists, stop and report"),
  it should not be submitted. Hub decision needed (likely abandon osa-t17 or archive it).

## 8. What was NOT verified / gaps

- Windows simulators (`win32`/`win64`, MSVC VS2019) were not built or run; `scripts/build_tx.ps1`
  / `test_tx.ps1` and `scripts/build_smp.ps1` were not exercised.
- Reference GCC 14 / Ubuntu 24.04 environment was not used; all results are GCC 11.4 on
  Ubuntu 22.04 with the local multilib + `-D_DEFAULT_SOURCE` wrapper described above
  (adjustment could mask a compiler-version-specific warning, though all configs including
  MISRA/trace use `-Werror`).
- RISC-V, RXv1, RH850, Arm/QEMU and hardware targets were not run (no toolchains install).
- SMP combined with `TX_TIMER_PROCESS_IN_ISR` was not tested.
- Full merged coverage gate (`TX_COVERAGE=ON`, all configs, 99% floor) and
  `scripts/check_ports.sh`, `scripts/tests/ci_apt_test.sh` were not run.
- No upstream writes of any kind were made: no issue comment (CONTRIBUTING asks for an intent
  comment; hub policy requires owner approval, and #951 now exists), no fork, no push, no PR.
- ECA signing by the human contributor and matching Eclipse account email remain prerequisites
  before any future PR; the commit Author is the local git identity
  `elsa <chenkanghao001@outlook.com>`.
