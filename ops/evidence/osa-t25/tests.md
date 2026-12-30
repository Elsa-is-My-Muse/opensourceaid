# osa-t25 — Independent Test/Verification Report (FreeRTOS/FreeRTOS-Plus-TCP issue #1440)

**Date:** 2026-12-31 (CST)
**Verifier:** dispatched test worker (orca task_39d8499238c7)
**Branch / Commit:** `osa/osa-t25` / `7cf344b8e5ed580fec07ddc80575cb9a7ead1d80` (parent `4765f192b0e69d3eec9996066187ac1358ff0432`)
**Verdict:** **PASS** for the commit content — with one important workspace caveat: the shared worktree became dirty during verification due to a concurrent process (see "Concurrent workspace changes" below). All results below were produced against a clean isolated copy of commit `7cf344b8` (built in WSL outside the repo).

---

## 1. Repository / issue checks

| Check | Result |
|---|---|
| Repo state at start (03:15 CST) | `git status --porcelain` **empty**, branch `osa/osa-t25`, HEAD = `7cf344b8e5ed580fec07ddc80575cb9a7ead1d80` (verified on Windows side; WSL-side `git status` shows CRLF-only diff noise because the Windows checkout has CRLF line endings and `core.autocrlf=false`, 869 files / same line counts) |
| Log | `7cf344b8 Accept ACK+FIN in eSYN_RECEIVED instead of sending a RST` on top of `4765f192 Fix IPv6 extension header bounds validation (#1379)`; 1 commit ahead of base |
| Diff scope | 2 files, +383/-65: `source/FreeRTOS_TCP_State_Handling.c` (+209/-65 region incl. new `prvHandleFinReceived()` helper) and `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c` (+239: 5 new tests). No other files, no submodule changes. |
| Issue #1440 (`gh api`, 03:28 CST) | `state: OPEN`, `assignees: []`, `comments: 0`, labels `["bug"]`, author `Fr3ya`, created/updated 2026-12-29. Timeline: only the reporter's `labeled` event; no `assigned`/`cross-referenced`/`closed` events. |
| Competing PRs (`gh pr list --search`) | No open PR claims #1440: search `1440` → 0; `ACK FIN eSYN_RECEIVED` → 0; `prvHandleSynReceived` → only **#1444** (yu830, "Validate ACK number in prvHandleSynReceived() before entering eESTABLISHED", fixes #1442 — touches the same flag-check region but does not implement ACK|FIN acceptance; textual conflict risk). Sibling **#1443** (yu830, "Re-listen reuse socket when transitioning from eSYN_RECEIVED to eCLOSED", fixes #1441) is orthogonal. |
| Upstream side effects | None performed by this verifier (no push/comment/PR/label/assign). |

## 2. Diff inspection (commit `7cf344b8`)

- `prvHandleSynReceived()` now computes `ucFlagsReceived = ucTCPFlags & ucFlagsMask` and accepts `ACK | FIN` **only** when `eTCPState == eSYN_RECEIVED` (in addition to the existing `ACK` / `SYN|ACK` expectations). All other masked combinations (bare FIN, RST-containing, `SYN|ACK|FIN` in `eCONNECT_SYN`, etc.) still take the RST + `eCLOSE_WAIT` path.
- On acceptance, the existing flow sets the handshake reply, calls `vTCPStateChange(pxSocket, eESTABLISHED)`, then if FIN is present: restores the received flags into `pxTCPHeader->ucTCPFlags` (the earlier block may have overwritten them with the handshake ACK), calls the new shared helper `prvHandleFinReceived()` (extracted verbatim from `prvHandleEstablished()`), and on refusal (`xMayClose == pdFALSE`) replies with a plain ACK (not RST).
- `prvHandleFinReceived()` is a faithful extraction of the previous inline FIN block (Rx-empty/Tx-done checks, `lDistance` checks, `rx.ulCurrentSequenceNumber = ulFINSequenceNumber + 1` on acceptable refused FIN, `prvTCPHandleFin()` on acceptance). `prvHandleEstablished()` behaviour is unchanged apart from calling the helper; only obviously dead locals were removed.
- `prvTCPHandleFin()` sends FIN|ACK and moves to `eLAST_ACK`; final peer ACK moves to `eCLOSE_WAIT`. This matches the stack's existing ESTABLISHED FIN semantics (the issue's "CLOSE-WAIT" is reached after the LAST_ACK round-trip). Accept notification (`eESTABLISHED`) fires before the FIN processing.
- **Edge-case observation (not a test failure):** for a zero-length `ACK|FIN` in `eSYN_RECEIVED`, the pre-existing `else if (ulReceiveLength == 0U) pxTCPWindow->rx.ulCurrentSequenceNumber = ulSequenceNumber;` branch runs *before* `prvHandleFinReceived()`, so `lDistance` becomes 0 and the FIN sequence-gap guard (`lDistance > 1`) cannot trigger on that path; an out-of-sequence zero-data ACK|FIN would be accepted. No committed test covers this. (See "Concurrent workspace changes" — the uncommitted edits present in the worktree at the end of my run add exactly this guard plus 3 tests.)
- Unit tests added by the commit: 4 ACK|FIN-acceptance tests + 1 control test (`SYN|ACK|FIN` in `eCONNECT_SYN` still RST). Tests use existing CMock style and `vTCPStateChange_Expect` to assert transitions.

## 3. Environment

WSL2 `Ubuntu-22.04`, `gcc 11.4.0`, `cmake 3.22.1`, Ninja; locally extracted Ruby 3.0.2 + unifdef via dev harness `G:/test/work/osa-t25-scripts/setup-env.sh` (no system Ruby). Independent build directories created by me under `/home/elsa/verify-t25-*` (since removed). Full source trees for both HEAD and baseline were copied to WSL so no tracked file in `G:/test/work/upstream/FreeRTOS-Plus-TCP` was touched by me:
- **HEAD tree** (`/home/elsa/verify-t25-src-head`): working tree copy + `git archive HEAD | tar -x` overlay, verified byte-identical to `git show HEAD:<file>` for both changed files.
- **Baseline tree** (`/home/elsa/verify-t25-src-baseline`): same tree with `source/FreeRTOS_TCP_State_Handling.c` replaced by `git show 4765f192:...` (verified byte-identical to parent), test file verified identical to HEAD's test file (LF/CRLF-normalized). Never touched the real repo.

## 4. Test results — commit `7cf344b8` (isolated HEAD tree)

| Step | Result |
|---|---|
| `cmake -G Ninja -S <head>/test/unit-test -B <build> -DSANITIZE=` | rc 0 |
| `ninja` full build | **rc 0**, 1192/1192 steps; no compiler warnings (only CMock's normal "No function prototypes found!" notice) |
| `bin/tests/FreeRTOS_TCP_State_Handling_utest` | **62 Tests 0 Failures 0 Ignored — OK** (57 pre-existing + 5 new; all 5 new tests PASS: `...ExpACKFINStateSynreceivedZeroData`, `...WithData`, `...FinRefused`, `...SYNACKFINStateConnectSyn`, `prvTCPHandleState_SynReceivedACKFIN`) |
| `ctest --test-dir <build> -E system --output-on-failure` | **60/60 passed, 0 failed** (0.09 s); includes `FreeRTOS_TCP_State_Handling_utest`, `..._IPv4_utest`, `..._IPv6_utest` all Passed |
| ASan/UBSan build (`-DSANITIZE=address,undefined`, `-fno-sanitize-recover`) + run | build rc 0; **62 Tests 0 Failures — OK**, rc 0, **no sanitizer diagnostics** (no AddressSanitizer/UBSan/runtime error lines), `ASAN_OPTIONS=detect_odr_violation=0` |

## 5. Baseline reproduction (parent `4765f192` source + HEAD tests)

| Step | Result |
|---|---|
| Configure + build baseline `FreeRTOS_TCP_State_Handling_utest` | rc 0 |
| Run | rc **4**: **62 Tests 4 Failures 0 Ignored** |
| Failures | Exactly the 4 new ACK|FIN-acceptance tests fail: `test_prvHandleSynReceived_ExpACKFINStateSynreceivedZeroData` (line 601), `...WithData` (653), `...FinRefused` (703), `test_prvTCPHandleState_SynReceivedACKFIN` (1628), all with `Function vTCPStateChange. Called earlier than expected.` (baseline takes the RST/`eCLOSE_WAIT` path instead of `eESTABLISHED`). |
| Control test | `test_prvHandleSynReceived_SYNACKFINStateConnectSyn` **passes** on baseline (eCONNECT_SYN unchanged). |

Confirmed: the new ACK|FIN tests fail on unfixed source and pass on HEAD.

## 6. Coverage (gcov 11.4, after running State_Handling utest on isolated HEAD build)

- `FreeRTOS_TCP_State_Handling.c`: **Lines 99.69% of 322 (1 uncovered line), Branches executed 100% of 148, taken 97.97% (145/148)** — matches dev report.
- Function blocks: `prvHandleFinReceived called 19 returned 100% blocks executed 100%`, `prvHandleSynReceived called 14 returned 100% blocks executed 100%`, `prvHandleEstablished called 16 returned 100% blocks executed 100%`, `prvTCPHandleFin called 12 ... 100%`.
- Uncovered line: line 813 `uxLength = tcpTCP_OPT_MSS_LEN;` in untouched `prvTCPPendingOptionsLength()`; 3 never-taken branches (gcov lines 945, 1198, 1434) are in pre-existing untouched code. Every new/changed line and branch is covered.
- Full-suite lcov report from the dev report was not re-run independently (lcov 1.15 in Ubuntu 22.04 cannot parse the repo's lcov 2.x `--ignore-errors inconsistent` invocation; lcov 2.3.1 was unpacked by the dev under `~/osa-t25-tools/lcov2` but I did not re-execute it). The gcov result for the changed file is independent and confirms full coverage of the new code.

## 7. Concurrent workspace changes (important)

- The worktree was **clean at 03:15 CST** when this verification began (Windows-side `git status` empty, HEAD `7cf344b8`).
- During my build (03:22–03:23 CST), another process (not this verifier) modified the two tracked files in `G:/test/work/upstream/FreeRTOS-Plus-TCP` and left untracked `CMakeCache.txt` + `CMakeFiles/` at the repo root (in-source CMake cache, timestamp 03:18; cache dir points to `/mnt/g/test/work/upstream/FreeRTOS-Plus-TCP`). The edits were still growing between 03:25 and 03:29.
- Nature of the uncommitted edits (inspected via `git diff`): a sequence-gap guard in `prvHandleSynReceived()` (keep `rx.ulCurrentSequenceNumber` when FIN is present in zero-length segment; require `ulSequenceNumber + ulReceiveLength == rx.ulCurrentSequenceNumber` before `prvHandleFinReceived()`) plus 3 tests (`...ExpACKFINStateSynreceivedSequenceGap`, `...OneByteGap`, `prvTCPHandleState_SynReceivedACKFINSequenceGap`). They are **not** part of commit `7cf344b8` and were not what I verified.
- My first full build in the live worktree (03:18–03:24) therefore compiled a mix of pre/post-edit files and reported 65 tests / 3 failures — an artifact of the concurrent mutation, **not** a result for the commit and not a failure of the committed code. All reported results in sections 4–6 were re-run cleanly against the isolated commit tree.
- Final state at 03:29 CST: HEAD still `7cf344b8`, worktree **dirty** with the uncommitted edits above (`source/FreeRTOS_TCP_State_Handling.c` +26/-?, `utest.c` ~+189/-17 at last check) and untracked `CMakeCache.txt`/`CMakeFiles/`. I did not revert or modify these (not mine). The coordinator should check whether a parallel worker owns them and clean the worktree before any upstream submission; if those edits are intended, they need to be committed and re-verified (and the untracked CMake artifacts removed).

## 8. Cleanup

- Removed all my WSL directories/logs: `/home/elsa/verify-t25-src-head`, `verify-t25-build-head`, `verify-t25-build-head-aubsan`, `verify-t25-head-gcov`, `verify-t25-build`, `verify-t25-build-aubsan`, `verify-t25-src-baseline`, `verify-t25-build-baseline`, `verify-t25-*.log` (verified none remain). Dev's pre-existing `~/osa-t25-*` artifacts were left untouched.
- No tracked file in the repository was modified by me; no commit, push, PR, issue comment, label, or assignment was made. The only file written under `G:/test/opensourceaid/ops/evidence/osa-t25/` is this `tests.md`.

## 9. Summary

- **PASS** on commit `7cf344b8`: clean tree and correct HEAD at start; issue #1440 open/unassigned/no competing PR; State_Handling utest 62/62; full ctest 60/60; ASan/UBSan clean 62/62; new ACK|FIN tests fail 4/62 on parent source and the control test still passes; changed file gcov 99.69% lines and 100% blocks for all new/changed functions.
- **Caveat:** the shared worktree is no longer clean — another process added uncommitted sequence-gap handling + 3 tests (and stray CMake files in repo root) during my run. That work is uncommitted and unverified here. Also note the minor zero-data FIN sequence-gap edge case in the committed code described in section 2.
