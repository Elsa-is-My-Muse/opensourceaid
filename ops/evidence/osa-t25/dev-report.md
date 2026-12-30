# osa-t25 Developer Report — FreeRTOS/FreeRTOS-Plus-TCP issue #1440 (ACK+FIN in eSYN_RECEIVED is reset instead of accepted)

## Status

Fix implemented, tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1, Ninja 1.10.1), and committed
locally on `osa/osa-t25`. Nothing was pushed, commented, labelled, assigned, or opened upstream.

- **Current branch state (after round-2 review fix):**
  - **`3493375b5609452b07342bd38ed0468541524813`** — "Reject FIN ahead of the receive position in passive ACK+FIN" (round 2, parent `7cf344b8`, `Refs #1440`).
  - `7cf344b8e5ed580fec07ddc80575cb9a7ead1d80` — "Accept ACK+FIN in eSYN_RECEIVED instead of sending a RST" (round 1, parent `4765f192` = `origin/main`, `Fixes #1440`).
  - Branch `osa/osa-t25` is 2 commits ahead of `origin/main`; working tree clean for tracked files. Author/committer on both commits: `Elsa-is-My-Muse <chenkanghao001@outlook.com>`. No AI attribution trailer, no `Signed-off-by` (`.github/CONTRIBUTING.md` has no DCO requirement and no AI clause).
  - Two untracked items exist at the repo root (`CMakeCache.txt`, `CMakeFiles/`, timestamp 03:18 local) that were already present when this worker started round 2; they are not created by this task and were **not** committed.
- Cumulative diff vs `origin/main` (`4765f192`): 2 files changed, 573 insertions(+), 66 deletions(-)
  (`source/FreeRTOS_TCP_State_Handling.c`: 223 changed lines; `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c`: 416 changed lines).
- Repository clone: `G:/test/work/upstream/FreeRTOS-Plus-TCP`, built from WSL via
  `/mnt/g/test/work/upstream/FreeRTOS-Plus-TCP`. Submodules at pinned commits:
  `test/FreeRTOS-Kernel` `dbf70559b27d39c1fdb68dfb9a32140b6a6777a0` (V11.1.0),
  `tools/CMock` `bbfaf0425f358f58505710036ed2e0f1bc5cf911` (v2.5.3-44-gbbfaf04), plus nested
  `unity` `5204c1ba`, `c_exception` `71b47be7`, kernel ThirdParty ports `9c5bad7b`, `dc3afc6e`.
  `.gitmodules` sets `update = none`; submodules were fetched with
  `git -c submodule."tools/CMock".update=checkout -c submodule."test/FreeRTOS-Kernel".update=checkout submodule update --init --recursive`.

## Round-2 response to Codex review (`ops/evidence/osa-t25/review.md`, REQUEST CHANGES)

### Blocking finding — fixed

Review: empty ACK+FIN in eSYN_RECEIVED passed through the zero-length handshake assignment
(`rx.ulCurrentSequenceNumber = ulSequenceNumber`) before the FIN check, hiding a sequence gap; a FIN
at 1020 with RCV.NXT 1000 admitted and acknowledged 20 missing bytes.

Changes in `source/FreeRTOS_TCP_State_Handling.c` (commit `3493375b`):

1. **Preserve the receive position for passive ACK+FIN (lines 530–535).** The zero-length assignment
   is now guarded by
   `else if( ( ulReceiveLength == 0U ) && ( ( ucTCPFlags & tcpTCP_FLAG_FIN ) == 0U ) )`.
   Only a plain zero-length ACK still copies the segment sequence number into
   `rx.ulCurrentSequenceNumber` (plain ACK handling unchanged); an empty ACK+FIN in `eSYN_RECEIVED`
   keeps the prior receive position. (`eCONNECT_SYN` is handled by the preceding `if` branch.)
2. **Require the FIN to start exactly at the receive position (lines 588–620).** After restoring the
   received flags, `prvHandleFinReceived()` is called only when
   `( ulSequenceNumber + ulReceiveLength ) == pxTCPWindow->rx.ulCurrentSequenceNumber`. The shared
   helper's inherited tolerance for `lDistance == 1` (used by the `eESTABLISHED` state) is
   deliberately **not** applied to the handshake segment, so a one-byte gap is rejected as well. When
   the check fails, `xMayClose` stays `pdFALSE`: the socket still moves to `eESTABLISHED`, the
   existing refusal branch replies with a plain ACK (`ucTCPFlags = tcpTCP_FLAG_ACK`, length
   `IP + TCP + options`) for the unchanged `rx.ulCurrentSequenceNumber`, and no FIN is accepted
   (`bFinAccepted` unchanged, `prvTCPHandleFin()` not called) or sent (`bFinSent` unchanged).

Resulting behaviour for `ACK|FIN` in `eSYN_RECEIVED`:

| Case | Receive position | Result |
|---|---|---|
| FIN at `RCV.NXT` (seq = RCV.NXT, no payload) | unchanged (FIN consumed by `prvTCPHandleFin`) | ESTABLISHED then LAST_ACK; ACK\|FIN sent; `rx.ulCurrentSequenceNumber = FINseq + 1` |
| In-order payload + FIN (seq+len = RCV.NXT after `prvStoreRxData`) | equal | FIN accepted as above |
| FIN ahead by 20 bytes (seq 1020, RCV.NXT 1000) | 1000 unchanged | ESTABLISHED; plain ACK for 1000; no FIN accepted/sent |
| FIN ahead by 1 byte (seq 1001, RCV.NXT 1000) | 1000 unchanged | ESTABLISHED; plain ACK for 1000; no FIN accepted/sent (inherited distance-1 tolerance not applied) |
| FIN at RCV.NXT but Rx/Tx incomplete | helper refusal (inherited path) | ESTABLISHED; plain ACK; FIN not accepted (existing `FinRefused` test) |

New/updated unit tests in `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c`:

- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedSequenceGap` (line 733): empty ACK+FIN, FIN at
  seq 1020, RCV.NXT 1000, empty queues; `xTCPWindowRxEmpty`/`xTCPWindowTxDone` are **not** expected
  (a call fails the test). Asserts ESTABLISHED, plain ACK reply (40 bytes), `rx.ulCurrentSequenceNumber`
  unchanged at 1000, `rx.ulFINSequenceNumber` 1020, `bFinAccepted`/`bFinSent` false,
  `tx.ulFINSequenceNumber` 0.
- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedOneByteGap` (line 787): empty ACK+FIN, FIN at
  seq 1001, RCV.NXT 1000; same expectations (no FIN accepted/sent, receive position unchanged).
- `test_prvTCPHandleState_SynReceivedACKFINSequenceGap` (line 1770): same 20-byte gap through
  `prvTCPHandleState()` (dispatcher records `rx.ulFINSequenceNumber` 1020, `bFinRecv`, `bFinLast`,
  raises `rx.ulHighestSequenceNumber` to 1020); asserts ESTABLISHED, ACK reply via `prvSendData`,
  `rx.ulCurrentSequenceNumber` stays 1000, `bFinAccepted`/`bFinSent` false, no LAST_ACK state change,
  `tx.ulFINSequenceNumber` stays 0.
- Existing round-1 tests updated to realistic, internally consistent sequence fixtures and
  **network-order ACK numbers** matching `ulOurSequenceNumber + 1` (see #1444 note):
  - `ExpACKFINStateSynreceivedZeroData` (line 577): seq 1001 = RCV.NXT 1001, FIN 1001, ack
    `htonl(1001)`, `ulOurSequenceNumber` 1000; asserts `rx.ulCurrentSequenceNumber` becomes 1002.
  - `ExpACKFINStateSynreceivedWithData` (line 628): seq 2000 + 20 bytes = RCV.NXT 2020 = FIN 2020,
    ack `htonl(501)`, `ulOurSequenceNumber` 500; `rx.ulCurrentSequenceNumber` 2021 after accept.
  - `ExpACKFINStateSynreceivedFinRefused` (line 683): seq 0 = RCV.NXT 0 = FIN 0, ack
    `htonl(501)`, `ulOurSequenceNumber` 500; Rx incomplete → rx.ulCurrentSequenceNumber 1 (helper).
  - `SYNACKFINStateConnectSyn` (line 838): ack `htonl(501)`, `ulOurSequenceNumber` 500; still reset.
  - `test_prvTCPHandleState_SynReceivedACKFIN` (line 1708): seq = RCV.NXT = FIN 1001, ack
    `htonl(501)`, `ulOurSequenceNumber` 500; asserts `rx.ulCurrentSequenceNumber` 1002 after accept.

### Review notes addressed

- **Partial scope / `Fixes #1440`.** The issue also mentions `SYN|ACK|FIN` in `eCONNECT_SYN`; that
  case is still reset (task scope, "preserving other flag handling") and is documented by
  `test_prvHandleSynReceived_SYNACKFINStateConnectSyn`. The first commit's message contains
  `Fixes #1440`; amending it was not allowed in this round, so the follow-up commit uses `Refs #1440`
  and this report records the limitation. **Before upstream submission the PR description / squashed
  commit should say "Addresses #1440 (passive open ACK+FIN; SYN+ACK+FIN in eCONNECT_SYN still follows
  the existing reset behaviour)"** rather than `Fixes #1440`, so the issue is not auto-closed while
  the active-open case remains open (sibling issue #1439 covers simultaneous open / bare SYN in
  `eCONNECT_SYN`).
- **Coordination with PR #1444 (`fix/tcp-handshake-ack-validation`, open at head `190a46db`,
  updated 2026-12-30T10:07Z).** #1444 turns the handshake `else` into
  `else if( ulAckNumber != ( pxTCPWindow->ulOurSequenceNumber + 1U ) ) { prvTCPSendReset(...); }`,
  which sits after the flag check and therefore applies to both accepted forms (`ACK` and our
  `ACK|FIN`). Our new tests now set `ulOurSequenceNumber` to the ISS and `ulAckNr = htonl(ISS + 1)`.
  **Simulation performed (temporary, reverted, not committed):** applied #1444's exact `ulAckNumber`
  validation plus `prvTCPSendReset` branch on top of our source, rebuilt and ran the suite: all 8 of
  our tests pass; the only 5 failures are the 5 pre-existing tests that #1444 itself updates
  (`ExpSYNStateConnectSyn`, `ExpSYNStateConnectSynIPv6`, `ExpACKStateSynreceivedZeroData`,
  `ExpACKStateSynreceivedNonZeroDataWinScaling`, `prvTCPHandleState_SynReceivedFlagNotSyn`; "Function
  prvTCPSendReset called more times than expected"), matching #1444's own PR description ("Updates
  existing ... happy-path unit tests ... to set a valid handshake ulAckNr"). A textual merge
  conflict in the flag-check `if`/`else` region is expected because our commit rewrites the
  condition expression; rebasing either PR onto the other is mechanical. Our fix itself does not
  add ACK-number validation (left to #1444).
- **Network-order ACK fixtures.** All eight new tests set `ulAckNr = FreeRTOS_htonl(...)` with values
  matching `ulOurSequenceNumber + 1` (previously `ExpACKFINStateSynreceivedWithData` used raw `501`
  and several tests used `ulAckNr = 1`; `SYNACKFINStateConnectSyn` now uses `htonl(501)`).
- **Aggregate branch coverage.** In this WSL Ubuntu 22.04 / GCC 11.4 environment the full-suite
  `lcov 2.3.1` run after the fix reports: 40 source files, lines 99.9% (9950/9952), functions 100%
  (547/547), branches 99.5% rounded (5290/5319 = 99.45% raw). Compared with the round-1 run in the
  same environment (5286/5315, 9949/9951): **+1 executable line and +4 branches, all covered**; the
  uncovered count is unchanged (29 branches, 2 lines), all in untouched files
  (`FreeRTOS_IP.c` 97.7%, `FreeRTOS_RA.c` 97.1%, `FreeRTOS_Sockets.c` 98.8%, `FreeRTOS_Routing.c`
  99.1%, `FreeRTOS_DHCPv6.c` 99.6%, `FreeRTOS_ND.c` 99.5%, plus the 3 pre-existing branches in
  `FreeRTOS_TCP_State_Handling.c`). The raw 99.45% is therefore a pre-existing GCC 11-vs-CI
  (`ubuntu-latest`, GCC 13/15 gcov) environment effect, not a regression from this change. The
  coverage check should still be confirmed in CI / Ubuntu 24.04 before submission.

## Issue / policy verification (read-only `gh`)

- Last re-check 2026-12-30T19:56:24Z: issue #1440
  `{"state":"open","assignees":[],"comments":0,"labels":["bug"],"updated_at":"2026-12-29T00:01:30Z"}`,
  author `Fr3ya`; timeline contains only the reporter's `labeled` event (2026-12-29T00:01:32Z); no
  comments, no `assigned`/`cross-referenced`/`connected`/`referenced`/`closed` events.
- Open PRs: 57 (`gh pr list --state open --limit 1000 --json number | length`). Search
  `repo:FreeRTOS/FreeRTOS-Plus-TCP is:pr is:open eSYN_RECEIVED OR "prvHandleSynReceived" OR "ACK+FIN" OR "1440" OR "1444"`
  → #1444 (open, `mergedAt: null`, head `190a46db`), #1443 (open, `mergedAt: null`), #1355
  (unrelated `eCONNECT_SYN` timeout). `repo:... is:pr 1440` → only closed unrelated #440. PRs created
  after 2026-12-29T12:00Z: only #1445 (BitConfig overflow, unrelated). **No open PR implements
  ACK|FIN acceptance or claims #1440.**
- Policy: `.github/CONTRIBUTING.md` (fetched via `gh api`): PRs against latest `main`, check
  existing/recent PRs, open an issue for significant work (#1440 exists), FreeRTOS coding style,
  focused change, CI must pass, maintainer review, MIT. **No blanket CLA, DCO or AI clause**
  (licensing section notes a CLA may be requested for larger changes); generic GitHub PR template;
  no assignment gate. Nothing in policy blocks the change.
- Upstream actions taken: **none** (no comments, pushes, PRs, labels, assignment).

## Root cause and fix (cumulative, commits `7cf344b8` + `3493375b`)

`prvHandleSynReceived()` in `source/FreeRTOS_TCP_State_Handling.c` masked received flags with
`ACK | RST | SYN | FIN` and required exactly `ACK` (or `SYN | ACK` in `eCONNECT_SYN`), so a legal
`ACK | FIN` completing a passive open fell into the error branch: `vTCPStateChange(..., eCLOSE_WAIT)`
and a RST reply, dropping any payload. RFC 793 §3.9 (SYN-RECEIVED) requires accepting the ACK
(→ ESTABLISHED) and then processing the FIN as in ESTABLISHED.

`source/FreeRTOS_TCP_State_Handling.c`:

1. **`prvHandleFinReceived()` helper (lines 331–425)** — the FIN-acceptance block previously inline
   in `prvHandleEstablished()` (now lines 729–735) was extracted verbatim and is shared by
   `prvHandleEstablished()` and `prvHandleSynReceived()`. Semantics unchanged for ESTABLISHED:
   compute `lDistance`, when no FIN sent check `xTCPWindowRxEmpty()`/`xTCPWindowTxDone()`, refuse if
   Rx/Tx incomplete or `lDistance > 1` (updating `rx.ulCurrentSequenceNumber` when acceptable),
   otherwise set `bFinAccepted` and call `prvTCPHandleFin()`. Returns reply length, sets `*pxMayClose`.
2. **Flag check in `prvHandleSynReceived()` (lines 456–479)** — `ucFlagsReceived = ucTCPFlags & ucFlagsMask`;
   `ACK | FIN` accepted in `eSYN_RECEIVED` in addition to `ucExpect`. Everything else unchanged:
   `ACK` or `SYN|ACK` in `eCONNECT_SYN`, `SYN|ACK` in `eSYN_RECEIVED`, `ACK|FIN|RST`, `SYN|ACK|FIN`
   in `eCONNECT_SYN`, etc. still send RST and move to `eCLOSE_WAIT`.
3. **Zero-length handshake assignment (lines 530–535)** — skipped for a passive `ACK+FIN`; plain
   zero-length `ACK` still sets `rx.ulCurrentSequenceNumber = ulSequenceNumber`.
4. **FIN processing after transition to ESTABLISHED (lines 588–625)** — restore the received flags
   into the header (the reply code above may have replaced them with the ACK flags) so
   `prvTCPHandleFin()` sees the FIN; require `ulSequenceNumber + ulReceiveLength ==
   rx.ulCurrentSequenceNumber` (exact position; refuses 1-byte and larger gaps) before calling
   `prvHandleFinReceived()`; if refused or not accepted, reply with a plain ACK for the unchanged
   receive position. Accepted FIN sends ACK|FIN and enters `eLAST_ACK` (the stack's existing
   ESTABLISHED FIN convention), reaching `eCLOSE_WAIT` when the peer acknowledges the FIN;
   `vTCPStateChange(eESTABLISHED)` fires first so accept/connect notification still happens.

## Changed files (vs `origin/main` `4765f192`)

1. `source/FreeRTOS_TCP_State_Handling.c` — helper extraction, ACK|FIN acceptance in
   `eSYN_RECEIVED`, receive-position preservation and exact FIN sequence check; unused locals
   `bRxComplete`, `bTxDone`, `lDistance` removed from `prvHandleEstablished()`.
2. `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c` — 8 new C90
   tests (5 round-1 + 3 gap regressions), mock-based, `vTCPStateChange_Expect(pxSocket, state)` used
   to assert ESTABLISHED/LAST_ACK and `htonl()` ACK/sequence fixtures.

## Build and test results (round 2, final committed source `3493375b`)

Environment: WSL2 `Ubuntu-22.04`, `Linux 6.18.58.1-microsoft-standard-WSL2`, `gcc (Ubuntu
11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, `ninja 1.10.1`, `make 4.3`. No Ruby, unifdef or
lcov installed; local prefixes (no sudo):
- Ruby 3.0.2 (`ruby3.0`/`libruby3.0` `3.0.2-7ubuntu2.14` debs → `~/osa-t25-ruby/root`, wrapper
  `~/osa-t25-tools/bin/ruby`).
- unifdef 2.10 (`unifdef`+`unifdefall`) and lcov 1.15 debs in `~/osa-t25-tools/root` (lcov 1.15
  lacks `--ignore-errors inconsistent`; coverage used lcov 2.3.1 tarball + extracted Ubuntu perl
  modules in `~/osa-t25-tools/lcov2`).
- Scratch scripts (`setup-env.sh`, `rebuild.sh`, `final-verify.sh`, `aubsan-state.sh`,
  `prev-repro.sh`, `gcov-state.sh`, `lcov-full.sh`, ...) are in `G:/test/work/osa-t25-scripts/`,
  outside the repository.

| Command | Result |
|---|---|
| `cmake -S /mnt/g/test/work/upstream/FreeRTOS-Plus-TCP/test/unit-test -B /home/elsa/osa-t25-build -DSANITIZE=` then `ninja -C /home/elsa/osa-t25-build` | rc 0, 1025 steps; no compiler warnings (only CMock's "No function prototypes found!" and Ruby CRLF-shebang warning from extracted Ubuntu scripts) |
| `/home/elsa/osa-t25-build/bin/tests/FreeRTOS_TCP_State_Handling_utest` | **65 Tests 0 Failures 0 Ignored — OK** (57 pre-existing + 8 new) |
| `ctest --test-dir /home/elsa/osa-t25-build -E system --output-on-failure` (gcda deleted first) | **60/60 passed, 0 failed** |
| ASan/UBSan: `cmake ... -B /home/elsa/osa-t25-build-aubsan -DSANITIZE=address,undefined && ninja ... FreeRTOS_TCP_State_Handling_utest && ASAN_OPTIONS=detect_odr_violation=0 .../FreeRTOS_TCP_State_Handling_utest` | build rc 0; **65 Tests 0 Failures — OK** |
| Regression proof vs round-1 commit: `git checkout 7cf344b8 -- source/FreeRTOS_TCP_State_Handling.c`, fresh configure/build in `/home/elsa/osa-t25-build-prev`, run utest | **65 Tests 3 Failures**: `test_prvHandleSynReceived_ExpACKFINStateSynreceivedSequenceGap`, `..._OneByteGap`, `test_prvTCPHandleState_SynReceivedACKFINSequenceGap` all fail (`Function xTCPWindowRxEmpty. Called more times than expected.` — the old code accepted the gapped FIN). Source restored, sha1 verified (`bdc401221e73996ca3ccffa7ce18ab3e0877966f`) |
| Regression proof vs base `4765f192` (round 1, 5-test version of the file) | 62 tests, 4 failures: the four ACK\|FIN acceptance tests fail on baseline (`Function vTCPStateChange. Called earlier than expected.` — RST/CLOSE_WAIT path); `SYNACKFINStateConnectSyn` passes |
| #1444 simulation: temporarily added #1444's `ulAckNumber` validation + `prvTCPSendReset` branch, rebuild, run utest | 65 tests, 5 failures — all 5 are pre-existing tests that #1444 itself updates; all 8 new tests pass. Reverted; source sha1 re-verified |
| `gcov -b -c` on `FreeRTOS_TCP_State_Handling.c.o` after the State_Handling utest | **Lines 99.69% of 323, Branches executed 100% of 152, taken 98.03% (149/152)**; `prvHandleFinReceived` 100% blocks, `prvHandleSynReceived` 100% blocks (called 17 times), `prvHandleEstablished` 100% blocks. The 3 never-taken branches are the same pre-existing ones in untouched code: `prvTCPPendingOptionsLength()` line 825 (`uxLength = tcpTCP_OPT_MSS_LEN`, no utest sets `bMssChange`), the passing `configASSERT(uxOptionsLength <= tcpSYN_ACK_OPTIONS_LENGTH)` at line 1024, and `prvTCPSocketCopy()` `pxPeerSocket != NULL` branch at line 1233 |
| Full-suite lcov 2.3.1 after full ctest (`--capture --rc branch_coverage=1 --ignore-errors inconsistent`, removing `*FreeRTOS-Kernel*`, `*portable*`, `*stubs*`) | 40 files: **lines 99.9% (9950/9952), functions 100% (547/547), branches 99.5% rounded (5290/5319 = 99.45%)**; `FreeRTOS_TCP_State_Handling.c` 99.7% lines (323), 100% functions (13), 98.0% branches (152). Round 1 in the same environment: 9949/9951 lines, 5286/5315 branches → delta +1 line, +4 branches, all covered |

## Gaps / notes

- **Unit-level verification only.** No wire-level/scapy/target test was run. The payload path relies
  on `prvStoreRxData()`'s existing `eTCPState >= eSYN_RECEIVED` handling; `prvCheckRxData`,
  `prvStoreRxData`, `prvSetOptions`, `prvSendData` and the window helpers are mocked in the
  State_Handling suite.
- **Partial scope vs issue #1440.** `SYN|ACK|FIN` in `eCONNECT_SYN` (mentioned in the issue body) is
  still reset; that is intentional under this task's scope ("preserving other flag handling") and
  covered by a regression test. Commit `7cf344b8` says `Fixes #1440`; the follow-up commit
  `3493375b` says `Refs #1440`. Since amending was disallowed, the PR description / squashed message
  should state the partial scope (see above) and the owner may decide whether to implement the
  active-open case or leave it to a follow-up (sibling issue #1439 covers simultaneous open / bare
  SYN in `eCONNECT_SYN`, touching the same block).
- **Overlap with open PR #1444 (yu830).** #1444 modifies the same flag-check/`else` region
  (ACK-number validation + `prvTCPSendReset`) and also changes `prvHandleSynReceived()`'s parameter
  to non-const. Merge conflict likely in lines 456–479 / the `else` chain; our simulation shows the
  two changes are behaviourally compatible and all 8 of our tests pass with #1444's validation
  applied, leaving only #1444's own updates to the 5 pre-existing tests. #1443 (re-listen reuse
  socket on RST) is orthogonal.
- **Coverage environment.** CI (`ubuntu-latest`, GCC 13/15) expects `branch-coverage-min: 99.5` and
  `line-coverage-min: 99.9`. Locally on GCC 11 the same full-suite run gives 99.9% lines and 99.45%
  raw branches; uncovered branches are unchanged (29) and all in untouched files, and the new code
  adds only covered lines/branches (+1 line, +4 branches, all taken). Should be confirmed in CI or
  on Ubuntu 24.04 with lcov 2.x before submission. `lcov 1.15` from Ubuntu 22.04 cannot parse the
  repo's `coverage.cmake` `--ignore-errors inconsistent`, so the `coverage` target was not run via
  cmake; the equivalent lcov 2.3.1 capture/remove commands were run on ctest results instead.
- Human prerequisites before upstream submission: none required by `.github/CONTRIBUTING.md`
  (no blanket CLA/DCO/AI clause; a CLA may be requested for larger changes). Upstream push, PR
  creation and any comment need recorded owner approval per hub policy; nothing was sent upstream.
- Local tooling artifacts left in WSL: `~/osa-t25-ruby`, `~/osa-t25-tools`, `~/osa-t25-build`,
  `~/osa-t25-build-aubsan`, `~/osa-t25-build-baseline`, `~/osa-t25-build-prev`, `~/osa-t25-gcov`;
  scratch scripts in `G:/test/work/osa-t25-scripts/`. Repository working tree clean at `3493375b` on
  `osa/osa-t25`; `origin` was not pushed to.
