# osa-t23 Developer Report — eclipse-paho/paho.mqtt.c issue #1776 (MQTTAsync_disconnect completes up to ~3 s late)

## Round 2 (after Codex review REQUEST CHANGES)

Review: `G:/test/opensourceaid/ops/evidence/osa-t23/review.md` (findings 1-3 plus a scheduling
note). All three findings and the note were addressed in a **new commit** added on top of
`f1d13743` (not amended, not pushed, no upstream contact).

- **New commit: `5a6bfd37188561f1c24ea87a90b17fd36cedca14`** — "Async client: recompute pending
  disconnect deadlines from one reference", parent `f1d13743bb24b8727d368dcc6dbc014a383b9ff0`,
  branch `osa/osa-t23` (now 2 commits ahead of `origin/develop` d9771238, working tree clean).
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>`.
- Trailers: `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>` and
  `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`; `Issue #1776`. No
  `Co-Authored-By` AI trailer.

### Round 2 changes

1. **Finding 1 — wait could outlive the earliest deadline across clients (`src/MQTTAsyncUtils.c`).**
   - `MQTTAsync_checkTimeouts()` now takes one reference time `ref` at the start of the scan.
     For each client still `DISCONNECTING` after `MQTTAsync_checkDisconnect()`, it computes that
     client's deadline relative to `ref` (`timeout - difftime(ref, start_time)`, clamped at 0;
     a disconnect queued during the scan keeps its whole timeout) and keeps the earliest
     `disconnect_deadline`, capped from the start at the send thread's normal wait (`timeout`).
   - After the scan, when session closes and application callbacks may have taken time, the wait
     is recomputed from the same reference:
     `wait = disconnect_deadline - difftime(now, ref)`, clamped to 0 and to `timeout`. No pending
     disconnect leaves `wait = timeout` as before.
   - Checked edge cases: a client queued during the scan (negative `difftime(ref, start_time)`)
     uses its full timeout and so may only wake early, never late; a zero wait can only occur
     when a deadline has already passed, and the next scan completes it; connect-timeout and
     reconnect checks are still gated by the 3 s `periodic` flag.
2. **Scheduling note — check timeouts between bounded command batches (`src/MQTTAsyncUtils.c`).**
   - Added `#define SEND_COMMAND_BATCH 10`. `MQTTAsync_sendThread()` processes at most 10
     queued commands per pass, calls `MQTTAsync_checkTimeouts(timeout)`, and if more commands are
     queued (`processed == SEND_COMMAND_BATCH && command_count > 0`) continues with the next
     batch without waiting. When `MQTTAsync_processCommand()` returns 0 (no processable command,
     e.g. flow control) or the queue is empty, the thread waits as before. This restores prompt
     timeout/disconnect checks under a sustained command stream.
3. **Finding 2 — tests accepted a premature disconnect (`test/test_issue1776.c`).**
   - `check_timing()` now asserts both bounds for all three observations (DISCONNECT received by
     the server, connection closed, `onSuccess`): not earlier than the reference time minus
     `MAX_EARLY_MS` (100 ms), and not later than `t_call + expected + MAX_LATE_MS` (500 ms).
   - Tests 1 and 3 use `t_call + timeout` as the reference (the disconnect deadline). Test 2
     records `t_puback = now_ms()` immediately before sending the PUBACK and uses that as the
     reference; `send_puback()` must return 4 (all four bytes sent) and the test asserts it.
   - `send_puback()` holds the state mutex while looking up the socket and sending, and the
     connection thread only clears/closes the socket under that mutex, so a premature close makes
     `send_puback()` return -1 instead of racing. `SIGPIPE` is ignored so that a send to a closed
     peer returns an error instead of killing the test.
4. **Finding 3 — C11 data races in `test/test_issue1776.c`.**
   - One `pthread_mutex_t state_mutex` now protects all shared state: per-connection server fields
     (`fd`, `msgid`, `t_disconnect`, `t_closed`), the accept/connection bookkeeping, and per-client
     results (`connected`, `connection_lost`, `disconnect_success`, `disconnect_failure`,
     failure code, `t_success`). `volatile` qualifiers are gone; all readers/writers go through
     locked accessors or locked callback sections.
   - `record_disconnect_success()` stores `t_success` before incrementing
     `disconnect_success`, both under the mutex, so a reader that sees the count also sees the
     timestamp.
   - The test server now serves up to 2 connections (`MAX_CONNS`), each with its own thread, so
     test 3 can hold two clients with in-flight PUBLISHes. `stop_server()` joins the accept
     thread first, then shuts down and joins the connection threads.
   - `MyLog()` uses a dedicated `log_mutex` (never taken while `state_mutex` is held) protecting
     the static buffer and `localtime()`'s static result. The slow callback logs and sleeps
     outside the mutex.
   - The Windows skip branch (`#if defined(_WINDOWS)`) is kept and the file still compiles as
     before there.

### Round 2 verification (WSL2 Ubuntu 22.04, GCC 11.4.0, CMake 3.22.1, Python 3.10.12)

Build `~/osa-t23-build` (same configuration as round 1: Debug, static+shared, testing on, SSL off)
rebuilt from the committed tree: `cmake --build . -j4` rc 0, 0 warnings. `gcc -Wall -Wextra
-Wno-unused-parameter -fsyntax-only` is clean for `test/test_issue1776.c` and reports no warnings
in the modified regions of `src/MQTTAsyncUtils.c` (7 pre-existing `-Wsign-compare` warnings
elsewhere in that file).

| Command | Result |
|---|---|
| `~/osa-t23-build/test/test_issue1776` (shared), 3 runs | rc 0, verdict pass each: test 1 3501/3500/3501 ms, test 2 500/501/501 ms, test 3 A 1201/1201/1201 ms, B 300/301/301 ms |
| `~/osa-t23-build/test/test_issue1776-static`, 3 runs | rc 0, verdict pass each: test 1 3501/3501/3501 ms, test 2 501/501/502 ms, test 3 A 1201/1201/1202 ms, B 300/300/300 ms |
| `ctest -R "^test_issue1776" --output-on-failure -j1` (final build) | **6/6 passed** (13.84 s): tests 1-3 for shared and static |
| `ctest -R "^(test_issue1776\|test_issue1541\|test_issue1689\|test1-\|test2-\|test4-\|test45-\|test10-\|test11-\|test_conformance)" -E "ws" --output-on-failure -j1` | **122/122 passed** (320.51 s): test1 14, test2 2, test4 16, test45 16, test10 18, test11 20, conformance 20, issue1541 4, issue1689 6, issue1776 6 |
| extra issue batch (`test_connect_*`, `test_create_cleanup`, `test_pending_write`, `test_queue_persistence*`, `test_persistence_restore`, `test_issue1617/1619/1653/1661/1700/1705/1727/1741/1744/1746/1749/1750/1751/1766`, `test_malformed_packets`, `test_unit_coverage`, excluding `ws`/`sync`) | **151/151 passed** (291.92 s) |
| `ctest -R "^test_async_" --output-on-failure -j1` | **24/24 passed** (17.98 s) |

Logs in WSL: `~/osa-t23-r2-build-final.log`, `~/osa-t23-r2-ctest-main-final.log`,
`~/osa-t23-r2-ctest-extra-final.log`, `~/osa-t23-r2-ctest-async-final.log`; repeated direct runs
`~/osa-t23-r2-rebuild2.log` and `/tmp/r2_test_issue1776*`.

#### Regression proof for the new tests

- **Round-1 fix (`f1d13743`, finding 1)** — `~/osa-t23-r1base` is `git archive f1d13743` with the
  new `test/test_issue1776.c` and `test/CMakeLists.txt` overlaid; built in
  `~/osa-t23-r1base-build` (shared, Debug, SSL off). `./test_issue1776 --test_no 3`: client B
  completed at 301 ms, **client A at 1903 ms (703 ms late, limit 500 ms)** → 3 failures (A's
  onSuccess, DISCONNECT and close), verdict fail. Confirms test 3 reproduces finding 1.
- **Unfixed `origin/develop` (`d9771238`)** — `~/paho-base` (source identical to `git archive
  HEAD`, verified in round 1) with the new tests, built in `~/osa-t23-build-base`. All three
  tests fail: test 1 at 6007 ms (2507 ms late), test 2 at 2502-2503 ms (2002-2003 ms late), test
  3 both clients at 3001 ms (A 1801 ms late, B 2701 ms late).
- **Premature disconnect (finding 2)** — `~/osa-t23-premature` is `f1d13743` plus the new tests
  and one deliberate bug (`MQTTAsync_checkDisconnect()` condition replaced by `if (1)`, so it
  disconnects without waiting for in-flight messages), built in `~/osa-t23-premature-build`.
  `./test_issue1776`: test 1 fails 3 "not premature" assertions (all observations at 0 ms vs
  3500 ms); test 2 fails "PUBACK sent: send returned -1" plus 3 "not premature" assertions (vs
  the recorded PUBACK time); test 3 fails 6 "not premature" assertions (A 1200 ms early, B
  299-300 ms early); verdict fail, exit status 13. Confirms the lower bounds, the four-byte PUBACK
  requirement and the close/PUBACK coordination work.

### Round 2 gaps

- Same submission prerequisites as round 1: human Eclipse ECA, linked GitHub username, matching
  commit email, and human review of the AI-assisted code.
- The final regression batches were run with the plain-TCP paho.mqtt.testing broker and proxy as
  in round 1; WebSocket, SSL and Windows builds were not run (unchanged from round 1).
- The timing bounds remain wall-clock based (now with a 100 ms early tolerance and the existing
  500 ms late tolerance); the new test 3 relies on the send thread not being starved for more
  than ~300 ms between the disconnect calls and processing them, far below the 700 ms regression
  signal, and was stable across the repeated runs above.
- The bounded-batch scheduling change (10 commands per batch) has no dedicated regression test;
  it is covered indirectly by the existing suites and the new tests (all passed).

---

## Round 1 (original submission, commit `f1d13743`)

## Status

Fix implemented, tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1), and committed locally on
`osa/osa-t23`. Nothing was pushed, commented, labelled, assigned, or opened upstream.

- **Commit: `f1d13743bb24b8727d368dcc6dbc014a383b9ff0`** (single commit, parent `d9771238`, branch
  `osa/osa-t23`, 1 ahead of `origin/develop`, working tree clean at round 1).
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>`.
- Trailers: `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>` and
  `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`; `Fixes #1776`. No
  `Co-Authored-By` AI trailer.

The previous worker was interrupted mid-work. Its uncommitted changes (`src/MQTTAsyncUtils.c`,
`test/CMakeLists.txt`, untracked `test/test_issue1776.c`) were inspected, kept as the
implementation and test, built and verified; the only addition was updating the now-stale comment
in `test/test_issue1541.c` that said the disconnect timeout is only checked every 3 seconds.

## Issue / policy verification

Re-checked 2026-12-31 ~02:05-02:24 CST (UTC+8), read-only `gh`:

- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1776`:
  `{"state":"open","assignees":[],"comments":0,"labels":[],"title":"MQTTAsync_disconnect() with messages in flight completes up to ~3 s after its timeout or the last PUBACK","created_at":"2026-12-11T14:40:49Z","updated_at":"2026-12-11T14:40:49Z"}`.
  Author `skyscater`; body contains a self-contained reproducer (in-thread minimal MQTT server,
  pattern from `test/test_issue1541.c`) and the measured delays (3.5 s timeout no PUBACK → 6.0 s;
  10 s timeout, PUBACK at 0.5 s → 3.5-3.6 s).
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1776/timeline --paginate --jq length` → `0`
  events (no assignment, no cross-reference).
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1776/comments --jq length` → `0`.
- Competing-PR searches:
  - `gh search prs --repo eclipse-paho/paho.mqtt.c "1776"` → only `#1182` (closed, unrelated
    `MQTTASyncSocketConnected` PR).
  - `gh pr list -R eclipse-paho/paho.mqtt.c --state open --search "checkTimeouts OR disconnect timeout OR 1776 OR timeout"` → `#1695` (IPv4/IPv6 connection racing), `#1247` (SSL engine), both unrelated.
  - `gh pr list ... --search "disconnect in:title"` → `#1784` (server-sent DISCONNECT, fixes
    #1781, unrelated).
  - `gh pr list ... --search "checkTimeouts OR MQTTAsyncUtils OR issue1776 OR 1776"` → `#1787`
    (ignore MQTTAsync_connect when already connected), `#1786` (reject wildcards in PUBLISH topic
    names), both unrelated.
  - Open issues count: 181. No open PR or comment claims #1776.
- `CONTRIBUTING.md`: Eclipse ECA signing, GitHub username linked to the Eclipse account,
  `Signed-off-by` on commits, and commit email matching the Eclipse Foundation account are
  **human prerequisites** (not done here; the human must complete them before any upstream PR).
  PRs go to `develop`, tests required. No AI-assistance restriction; Eclipse GenAI disclosure
  guidance applies and the repository already carries `AI Disclosure`/`CC0-1.0` headers in test
  files (e.g. upstream `test/test_issue1541.c`), which the new test follows. Nothing in policy
  blocks the change.

Upstream actions taken: none (no comments, no push, no PR, no labels/assignment).

## Root cause and fix (round 1)

`MQTTAsync_processCommand()` calls `MQTTAsync_checkDisconnect()` once when it processes the
DISCONNECT command. After that only `MQTTAsync_checkTimeouts()` called it again, and that function
returned early unless 3 s had passed since its last run (`if (MQTTTime_difftime(now, last) < 3000) goto exit;`).
A PUBACK/PUBCOMP wakes the send thread, but its check then stopped at the same throttle. The
disconnect could therefore be completed up to ~3 s after the timeout expired or the last
acknowledgement arrived.

`src/MQTTAsyncUtils.c`:

- `MQTTAsync_checkTimeouts()` now returns an `int` wait time and checks every client in
  `DISCONNECTING` state with `MQTTAsync_checkDisconnect()` on every call (the send thread calls
  it once per loop, before `Thread_wait_evt`). The connect-timeout and automatic-reconnect checks
  remain gated by the same 3 s `periodic` flag as before, so unrelated timeout semantics are
  unchanged.
- `MQTTAsync_sendThread()` calls `wait = MQTTAsync_checkTimeouts(timeout)` before
  `Thread_wait_evt(send_evt, wait)` instead of calling `MQTTAsync_checkTimeouts()` after the wait.

## Changed files (round 1 commit `f1d13743` vs `origin/develop` d9771238)

1. `src/MQTTAsyncUtils.c` — `MQTTAsync_checkTimeouts(int timeout)` returns the next wait and checks
   pending disconnects on every call; send thread calls it before waiting.
2. `test/test_issue1776.c` (new) — regression test with an in-thread minimal MQTT 3.1.1 server (no
   broker needed), adapted from `test_issue1541.c` and the reproducer in issue #1776. Contributors
   line credits Ian Craggs (harness), skyscater (issue reproducer), Elsa-is-My-Muse (adaptation);
   EPL-2.0/EDL header and AI Disclosure/CC0-1.0 block as in upstream test files; skipped on Windows
   like #1541/#1689.
   - Test 1: one QoS 1 publish, PUBACK never sent, disconnect timeout 3500 ms → DISCONNECT,
     connection close and `onSuccess` within 3500 ms + 500 ms.
   - Test 2: one QoS 1 publish, PUBACK sent 500 ms after `MQTTAsync_disconnect()` with timeout
     10000 ms → completion within 500 ms + 500 ms.
3. `test/CMakeLists.txt` — registers `test_issue1776` / `test_issue1776-static` (shared/static,
   following the existing `foreach(SUFFIX -static "")` pattern) with tests
   `test_issue1776-1-disconnect-timeout[-static]` and
   `test_issue1776-2-disconnect-completes-on-puback[-static]`, TIMEOUT 60.
4. `test/test_issue1541.c` — one comment updated (the disconnect timeout is no longer checked only
   every 3 s); no behavioral change to that test.

## Round 1 build and test results

Environment: WSL2 `Ubuntu-22.04`, `Linux 6.18.58.1-microsoft-standard-WSL2`, `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`,
`cmake 3.22.1`, `Python 3.10.12`. Build dirs: `~/osa-t23-build` (source
`/mnt/g/test/work/upstream/paho.mqtt.c-t23`) configured with `PAHO_BUILD_STATIC=TRUE
PAHO_BUILD_SHARED=TRUE CMAKE_BUILD_TYPE=Debug PAHO_ENABLE_TESTING=TRUE PAHO_WITH_SSL=FALSE`.
Broker for the existing suites: `~/paho-testing-osa/interoperability/startbroker.py -c localhost_testing.conf`
(port 1883) and repo `test/mqttsas.py 127.0.0.1 1883 1884` (proxy port 1884), started fresh in WSL.

Commands and results:

| Command | Result |
|---|---|
| `cmake --build ~/osa-t23-build -j4` | rc 0, **0 warnings** |
| `~/osa-t23-build/test/test_issue1776` (shared) | test 1: 3501 ms, test 2: 501 ms; 15 then 30 tests run (cumulative counter), 0 failures each; **verdict pass**, rc 0 |
| `~/osa-t23-build/test/test_issue1776-static` | test 1: 3501 ms, test 2: 501 ms; 15 then 30 tests run, 0 failures each; **verdict pass**, rc 0 |
| `ctest -R "^(test_issue1776\|test_issue1541\|test_issue1689\|test1-\|test2-\|test4-\|test45-\|test10-\|test11-\|test_conformance)" -E "ws" --output-on-failure -j1` | **120/120 passed** (314.88 s): test1 14, test2 2, test4 16, test45 16, test10 18, test11 20, conformance 20, issue1541 4, issue1689 6, issue1776 4 |
| extra issue batch (same as round 2; `-E "ws\|sync"` also excluded `test_async_*`, run separately) | **151/151 passed** (289.18 s) |
| `ctest -R "^test_async_" --output-on-failure -j1` | **24/24 passed** (19.06 s) |

Round 1 baseline reproduction (unfixed `origin/develop` source, old 2-test file): test 1 failed at
6002-6003 ms (2502-2503 ms late), test 2 failed at 2500 ms (2000 ms late).

## Gaps / notes (overall)

- Human prerequisites before any upstream submission: sign the Eclipse ECA, link the GitHub
  username, confirm the commit `Signed-off-by` email matches the Eclipse account, review the
  AI-assisted code and confirm the AI Disclosure wording (the header states the human contributor
  has reviewed and verified the code).
- Tests use wall-clock bounds and are timing-sensitive by nature; they were stable over the
  repeated runs here, but heavily loaded CI could occasionally be near the margin.
- The test is skipped on Windows (same as `test_issue1541.c` / `test_issue1689.c`); it was not
  built or run on Windows. The `src/MQTTAsyncUtils.c` change is platform-neutral.
- Only selected tests were run (the full CTest list is 542 with the round-2 test added). WebSocket
  variants (`-ws-`, including `test_issue1592ws`) and SSL tests were not run because the build
  has `PAHO_WITH_SSL=FALSE` and the test broker setup here is plain TCP; tests with `sync` in
  their names (e.g. `test_issue1617-sync`, `test_issue1744-sync`) were excluded from the extra
  batch (the `test1`/`test2`/`test4`/`test45`/`test10`/`test11` suites did run and pass).
- The WSL broker (port 1883) and proxy (port 1884) started for the regression runs were left
  running; logs `~/osa-t23-broker.log`, `~/osa-t23-proxy.log`.
