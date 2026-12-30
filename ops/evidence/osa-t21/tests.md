# osa-t21 independent verification — crankyoldgit/IRremoteESP8266 issue #2312

Verifier: independent testing worker; date 2026-12-31.
Repo: `G:/test/work/upstream/IRremoteESP8266-t21`, branch `osa/osa-t21`.
Verdict: **PASS**

## 1. Tree / commit / issue state

- `git status --porcelain` → empty (clean); `git branch --show-current` → `osa/osa-t21`; `git rev-parse HEAD` → `1e9dbbd1bc9fb0b415fb217449808a5e1a3925e8` (matches task). Base `1e2f0f3e` is the parent range base.
- `git diff --stat 1e2f0f3e..HEAD`: 6 files, +268 / −11:
  `src/IRac.cpp` (+24/−2 region), `src/IRac.h`, `src/ir_Tcl.cpp`, `src/ir_Tcl.h`, `test/IRac_test.cpp`, `test/ir_Tcl_test.cpp`.
- `gh api repos/crankyoldgit/IRremoteESP8266/issues/2312` (2026-12-31):
  - `state: open`, `assignees: []`, `comments: 0`, `labels: []`, title `"TCL112AC: IRac can turn Quiet on but never off"`.
  - `comments` endpoint length 0.
  - Timeline filtered for `cross-referenced|assigned|connected|commented|closed` → `[]` (no linked/competing PR, no claim).
  - `gh search prs --repo crankyoldgit/IRremoteESP8266 "2312"` → none.
  - `gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search "TCL112 OR TEKNOPOINT OR quiet"` → only unrelated PRs #2297, #2298, #2300, #2131, #2030, #2270.
- No upstream writes made.

## 2. Diff inspection (brief)

- `src/ir_Tcl.h/.cpp`: adds `IRTcl112Ac::setQuiet(const bool on, const bool prev)` (mirrors `IRMideaAC`); `stateReset()` template byte 12 changed `0x00 → 0x80` (default TAC09CHSD/TCL bit, matching stored checksum `0x03`); `send()` no longer forces `_.isTcl = true` after restoring the saved state, so an explicitly selected `GZ055BE1` model survives a Quiet transition.
- `src/IRac.h/.cpp`: `IRac::tcl112()` gains `quiet_prev` after `quiet`; `sendAc(desired, prev)` derives `quiet_prev` from `prev` only when same protocol and model, else `false`; stateless `sendAc(vendor, ...)` for TCL112AC/TEKNOPOINT passes a copy with `quiet = false` as prev so quiet-on still emits the special frame; adds `OUTPUT_DECODE_RESULTS_FOR_UT(ac)` (UT-only hook, empty in production) in the TCL case.
- `test/ir_Tcl_test.cpp`: `SendingQuietOff` and `SendingQuietOffGZ055BE1` regression tests. `test/IRac_test.cpp`: updated existing `tcl112()` calls, new `Tcl112QuietOff` and `Tcl112QuietOffGZ055BE1` via `sendAc(desired, prev)`.
- Fix is minimal and consistent with issue #2312's suggested approach (pass previous quiet into `IRac::tcl112()`). Pre-existing quirk that the shared Type-2 special frame always renders Model 1 (`isTcl()` returns true for non-normal frames) is documented in tests and out of scope.

## 3. Build / test results (WSL2 Ubuntu 22.04, g++ 11.4.0)

Fresh copy of the working tree (excluding `.git`) to WSL-native `~/osa-t21-verify`, googletest v1.12.x copied from `~/osa-t19-build/lib/googletest` (gitignored `lib/`). Build flags include `-Wall -Wextra -Werror -std=gnu++11 -DUNIT_TEST`; no warnings/errors.

| Command | Result |
|---|---|
| `make -j16 -C test run-ir_Tcl` | **25/25 passed** (incl. `SendingQuietOff`, `SendingQuietOffGZ055BE1`), exit 0 |
| `make -j16 -C test run-IRac` | **88/88 passed** (incl. `Tcl112QuietOff`, `Tcl112QuietOffGZ055BE1`), exit 0 |
| `make -j16 -C test run-ir_Teknopoint` | **3/3 passed**, exit 0 |
| `python -m cpplint --extensions=c,cc,cpp,ino --headers=h,hpp src/ir_Tcl.cpp src/ir_Tcl.h src/IRac.cpp src/IRac.h test/ir_Tcl_test.cpp test/IRac_test.cpp` | cpplint 2.0.2, all six "Done processing", exit 0, 0 warnings |

## 4. Red check with pre-fix `src/ir_Tcl.cpp` (commit 92a79fd5's version, in throwaway WSL copy only)

- Replaced `src/ir_Tcl.cpp` in `~/osa-t21-verify` with `git show 92a79fd5:src/ir_Tcl.cpp`, rebuilt `ir_Tcl_test` and `IRac_test`:
  - `TestTcl112AcClass.SendingQuietOffGZ055BE1` → **FAILED** (normal frame rendered `"Model: 1 (TAC09CHSD), Type: 1, ..."` instead of `Model: 2 (GZ055BE1)`).
  - `TestIRac.Tcl112QuietOffGZ055BE1` → **FAILED** (same Model 1 vs Model 2 mismatch).
- Confirms the new GZ055BE1 regression tests actually catch the model-preservation bug fixed by HEAD.

## 5. Constraints honoured

- No tracked repo file modified (`git status --porcelain` empty before and after); no commit, push, PR, or GitHub comment.
- Only this file (`ops/evidence/osa-t21/tests.md`) was written; builds/tests ran in the disposable WSL copy `~/osa-t21-verify`.

## 6. Notes / gaps

- No hardware test (not available); verification is via IR frame encode/decode and `IRAcUtils::decodeToState`.
- Only the three affected test binaries were built/run, matching the task scope; full `make -C test run` suite was not run.
