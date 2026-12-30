# osa-t25 Developer Report — FreeRTOS/FreeRTOS-Plus-TCP issue #1440 (ACK+FIN in eSYN_RECEIVED is reset instead of accepted)

## Status

Fix implemented, tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1, Ninja 1.10.1), and committed
locally on `osa/osa-t25`. Nothing was pushed, commented, labelled, assigned, or opened upstream.

- **Commit: `7cf344b8e5ed580fec07ddc80575cb9a7ead1d80`** (single commit, parent `4765f192b0e69d3eec9996066187ac1358ff0432`
  = `origin/main`, branch `osa/osa-t25`, 1 ahead of `origin/main`, working tree clean).
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (same identity as prior osa tasks).
- No AI attribution trailer and no `Signed-off-by` (`.github/CONTRIBUTING.md` has no DCO/CLA-required
  rule for small changes and no AI clause); commit message ends with `Fixes #1440`.
- Repository clone: `G:/test/work/upstream/FreeRTOS-Plus-TCP` (Windows side), built from WSL via
  `/mnt/g/test/work/upstream/FreeRTOS-Plus-TCP`. Submodules checked out at the pinned commits:
  `test/FreeRTOS-Kernel` `dbf70559b27d39c1fdb68dfb9a32140b6a6777a0` (V11.1.0),
  `tools/CMock` `bbfaf0425f358f58505710036ed2e0f1bc5cf911` (v2.5.3-44-gbbfaf04), plus their nested
  submodules (`unity` `5204c1ba`, `c_exception` `71b47be7`, kernel ThirdParty ports `9c5bad7b`,
  `dc3afc6e`). `.gitmodules` sets `update = none`, so submodules were fetched with
  `git -c submodule."tools/CMock".update=checkout -c submodule."test/FreeRTOS-Kernel".update=checkout submodule update --init --recursive`.

## Issue / policy verification (read-only `gh`, 2026-12-31 02:40–03:15 CST / 2026-12-30 18:40–19:15 UTC)

- Issue #1440, re-checked at 2026-12-30T19:14:52Z:
  `{"state":"open","assignees":[],"comments":0,"labels":["bug"],"title":"[BUG] Segment with ACK+FIN in eSYN_RECEIVED is reset instead of being accepted","created_at":"2026-12-29T00:01:30Z","updated_at":"2026-12-29T00:01:30Z"}`,
  author `Fr3ya`. The only timeline event is the reporter's own `labeled` event (2026-12-29T00:01:32Z);
  no `assigned`, `cross-referenced`, `connected`, `referenced` or `closed` events, no comments
  (`/comments` empty). Issue body asks to accept ACK in SYN-RECEIVED (move to ESTABLISHED, deliver
  payload, then process FIN) per RFC 793 §3.9, and notes the same applies to `SYN|ACK|FIN` in
  `eCONNECT_SYN`.
- Competing-PR checks (requested by the task brief; sibling PRs #1443/#1444 are unrelated):
  - `gh pr list -R FreeRTOS/FreeRTOS-Plus-TCP --state open --limit 1000 --json number --jq length` → **57** open PRs.
  - `gh pr list ... --json number,title,author,createdAt,headRefName` filtered for `syn|1440|1443|1444|1445|ack|fin|rst|tcp_State|HandleSyn`:
    - `#1444` yu830 `fix/tcp-handshake-ack-validation` "Validate ACK number in prvHandleSynReceived() before entering eESTABLISHED" — fixes #1442; adds `ulAckNr` validation/RST, does **not** implement ACK|FIN acceptance. **Touches the same function/flag-check region**, so textual conflict risk exists if it lands first (noted in Gaps).
    - `#1443` yu830 `fix/reuse-socket-rst-syn-received` "Re-listen reuse socket when transitioning from eSYN_RECEIVED to eCLOSED" — fixes #1441 (RST path / socket reuse), unrelated to FIN acceptance.
    - `#1445` wescerliu (2026-12-30) "Fix size_t addition overflow in xBitConfig_read_uc and vBitConfig_write_uc" — unrelated.
    - `#1401` yu830 (SYN options validation before `prvHandleListen()`), `#1355` 94xhn (`eCONNECT_SYN` timeout) — unrelated.
  - GitHub search `repo:FreeRTOS/FreeRTOS-Plus-TCP is:pr is:open eSYN_RECEIVED OR "simultaneous open" OR "prvHandleSynReceived" OR "ACK+FIN" OR "ACK|FIN" OR "1440"` → only #1444, #1443, #1355.
  - `repo:FreeRTOS/FreeRTOS-Plus-TCP is:pr 1440` → only closed, unrelated #440. No open PR claims #1440.
  - PRs created after 2026-12-29T12:00Z: only #1445 (unrelated).
- Policy: `.github/CONTRIBUTING.md` (fetched via `gh api repos/FreeRTOS/FreeRTOS-Plus-TCP/contents/.github/CONTRIBUTING.md`):
  PRs against latest `main`, check existing/recent PRs, open an issue for significant work (issue #1440
  exists), follow the FreeRTOS coding style, keep the change focused, CI must pass, maintainer review
  required, MIT license. **No CLA, DCO, or AI-assistance clause** (the licensing section only says
  "We may ask you to sign a CLA for larger changes"); PR template is the generic GitHub template.
  No assignment gate. Nothing in policy blocks this change.
- Upstream actions taken: **none** (no comments, pushes, PRs, labels, or assignment).

## Root cause and fix

`prvHandleSynReceived()` in `source/FreeRTOS_TCP_State_Handling.c` masks the received TCP flags with
`ACK | RST | SYN | FIN` and requires the result to be exactly `ACK` (or `SYN | ACK` in `eCONNECT_SYN`).
A legal `ACK | FIN` segment completing a passive open therefore fell into the error branch: the socket
was scheduled for close (`vTCPStateChange(..., eCLOSE_WAIT)`) and a RST was returned, dropping any
payload in that segment. RFC 793 §3.9 (SYN-RECEIVED) says an acceptable ACK moves the connection to
ESTABLISHED and the FIN bit is then processed as in ESTABLISHED.

`source/FreeRTOS_TCP_State_Handling.c` (209 lines changed, 65 deletions; net +144):

1. **New static helper `prvHandleFinReceived()` (lines 331–425)** — the FIN-acceptance block that
   used to be inline in `prvHandleEstablished()` (now lines 717–723) was moved verbatim into this
   helper and is shared by `prvHandleEstablished()` and `prvHandleSynReceived()`. It keeps the exact
   existing semantics: compute `lDistance`, when no FIN has been sent check `xTCPWindowRxEmpty()` and
   `xTCPWindowTxDone()`, refuse the FIN if Rx/Tx is incomplete or `lDistance > 1` (updating
   `rx.ulCurrentSequenceNumber` when the FIN sequence is acceptable), otherwise set `bFinAccepted`
   and call `prvTCPHandleFin()`. Returns the reply length and sets `*pxMayClose`.
2. **Flag check in `prvHandleSynReceived()` (lines 460–478)** — the masked flags are stored in
   `ucFlagsReceived`. In addition to the existing `ucExpect` values, `ACK | FIN` is now accepted when
   `eTCPState == eSYN_RECEIVED`. All other combinations are unchanged: e.g. bare `ACK` or `SYN|ACK`
   in `eCONNECT_SYN`, `SYN|ACK` in `eSYN_RECEIVED`, `ACK|FIN|RST`, etc. still send RST and move to
   `eCLOSE_WAIT`. In particular `SYN|ACK|FIN` in `eCONNECT_SYN` is still rejected (out of scope, see
   Gaps).
3. **FIN processing after the handshake transition (lines 584–611)** — after `vTCPStateChange(pxSocket, eESTABLISHED)`,
   if the received flags contain FIN (only reachable from the new `eSYN_RECEIVED` ACK|FIN case):
   - the received flags are restored into the header (`pxTCPHeader->ucTCPFlags = ucTCPFlags`) because
     the existing zero-length/reply code above may have replaced them with the handshake ACK flags;
     this lets `prvTCPHandleFin()` see the FIN bit and advance the Rx sequence number past the FIN;
   - `prvHandleFinReceived()` is called, which (when accepted) sends FIN|ACK and moves to `eLAST_ACK`,
     exactly as the stack already does for a FIN received in `eESTABLISHED`; the final ACK from the
     peer then moves the socket to `eCLOSE_WAIT`;
   - if the FIN cannot be accepted yet (`xMayClose == pdFALSE`, e.g. Rx not complete), a plain ACK is
     returned instead of a RST.
   - Data in the same ACK|FIN segment is stored earlier in `prvTCPHandleState()` by `prvStoreRxData()`
     (which accepts data when `eTCPState >= eSYN_RECEIVED`; `rx.ulCurrentSequenceNumber` is the peer
     ISN+1 after the SYN was processed), and the FIN sequence number was recorded there too
     (`rx.ulFINSequenceNumber = seq + len`, `bFinRecv`, `bFinLast`).

Note on the issue's "CLOSE-WAIT" wording: this stack's existing ESTABLISHED FIN handling (`prvTCPHandleFin()`)
immediately sends FIN|ACK and enters `eLAST_ACK`, reaching `eCLOSE_WAIT` once the peer acknowledges the
FIN (`eLAST_ACK` case in `prvTCPHandleState()` -> `prvTCPHandleFin()` -> `eCLOSE_WAIT`). The fix reuses
that same path, so `ACK+FIN` in `eSYN_RECEIVED` now behaves identically to a FIN received right after
entering `eESTABLISHED`. `vTCPStateChange(eESTABLISHED)` fires first, so the accept/connect notification
still happens and the owner can read any data delivered before the FIN.

## Changed files (commit `7cf344b8` vs `4765f192`)

1. `source/FreeRTOS_TCP_State_Handling.c` — new `prvHandleFinReceived()` helper (shared FIN logic);
   `prvHandleSynReceived()` accepts `ACK|FIN` in `eSYN_RECEIVED` and processes the FIN after moving to
   `eESTABLISHED`; `prvHandleEstablished()` calls the helper (behaviour unchanged; unused locals
   `bRxComplete`, `bTxDone`, `lDistance` removed).
2. `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c` — 5 new tests
   (C90, existing mock style, `vTCPStateChange_Expect(pxSocket, state)` used to assert the state
   transitions):
   - `test_prvHandleSynReceived_ExpACKFINStateSynreceivedZeroData` (line 577): ACK|FIN, no data →
     ESTABLISHED then LAST_ACK, replies ACK|FIN (40 bytes), `bFinAccepted`/`bFinSent` set, no RST.
   - `test_prvHandleSynReceived_ExpACKFINStateSynreceivedWithData` (line 624): ACK|FIN with 20 bytes
     payload → FIN accepted, `rx.ulCurrentSequenceNumber` advanced past the FIN (2020→2021), reply
     ACK|FIN.
   - `test_prvHandleSynReceived_ExpACKFINStateSynreceivedFinRefused` (line 678): ACK|FIN but Rx not
     complete → ESTABLISHED and plain ACK reply (no RST, FIN not accepted), Rx seq updated to
     `ulFINSequenceNumber + 1`.
   - `test_prvHandleSynReceived_SYNACKFINStateConnectSyn` (line 723): `SYN|ACK|FIN` in `eCONNECT_SYN`
     still reset (state change to CLOSE_WAIT, RST flag set) — documents that other flag handling is
     preserved.
   - `test_prvTCPHandleState_SynReceivedACKFIN` (line 1592): integration through
     `prvTCPHandleState()` — FIN metadata recorded, ESTABLISHED then LAST_ACK transitions, reply
     ACK|FIN via `prvSendData`, `bFinRecv`/`bFinLast`/`bFinAccepted`/`bFinSent` set.

Total: 2 files changed, 383 insertions(+), 65 deletions(-).

## Build and test results

Environment: WSL2 `Ubuntu-22.04`, `Linux 6.18.58.1-microsoft-standard-WSL2`, `gcc (Ubuntu
11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, `ninja 1.10.1`, `make 4.3`.
No Ruby, unifdef, or lcov installed, so local prefixes were used (no sudo):
- Ruby 3.0.2: `apt-get download ruby3.0 libruby3.0` (`3.0.2-7ubuntu2.14`) → `dpkg-deb -x` into
  `~/osa-t25-ruby/root`; wrapper `~/osa-t25-tools/bin/ruby` (sets `LD_LIBRARY_PATH`/`RUBYLIB`,
  `exec ruby3.0`). Verified `ruby --version` → `ruby 3.0.2p107`.
- unifdef 2.10 (`unifdef` + `unifdefall`) and lcov 1.15 debs extracted to `~/osa-t25-tools/root`
  (lcov 1.15 lacks `--ignore-errors inconsistent`, so coverage used lcov 2.3.1 tarball from GitHub
  releases + extracted Ubuntu perl modules (`Capture::Tiny`, `DateTime`, `File::ShareDir`,
  `Class::Inspector`, etc.) under `~/osa-t25-tools/lcov2`).
- Scripts used are in `G:/test/work/osa-t25-scripts/` (`setup-env.sh`, `rebuild.sh`, `ctest-all.sh`,
  `aubsan-state.sh`, `base-repro.sh`, `final-verify.sh`, `lcov-full.sh`, `gcov-state.sh`, ...); they
  are scratch harness files outside the repository.

Commands and results:

| Command | Result |
|---|---|
| `rm -rf /home/elsa/osa-t25-build && cmake -G Ninja -S /mnt/g/test/work/upstream/FreeRTOS-Plus-TCP/test/unit-test -B /home/elsa/osa-t25-build -DSANITIZE=` | rc 0 (CMake 3.22 has no `--fresh`; build dir removed instead); 54 `include(.../ut.cmake)` suite configs → 60 ctest tests |
| `ninja -C /home/elsa/osa-t25-build` | rc 0, 1025/1025 steps; no compiler warnings (only CMock's normal "No function prototypes found!" message and Ruby "shebang line ending with \r" warning from the extracted Ubuntu scripts) |
| `/home/elsa/osa-t25-build/bin/tests/FreeRTOS_TCP_State_Handling_utest` | **62 Tests 0 Failures 0 Ignored — OK** (57 pre-existing + 5 new) |
| `ctest --test-dir /home/elsa/osa-t25-build -E system --output-on-failure` (gcda deleted first) | **60/60 passed, 0 failed** (0.08 s) |
| ASan/UBSan build: `cmake -G Ninja -S .../test/unit-test -B /home/elsa/osa-t25-build-aubsan -DSANITIZE=address,undefined && ninja -C ... FreeRTOS_TCP_State_Handling_utest && ASAN_OPTIONS=detect_odr_violation=0 .../FreeRTOS_TCP_State_Handling_utest` | build rc 0; **62 Tests 0 Failures — OK** under `-fsanitize=address,undefined -fno-sanitize-recover` |
| `git checkout HEAD -- source/FreeRTOS_TCP_State_Handling.c` (baseline source, new tests kept), configure/build in `/home/elsa/osa-t25-build-baseline`, run utest | **62 Tests 4 Failures**: `test_prvHandleSynReceived_ExpACKFINStateSynreceivedZeroData`, `..._WithData`, `..._FinRefused`, `test_prvTCPHandleState_SynReceivedACKFIN` all fail with `Function vTCPStateChange. Called earlier than expected.` (baseline calls `vTCPStateChange(eCLOSE_WAIT)` in the RST path instead of `eESTABLISHED`); `test_prvHandleSynReceived_SYNACKFINStateConnectSyn` passes (eCONNECT_SYN unchanged). Source restored afterwards, sha1 of fixed file verified (`7e56f9bcc3d6e6a553db9782e984b17f42218327`) |
| Final re-configure + `ninja` + utest + full `ctest` with restored fix | `FINAL BUILD OK`; utest 62/0; ctest 60/60 passed |
| `gcov -b -c` on `FreeRTOS_TCP_State_Handling.c.o` after running the State_Handling utest | **Lines 99.69% of 322 (1 uncovered line), Branches executed 100% of 148, taken 97.97% (145/148)**; `function prvHandleFinReceived ... 100% blocks executed 100%`, `prvHandleSynReceived ... 100% blocks`, `prvHandleEstablished ... 100% blocks`. All branches of the new/changed code are taken. The 3 never-taken branches are pre-existing, in untouched code: `prvTCPPendingOptionsLength()` line 813 (`uxLength = tcpTCP_OPT_MSS_LEN;` — no utest sets `bMssChange`), the passing `configASSERT(uxOptionsLength <= tcpSYN_ACK_OPTIONS_LENGTH)` in `eSYN_FIRST`, and `prvTCPSocketCopy()` `pxPeerSocket != NULL` branch |
| Full-suite `lcov` 2.3.1 (`--capture --rc branch_coverage=1 --ignore-errors inconsistent`, then remove `*FreeRTOS-Kernel*`, `*portable*`, `*stubs*`) after full ctest | 40 source files, **lines 99.9% (9949/9951), functions 100% (547/547), branches 99.5% (5286/5315 = 99.45%)**; `FreeRTOS_TCP_State_Handling.c`: lines 99.7% (322), functions 100% (13), branches 98.0% (148). Several untouched files are also below 100% in this local GCC 11 environment (e.g. `FreeRTOS_IP.c` 97.7%, `FreeRTOS_RA.c` 97.1%, `FreeRTOS_Sockets.c` 98.8%), unlike the GCC 13/15 `ubuntu-latest` CI baseline; see Gaps |

## Gaps / notes

- **Baseline reproduction is unit-level only.** The new tests fail on unfixed source (4/62) and pass
  with the fix; no wire-level/scapy/target test was run. The payload path relies on
  `prvStoreRxData()`'s existing `eTCPState >= eSYN_RECEIVED` handling (inspected in
  `source/FreeRTOS_TCP_Reception.c`), and `prvCheckRxData`/`prvStoreRxData` are mocked in the
  State_Handling suite; an end-to-end packet capture test was not attempted.
- **Scope choice — `SYN|ACK|FIN` in `eCONNECT_SYN`.** The issue body mentions "The same applies to
  `SYN|ACK|FIN` in `eCONNECT_SYN`", but the task scope is ACK+FIN in `eSYN_RECEIVED` and
  "preserving other flag handling". That case is therefore left resetting, and
  `test_prvHandleSynReceived_SYNACKFINStateConnectSyn` documents the current behaviour. If the
  maintainers/owner want it accepted too, it is a small follow-up in the same flag check plus the
  `eCONNECT_SYN` `vTCPWindowInit`/sequence path (active open would also need FIN sequence handling).
  Note sibling issue #1439 ("Simultaneous open not supported: bare SYN in eCONNECT_SYN is answered
  with RST") touches the same block.
- **Overlap with open PR #1444 (yu830, `fix/tcp-handshake-ack-validation`).** #1444 modifies the same
  `prvHandleSynReceived()` flag check/else-branch (adds `ulAckNr` validation and `prvTCPSendReset`)
  and edits the existing happy-path unit tests to set `ulAckNr`. Our change edits the same `if` block
  and the else-branch tail; a textual merge conflict is likely if either lands first. It also does
  not touch `prvHandleFinReceived()`. PR #1443 (re-listen reuse socket on RST) is orthogonal. If the
  owner later submits this work, rebasing on whichever of #1443/#1444 merged first (and validating
  the ACK number together with ACK|FIN if #1444 is accepted) will be needed.
- **Coverage measurement environment.** The repository CI expects `branch-coverage-min: 99.5` and
  `line-coverage-min: 99.9` using `ubuntu-latest` GCC 13/15 `lcov`. In this WSL Ubuntu 22.04 / GCC
  11.4 environment the same full-suite run gives lines 99.9% and branches 99.45%, with several
  untouched files (`FreeRTOS_IP.c`, `FreeRTOS_RA.c`, `FreeRTOS_Sockets.c`, ...) below 100% because
  GCC 11 emits/counts branches differently; `FreeRTOS_TCP_State_Handling.c`'s only uncovered
  branches (3) are pre-existing and in untouched functions, and every new/changed line and branch is
  covered (`gcov` shows 100% blocks for `prvHandleFinReceived`, `prvHandleSynReceived`,
  `prvHandleEstablished`). The coverage check should be re-run in CI or on Ubuntu 24.04 with lcov 2.x
  before submission.
- `lcov 1.15` from Ubuntu 22.04 cannot parse the `--ignore-errors inconsistent` invocation used by
  `test/unit-test/cmock/coverage.cmake` (added for lcov 2.x in the repo README); the `coverage`
  target itself was therefore not run via cmake, instead the equivalent lcov 2.3.1 capture/remove
  commands were run on the ctest results.
- Human prerequisites before any upstream submission: none required by `.github/CONTRIBUTING.md`
  (no CLA/DCO/AI clause; the file notes a CLA may be requested for larger changes). Upstream push,
  PR creation, and any comment on #1440 need recorded owner approval per hub policy; nothing was
  sent upstream from this task.
- Local tooling artifacts left in WSL: `~/osa-t25-ruby`, `~/osa-t25-tools` (bin wrapper, unifdef/lcov
  root, lcov 2.3.1 + perl deps), `~/osa-t25-build`, `~/osa-t25-build-aubsan`,
  `~/osa-t25-build-baseline`, `~/osa-t25-gcov`; scratch scripts in `G:/test/work/osa-t25-scripts/`.
  Repository working tree is clean at commit `7cf344b8` on `osa/osa-t25`; `origin` was not pushed to.
