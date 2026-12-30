# osa-t25 — Independent final testing/verification (round 2)

**Verdict: PASS**

Independent verification of FreeRTOS/FreeRTOS-Plus-TCP issue #1440 fix on branch `osa/osa-t25`
at commit `3493375b5609452b07342bd38ed0468541524813`. All required checks passed. No tracked
edits, commits, pushes, PRs, or upstream comments were made.

## 1. Repository state and issue check

| Check | Result |
|---|---|
| Branch / HEAD | `osa/osa-t25` at `3493375b5609452b07342bd38ed0468541524813` (matches task commit) |
| Base | `4765f192b0e69d3eec9996066187ac1358ff0432` |
| Tracked tree | Clean (`git status --porcelain` shows only the two pre-existing untracked items `CMakeCache.txt`, `CMakeFiles/`, timestamp 03:18, not created by this verification) |
| Commits since base | 2: `7cf344b8` "Accept ACK+FIN in eSYN_RECEIVED instead of sending a RST" (`Fixes #1440`), `3493375b` "Reject FIN ahead of the receive position in passive ACK+FIN" (`Refs #1440`); author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>` on both |
| Cumulative diff vs base | 2 files, 573 insertions(+), 66 deletions(-): `source/FreeRTOS_TCP_State_Handling.c` (223 changed), `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c` (416 changed) |
| Working source sha1 | `bdc401221e73996ca3ccffa7ce18ab3e0877966f` (matches dev report) |
| Issue #1440 (`gh api repos/FreeRTOS/FreeRTOS-Plus-TCP/issues/1440`) | `state: open`, title "[BUG] Segment with ACK+FIN in eSYN_RECEIVED is reset instead of being accepted", author `Fr3ya`, labels `["bug"]`, assignees `[]`, `comments: 0`, `updated_at: 2026-12-29T00:01:30Z`; body describes ACK+FIN in `eSYN_RECEIVED` (and SYN+ACK+FIN in `eCONNECT_SYN`) being reset instead of accepted, citing RFC 793 §3.9 |

## 2. Independent test runs (fresh builds, WSL Ubuntu 22.04, GCC 11.4.0, CMake 3.22.1, Ninja 1.10.1)

Environment reused the dev report's local tooling (extracted Ruby 3.0 wrapper + unifdef/lcov under
`~/osa-t25-ruby`, `~/osa-t25-tools`, `setup-env.sh` in `G:/test/work/osa-t25-scripts/`). All builds
below were freshly configured in new build directories (`/home/elsa/osa-t25-verify*`), not the
developer's build directories, and were removed after the run.

| Check | Command / scope | Result |
|---|---|---|
| Fresh configure + full build | `cmake -G Ninja -S /mnt/g/test/work/upstream/FreeRTOS-Plus-TCP/test/unit-test -B /home/elsa/osa-t25-verify2 -DSANITIZE=` + `ninja` | rc 0, 1192/1192 steps; no compiler warnings from the changed files (only CMock "No function prototypes found!" and extracted-Ruby CRLF-shebang warnings) |
| State_Handling utest | `/home/elsa/osa-t25-verify2/bin/tests/FreeRTOS_TCP_State_Handling_utest` | **65 Tests 0 Failures 0 Ignored — OK** |
| Full ctest | `ctest --test-dir /home/elsa/osa-t25-verify2 -E system --output-on-failure` | **60/60 passed (100%), 0 failed** |
| ASan/UBSan build + State_Handling | fresh `cmake ... -B /home/elsa/osa-t25-verify-aubsan -DSANITIZE=address,undefined`, `ninja FreeRTOS_TCP_State_Handling_utest`, `ASAN_OPTIONS=detect_odr_violation=0 .../FreeRTOS_TCP_State_Handling_utest` | build rc 0; **65 Tests 0 Failures 0 Ignored — OK** |
| Regression vs `7cf344b8` (read-only/temp copy) | Full copy of repo to `/home/elsa/osa-t25-verify-src`; only `source/FreeRTOS_TCP_State_Handling.c` replaced by `git show 7cf344b8:source/FreeRTOS_TCP_State_Handling.c` (sha1 `12f0247330ef9bdb1d2b2ce1f1867d66251320d0`, matches `git show` output); HEAD test file kept; fresh configure/build in `/home/elsa/osa-t25-verify-prev`; original repo untouched | **65 Tests 3 Failures**: `test_prvHandleSynReceived_ExpACKFINStateSynreceivedSequenceGap`, `test_prvHandleSynReceived_ExpACKFINStateSynreceivedOneByteGap`, `test_prvTCPHandleState_SynReceivedACKFINSequenceGap` all FAIL with `Function xTCPWindowRxEmpty. Called more times than expected.` (old code accepted the gapped FIN). Same three tests PASS on HEAD (see utest run above, 65/65) |
| Coverage (new lines/branches) | Deleted `*.gcda`, ran State_Handling utest, `gcov -b -c` on `FreeRTOS_TCP_State_Handling.c.o` | **Lines 99.69% of 323; branches executed 100% of 152, taken 98.03% (149/152)**. The single uncovered line (825, `prvTCPPendingOptionsLength`) and the 3 never-taken branches (lines 823, 1024, 1233) are the pre-existing ones in untouched code (same as dev report). **Every line and branch added by the diff is covered** (all new lines executed; no `taken 0`/`never executed` branch lies in helper lines 331–425, flag check 456–478, zero-length guard 530–535, FIN handling 588–623, or the `prvHandleEstablished` call site 729–734) |

### Test inventory of the new ACK+FIN tests (all PASS on HEAD)

- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedZeroData` (line 577)
- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedWithData` (628)
- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedFinRefused` (683)
- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedSequenceGap` (733) — new gap test
- `test_prvHandleSynReceived_ExpACKFINStateSynreceivedOneByteGap` (787) — new gap test
- `test_prvHandleSynReceived_SYNACKFINStateConnectSyn` (838)
- `test_prvTCPHandleState_SynReceivedACKFIN` (1708)
- `test_prvTCPHandleState_SynReceivedACKFINSequenceGap` (1770) — new gap test

## 3. Commit message / diff inspection (brief)

- `7cf344b8`: extracts the FIN-acceptance block from `prvHandleEstablished()` into
  `prvHandleFinReceived()` (shared), allows masked `ACK|FIN` in `eSYN_RECEIVED` only, transitions to
  `eESTABLISHED`, then processes the FIN from the restored header flags; sends a plain ACK when the
  FIN is refused. Message explains RFC 793 §3.9 motivation and lists tests. Ends with `Fixes #1440`.
- `3493375b`: skips the zero-length handshake `rx.ulCurrentSequenceNumber = ulSequenceNumber`
  assignment for FIN segments, and requires `ulSequenceNumber + ulReceiveLength == rx.ulCurrentSequenceNumber`
  before calling `prvHandleFinReceived()` from the handshake path (so the helper's `lDistance <= 1`
  tolerance is not applied). Message explains the gap-hiding bug; ends with `Refs #1440`.
- Behavior matches the dev report's table: FIN at RCV.NXT accepted (ESTABLISHED → LAST_ACK, ACK|FIN
  sent); gapped FIN (1-byte or 20-byte) → ESTABLISHED, plain ACK for unchanged RCV.NXT, no FIN
  accepted/sent; `SYN|ACK|FIN` in `eCONNECT_SYN` still reset; all other flag handling unchanged.
  `prvHandleEstablished()` behavior is preserved (helper's own guard keeps the old condition).
- Notes (not blocking, already documented by dev): commit `7cf344b8` says `Fixes #1440` although the
  active-open `SYN|ACK|FIN` case in `eCONNECT_SYN` mentioned in the issue body is intentionally left
  reset (task scope); a PR description/squash should say "Addresses #1440" with that scope note.
  Overlap with open PR #1444 in the same flag-check/`else` region should be expected at merge time.

## 4. Cleanliness

- Temp build dirs, temp source copy, gcov output and logs under `/home/elsa/osa-t25-verify*`
  removed; the one accidental `.configure.log` created at the repo root by a broken shell
  redirection during verification was deleted. The WSL global `safe.directory` entry added for the
  temp copy was removed.
- Final `git status --porcelain` in `G:/test/work/upstream/FreeRTOS-Plus-TCP`: only the pre-existing
  untracked `CMakeCache.txt` and `CMakeFiles/`; HEAD `3493375b5609452b07342bd38ed0468541524813` on
  `osa/osa-t25`; `git diff` empty.
- No tracked edits, commits, pushes, PRs, or comments were made by this verification.
