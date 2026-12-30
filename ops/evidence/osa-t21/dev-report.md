# osa-t21 dev report — crankyoldgit/IRremoteESP8266 issue #2312

Report written 2026-12-30T16:07Z (local 2026-12-31 00:07 CST); updated 2026-12-30T16:17Z (local 2026-12-31 00:17 CST) after the Codex review follow-up (section 6). All GitHub reads were done via `gh` 2.108.0 (authenticated as `Elsa-is-My-Muse`); no upstream comments, labels, assignments, pushes or PRs were made. Hub writes: only this report and the run logs under `ops/evidence/osa-t21/`.

## 1. Issue / policy verification (pre-flight, before coding)

- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2312` (checked 2026-12-30T16:02Z and re-checked 2026-12-30T16:04:22Z):
  - Exact title: **"TCL112AC: IRac can turn Quiet on but never off"** (the task brief paraphrased it as "TCL112AC Quiet can't be turned off via IRac").
  - `state: open`, `assignees: []`, `comments: 0`, `labels: []`, `created_at: 2026-12-07T14:20:36Z`, `updated_at: 2026-12-07T14:20:36Z`, `author_association: NONE`, status Backlog, author `teovar`.
  - Body confirms: `IRac::sendAc()` builds a fresh `IRTcl112Ac` every call and `stateReset()` sets `_quiet_prev = false`, so `quiet = true` sends the special Type-2 "quiet on" message, but the next call with `quiet = false` sees `_quiet == _quiet_prev == false` and sends only the normal Type-1 message — the unit never leaves Quiet. Repro uses `stdAc::state_t prev` (quiet=true), `next = prev; next.quiet = false; irac.sendAc(next, &prev);`. Expected: when `prev->quiet` is true and desired `quiet` is false, the quiet-off special message is sent too. Suggested fix: pass the previous quiet state into `IRac::tcl112()` (from `prev` when same protocol/model) and let the class know before `send()`.
  - Also mentions TEKNOPOINT (same protocol/model family).
- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2312/comments` → `[]` (length 0).
- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2312/timeline --paginate` filtered for `cross-referenced|assigned|connected|commented|closed` → `[]` — no linked PR, no claim, no assignment.
- Competing PR check (16:04Z):
  - `gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search "TCL112 OR TEKNOPOINT OR quiet OR 2312" --json number,title,author,createdAt` → only unrelated PRs (#2297, #2298, #2300, #2131, #2030, #2270); none touches TCL112AC/TEKNOPOINT.
  - `gh search prs --repo crankyoldgit/IRremoteESP8266 "2312"` → `[]`.
  - `gh search prs --repo crankyoldgit/IRremoteESP8266 "TCL112 quiet"` → `[]`.
  - Note: open PR #2320 (`Elsa-is-My-Muse`, "DAIKIN128: Fix IRDaikin128::convertMode() Dry mapping") is the unrelated osa-t19 work for #2309, not a competing PR for #2312. Sibling issues #2310/#2311 already had PRs #2315/#2318 per the scout notes; #2312 was the clean one.
- Repo meta: `default_branch: master`, `archived: false`, `pushed_at: 2026-08-23T12:23:51Z`, `open_issues_count: 127`. Default branch HEAD `1e2f0f3ef0a93cbf2a8ddb2e95130f8f4c584b3f` (matches "master at 1e2f0f3" in the issue).
- Policy: read `.github/CONTRIBUTING.md` at HEAD. It states guidelines are "not rules"; asks for unit tests covering the change (line 69), passing GitHub Actions unit tests / cpplint / compilation, referencing issues after the first line of commit/PR text, first commit-message line ≤ 72 chars, files ending in newline, C++98-friendly portable code. No issue-assignment gate. `grep -in -E "assisted|generative|llm|artificial|chatgpt|copilot|claude|disclos" .github/CONTRIBUTING.md README.md` → no matches (no AI-assistance clause). No `AGENTS.md`; `.github/` contains only `CONTRIBUTING.md`, `Contributors.md`, `ISSUE_TEMPLATE/`, `workflows/`.
- Conclusion: issue clean, unclaimed, no competing PR, no policy blocker → proceeded.

## 2. Branch / commit

- Clone: `git clone https://github.com/crankyoldgit/IRremoteESP8266.git G:/test/work/upstream/IRremoteESP8266-t21` (full clone, `master` @ `1e2f0f3e`). Separate from the osa-t19 clone `G:/test/work/upstream/IRremoteESP8266`, which was not modified.
- Branch: `osa/osa-t21` created from `master`.
- Commits:
  - `92a79fd578b4585879438c4e1231d26befaf196f` — "TCL112AC: Fix IRac inability to turn Quiet off (#2312)" (body explains fix and ends with `Fixes #2312`). First line is 55 chars.
  - `1e9dbbd1bc9fb0b415fb217449808a5e1a3925e8` — "TCL112AC: Preserve selected model after a Quiet transition" (review follow-up, section 6; `Refs #2312`). Branch head is `1e9dbbd1`; `92a79fd5` was not amended.
- Author/committer identity: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (via `git -c`, matching prior osa work). No AI attribution trailer was added (repo policy does not require one and the task said not to add unless required).
- Not pushed; no fork; no PR; no GitHub comments. Working tree clean after commit (`git status --short --branch` → `## osa/osa-t21`).

## 3. Changed files (6 files, +178 / −6)

1. `src/ir_Tcl.h` (+1): new overload `void setQuiet(const bool on, const bool prev);` alongside existing `setQuiet(const bool on)`.
2. `src/ir_Tcl.cpp` (+8): implementation, mirroring `IRMideaAC::setQuiet(on, prev)`:
   ```cpp
   void IRTcl112Ac::setQuiet(const bool on, const bool prev) {
     setQuiet(on);
     _quiet_prev = prev;
   }
   ```
   Now a freshly constructed `IRTcl112Ac` can be told the unit was previously quiet, so `send()`'s existing `if (_quiet != _quiet_prev)` branch emits the special Type-2 message with `Quiet: Off` (the known good `quiet_off` template with the Quiet bit cleared and checksum `0x65`) followed by the normal Type-1 message.
3. `src/IRac.h` (+2/−2): `IRac::tcl112()` gains `const bool quiet_prev` directly after `quiet` (same adjacency convention as `IRac::midea(quiet, quiet_prev)`, `IRac::sharp(prev_power)`, `IRac::lg(swingv_prev)`).
4. `src/IRac.cpp` (+21/−3):
   - `IRac::tcl112()` docs + signature updated; calls `ac->setQuiet(quiet, quiet_prev);`.
   - `IRac::sendAc(desired, prev)` `case TCL112AC/TEKNOPOINT` (around line 3677) now computes:
     ```cpp
     const bool quiet_prev =
         (prev != NULL && prev->protocol == send.protocol &&
          prev->model == send.model) ? prev->quiet : false;
     ```
     and passes it to `tcl112()`. When `prev` is NULL or for another protocol/model, `quiet_prev` stays `false`, matching `stateReset()` and the old behaviour (quiet=true still sends the quiet-on special message).
   - The same case now calls the existing UT-only macro `OUTPUT_DECODE_RESULTS_FOR_UT(ac);` (empty in production builds; used by `IRac`'s `_utReceiver` test hook, same pattern as the ARGO case) so `IRac_test.cpp` can observe frames emitted through `sendAc(desired, prev)`.
   - `IRac::sendAc(vendor, ...)` stateless overload (around line 3103): for TCL112AC/TEKNOPOINT only, passes a copy of the state with `quiet = false` as `prev`, so a stateless request with `quiet = true` keeps emitting the special "quiet on" message as it did before (otherwise `prev == desired` would look like "already quiet" and suppress it).
   - Not changed: `IRtcl112Ac::send()`, the quiet special frames/checksums, `IRac::handleToggles()` (not needed: the TCL special frame carries the absolute desired Quiet bit, so the fix is to tell the class the previous quiet state, as the issue suggested, rather than toggling).
5. `test/ir_Tcl_test.cpp` (+59): new `TEST(TestTcl112AcClass, SendingQuietOff)` (line 617) — fresh `IRTcl112Ac`, `setQuiet(false, true)`, `send()` → expects two messages (`rawlen == 1 + 228 + 228`), first decodes as Type 2 `"Model: 1 (TAC09CHSD), Type: 2, Quiet: Off"` with exact state bytes `{0x23,0xCB,0x26,0x02,0x00,0x40,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x65}` (via `EXPECT_STATE_EQ`), second decodes via `decodeMitsubishi112(..., 229)` as the normal Type-1 Cool/24C/Off state; then `setQuiet(true, true)` + `send()` asserts no special message is emitted (first message is the Type-1 normal state).
6. `test/IRac_test.cpp` (+88): `#include <memory>` (needed for `std::make_shared`, cpplint `build/include_what_you_use`); updated the two existing `irac.tcl112(...)` calls in `TEST(TestIRac, Tcl112)` to pass `false` for the new `quiet_prev` argument; new `TEST(TestIRac, Tcl112QuietOff)` (line 2134) using `IRac::sendAc(desired, prev)` with the `_utReceiver` hook and checks:
   - TCL112AC `prev.quiet=true` → `next.quiet=false` sends Type 2 `"Model: 1 (TAC09CHSD), Type: 2, Quiet: Off"`, decode type TCL112AC, `kTcl112AcBits`, and `IRAcUtils::decodeToState(..., &prev)` returns `quiet == false`, model `TAC09CHSD`;
   - `prev.quiet=false` → `next.quiet=true` still sends Type 2 `"Model: 1 (TAC09CHSD), Type: 2, Quiet: On"`;
   - same transition with `protocol = TEKNOPOINT`, `model = GZ055BE1` (`prev.quiet=true` → `next.quiet=false`) sends Type 2 `"Model: 1 (TAC09CHSD), Type: 2, Quiet: Off"` (note: the special frame is the shared fixed frame; `IRTcl112Ac::isTcl()` treats any non-normal message as TCL, so the special frame always renders model 1 — pre-existing behaviour, noted in a test comment);
   - the stateless `irac.sendAc(TCL112AC, TAC09CHSD, ..., quiet=true, ...)` overload still sends Type 2 `"Quiet: On"`.

## 4. Build / test environment and exact commands

Host: Windows 11; repo at `G:/test/work/upstream/IRremoteESP8266-t21`. Builds/tests ran in WSL2 Ubuntu 22.04 (`g++ 11.4.0`, GNU Make 4.3).

### Googletest bootstrap

- Reused the `v1.12.x` googletest source tree already present in the osa-t19 WSL build (`~/osa-t19-build/lib/googletest`, obtained there from the `https://github.com/google/googletest/archive/refs/heads/v1.12.x.tar.gz` archive because `make -C test install-googletest`'s git clone was too slow on this network), copied to `~/osa-t21-build/lib/googletest`. `lib/googletest/` is gitignored, so the repo stays clean.

### Build location

- Working tree (excluding `.git`) copied to WSL-native `~/osa-t21-build` for build speed:
  `rm -rf ~/osa-t21-build && mkdir -p ~/osa-t21-build && cd /mnt/g/test/work/upstream/IRremoteESP8266-t21 && tar --exclude=./.git -cf - . | (cd ~/osa-t21-build && tar -xf -)` then `cp -a ~/osa-t19-build/lib/googletest ~/osa-t21-build/lib/`.
- Parity of the WSL build tree with the committed repo working tree verified with `cmp` for all six changed files after the final amend → all `same` (`G:/test/work/scripts-osa-t21/parity.sh`, HEAD `92a79fd578b4585879438c4e1231d26befaf196f`).
- Driver script: `G:/test/work/scripts-osa-t21/red_green.sh` (copies the six changed files from the repo, optionally simulates the pre-fix `IRac` wiring for `red`, runs `make -j16 -C test ir_Tcl_test IRac_test`, then the test binaries).

### Red run (tests present, IRac wiring reverted: `prev->quiet` replaced by `false` in `sendAc`)

Command: `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/red_green.sh red`. Full output: `ops/evidence/osa-t21/red.log`.

- `./test/ir_Tcl_test --gtest_filter='TestTcl112AcClass.*'` → **17/17 passed** (the class-level `setQuiet(false, true)` API is present, so this only covers the class; the red run targets the IRac wiring bug).
- `./test/IRac_test --gtest_filter='TestIRac.Tcl112*'` → **1 passed, 1 failed**: `TestIRac.Tcl112QuietOff`:
  - expected `"Model: 1 (TAC09CHSD), Type: 2, Quiet: Off"` but got the normal Type-1 frame `"Model: 1 (TAC09CHSD), Type: 1, Power: On, Mode: 3 (Cool), Temp: 24C, ..."` (exact pre-fix symptom: no quiet-off special message);
  - `decodeToState` returned `r.quiet == true` instead of `false`;
  - TEKNOPOINT case expected Type 2 `"Quiet: Off"` but got Type 1 `"Model: 2 (GZ055BE1), ..."`.
- Full binaries in red: `ir_Tcl_test` 24/24 (exit 0); `IRac_test` 86/87 (only new `TestIRac.Tcl112QuietOff` fails, exit 1).

### Green run (final commit `92a79fd5`)

Command: `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/red_green.sh green`. Full output: `ops/evidence/osa-t21/green.log`.

- `./test/ir_Tcl_test --gtest_filter='TestTcl112AcClass.*'` → **17/17 passed** (includes `SendingQuietOff`), exit 0.
- `./test/IRac_test --gtest_filter='TestIRac.Tcl112*'` → **2/2 passed** (includes `Tcl112QuietOff`), exit 0.
- Full `./test/ir_Tcl_test` → **24/24 passed**, exit 0.
- Full `./test/IRac_test` → **87/87 passed**, exit 0.
- `make -j16 -C test ir_Teknopoint_test && ./test/ir_Teknopoint_test` → **3/3 passed**, exit 0 (shared TCL protocol class sanity check).
- Compiler flags: `-g -Wall -Wextra -Werror -pthread -std=gnu++11 -DUNIT_TEST -D_IR_LOCALE_=en-AU` — no warnings/errors (`-Werror` clean).

### cpplint (matches `.github/workflows/Lint.yml`)

- `python -m cpplint --version` → cpplint 2.0.2 (fork), Windows Python 3.13.7.
- From repo root (picks up `CPPLINT.cfg`: `linelength=80`, `filter=-whitespace/indent_namespace`):
  `python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp src/ir_Tcl.cpp src/ir_Tcl.h src/IRac.cpp src/IRac.h test/ir_Tcl_test.cpp test/IRac_test.cpp`
  → "Done processing" for all six files, exit 0, 0 errors/warnings (the first run flagged `test/IRac_test.cpp: build/include_what_you_use` for `make_shared`; added `#include <memory>` and re-ran clean).

## 5. Unverified items / gaps

- No hardware testing (issue is host-only; no IR hardware available). Verification is via `IRsendTest`/`IRrecv` frame decode and `IRAcUtils::decodeToState`.
- Only `ir_Tcl_test`, `IRac_test`, and `ir_Teknopoint_test` were built/run; the full `make -C test run` across all ~60 test files and the Arduino/ESP8266 platform compile (`Build.yml`) were not run locally (unrelated protocol files untouched; cpplint clean). Note `IRac_test` was not stress-repeated like t19; the new test is deterministic (pure IR frame encode/decode, no timing).
- googletest was reused from the osa-t19 WSL tree (v1.12.x branch source archive), not fetched fresh via `make -C test install-googletest`.
- Tests were executed in the WSL-native copy `~/osa-t21-build` (byte-identical for the six changed files per `parity.sh`), not in-place under `G:/test/...` (9p filesystem).
- Behaviour note for reviewers: the stateful APIs (`IRac::sendAc(desired, prev)`, `next`/`_prev` used by the 0-arg `IRac::sendAc()` and thus the IRMQTTServer/CommonAcControl examples) now honour the previous quiet state; the legacy stateless `IRac::sendAc(vendor, ...)` overload has no previous state, so it explicitly assumes quiet was off for TCL112AC/TEKNOPOINT to keep quiet-on working. Without that special case, passing `&to_send` as `prev` (the existing idiom used to suppress toggles) would have suppressed the quiet-on message too — the same quirk `IRac::midea()` has upstream today.
- `IRac::tcl112()`'s public signature gained `const bool quiet_prev` right after `quiet` (MIDEA-style, no default), so external direct callers must pass the extra argument; the only in-repo caller (`sendAc`) and the two test calls were updated. A default-valued trailing parameter was not used to keep parameter order consistent with `IRac::midea(quiet, quiet_prev)` and `IRac::sharp(..., swingv, swingv_prev, ...)`.
- Pre-existing quirk observed (left untouched, out of scope): the special Type-2 frame is a shared fixed frame whose `isTcl()` returns true because `MsgType != kTcl112AcNormal`, so `toString()`/`toCommon()` report model 1 (`TAC09CHSD`) for the quiet special frame even for a TEKNOPOINT (`GZ055BE1`) unit; the following normal Type-1 frame now preserves the selected model (see section 6).
- No upstream push / PR opened (intentionally; read-only upstream per task).

## 6. Codex review follow-up (P2: GZ055BE1 model after a Quiet transition)

Review: `G:/test/opensourceaid/ops/evidence/osa-t21/review.md` (REQUEST CHANGES). Finding: `IRTcl112Ac::send()` restored the saved state after the special Quiet message and then forced `_.isTcl = true` on the normal Type-1 frame, so a GZ055BE1/Teknopoint unit that goes through the new Quiet-off path (or any Quiet transition) sent its normal frame as TAC09CHSD Model 1 instead of Model 2.

### Root cause and fix (`src/ir_Tcl.cpp` only, +3 / −5)

- `stateReset()`'s reset template had byte 12 = `0x00` (isTcl bit clear) even though its stored checksum `0x03` is the correct checksum for byte 12 = `0x80` (`sumBytes` of the first 13 bytes: `0x23+0xCB+0x26+0x01+0x00+0x24+0x03+0x07+0x40+0x80 = 0x103` → `0x03`). The template therefore looked like a GZ055BE1 state; the old `_.isTcl = true` line was masking that for default instances after a Quiet special frame. Changed the template byte 12 to `0x80` (default state is TAC09CHSD/TCL, checksum now consistent) and removed the forced assignment, so `setRaw(save)` restores the full saved state including its original model bit. `setModel(GZ055BE1)` clears the bit and it now stays cleared; default instances and explicit TAC09CHSD keep Model 1.
- Added `test/ir_Tcl_test.cpp` `TEST(TestTcl112AcClass, SendingQuietOffGZ055BE1)` (line 676): selects GZ055BE1, `setQuiet(false, true)`, `send()`, asserts two frames (`rawlen == 1 + 228 + 228`), first decodes as the shared Type 2 `"Model: 1 (TAC09CHSD), Type: 2, Quiet: Off"`, then `capture.decodeMitsubishi112(&ac._irsend.capture, 229)` and asserts `state[12] & 0x80 == 0` and the normal Type 1 frame is `"Model: 2 (GZ055BE1), Type: 1, Power: On, Mode: 3 (Cool), Temp: 24C, Fan: 2 (Low), Swing(V): 0 (Auto), On Timer: Off, Off Timer: Off"`, plus `ac.getModel() == GZ055BE1`.
- Added `test/IRac_test.cpp` `TEST(TestIRac, Tcl112QuietOffGZ055BE1)` (line 2219): drives `irac.tcl112(&ac, GZ055BE1, ..., quiet=false, quiet_prev=true, ...)` and decodes both frames from `ac._irsend` at offset 229, asserting the same special Quiet Off frame and the Model 2 normal frame with the requested settings.
- Existing default-TCL expectations (`SendingQuiet`, `SendingQuietOff`, `TestIRac.Tcl112`, `Tcl112QuietOff`) and explicit-TAC09CHSD expectations are unchanged and pass.

### Commands and results (final commit `1e9dbbd1`)

- `python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp src/ir_Tcl.cpp src/ir_Tcl.h src/IRac.cpp src/IRac.h test/ir_Tcl_test.cpp test/IRac_test.cpp` → "Done processing" all six, exit 0.
- `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/red_green.sh green` (output `ops/evidence/osa-t21/green.log`):
  - `./test/ir_Tcl_test --gtest_filter='TestTcl112AcClass.*'` → **18/18 passed** (includes `SendingQuietOffGZ055BE1`), exit 0.
  - `./test/IRac_test --gtest_filter='TestIRac.Tcl112*'` → **3/3 passed** (includes `Tcl112QuietOffGZ055BE1`), exit 0.
  - Full `./test/ir_Tcl_test` → **25/25 passed**, exit 0.
  - Full `./test/IRac_test` → **88/88 passed**, exit 0.
- `make -j16 -C test ir_Teknopoint_test && ./test/ir_Teknopoint_test` → **3/3 passed**, exit 0.
- `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/red_model.sh` (output `ops/evidence/osa-t21/red-model.log`): compiles the new tests against commit `92a79fd5`'s `src/ir_Tcl.cpp` (pre-follow-up). `SendingQuietOff` still passes (old forced bit masks default instances), but the new GZ055BE1 tests fail as expected: `ac.getModel()` returns 1 instead of 2, `capture.state[12] & 0x80` is 128, and the decoded normal frame is `"Model: 1 (TAC09CHSD), Type: 1, ..."` instead of `"Model: 2 (GZ055BE1), ..."`.
- `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/red_green.sh red` (output `ops/evidence/osa-t21/red.log`): regenerated on the new commit; `TestIRac.Tcl112QuietOff` still fails with the pre-fix IRac wiring (`IRac_test` 87/88), exit 1, and full `ir_Tcl_test` passes 25/25 (exit 0).
- `MSYS_NO_PATHCONV=1 wsl bash /mnt/g/test/work/scripts-osa-t21/parity.sh` → all six changed files `same` between `~/osa-t21-build` and the repo working tree; HEAD `1e9dbbd1bc9fb0b415fb217449808a5e1a3925e8`.
- `git status --short --branch` → `## osa/osa-t21` (clean). Still not pushed; no upstream contact.
- Remaining gaps are unchanged from section 5 (no hardware testing; only `ir_Tcl_test`, `IRac_test`, `ir_Teknopoint_test` built/run; googletest reused from the osa-t19 WSL tree; build/tests run in WSL-native copy). The special Type-2 frame continues to render Model 1 (`TAC09CHSD`) because `isTcl()` treats any non-normal message as TCL, which is pre-existing and outside this issue.
