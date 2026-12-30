# osa-t23 Developer Report — eclipse-paho/paho.mqtt.c issue #1776 (MQTTAsync_disconnect completes up to ~3 s late)

## Status

Fix implemented, tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1), and committed locally on
`osa/osa-t23`. Nothing was pushed, commented, labelled, assigned, or opened upstream.

- **Commit: `f1d13743bb24b8727d368dcc6dbc014a383b9ff0`** (single commit, parent `d9771238`, branch
  `osa/osa-t23`, 1 ahead of `origin/develop`, working tree clean).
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

## Root cause and fix

`MQTTAsync_processCommand()` calls `MQTTAsync_checkDisconnect()` once when it processes the
DISCONNECT command. After that only `MQTTAsync_checkTimeouts()` called it again, and that function
returned early unless 3 s had passed since its last run (`if (MQTTTime_difftime(now, last) < 3000) goto exit;`).
A PUBACK/PUBCOMP wakes the send thread, but its check then stopped at the same throttle. The
disconnect could therefore be completed up to ~3 s after the timeout expired or the last
acknowledgement arrived.

`src/MQTTAsyncUtils.c`:

- `MQTTAsync_checkTimeouts()` now returns an `int` wait time. On every call (the send thread calls
  it once per loop, before `Thread_wait_evt`), it checks every client in `DISCONNECTING` state with
  `MQTTAsync_checkDisconnect()`; if the disconnect is still pending, it computes the time left
  until that disconnect's timeout (`details.dis.timeout` minus `MQTTTime_elapsed(start_time)`) and
  returns the minimum of that and the send thread's normal wait (10 ms first loop, 1000 ms
  afterwards). The connect-timeout and automatic-reconnect checks remain gated by the same 3 s
  `periodic` flag as before, so unrelated timeout semantics are unchanged.
- `MQTTAsync_sendThread()` calls `wait = MQTTAsync_checkTimeouts(timeout)` before
  `Thread_wait_evt(send_evt, wait)` instead of calling `MQTTAsync_checkTimeouts()` after the wait.
- No busy-looping: a 0 ms remaining value can only occur if the elapsed time crossed the timeout
  between the `checkDisconnect()` call and the remaining-time computation; the next iteration's
  `checkDisconnect()` then sees `elapsed >= timeout` and closes the session, after which
  `connect_state` is `NOT_IN_PROGRESS` and the handle is no longer treated as disconnecting.

## Changed files (commit `f1d13743` vs `origin/develop` d9771238)

1. `src/MQTTAsyncUtils.c` — `MQTTAsync_checkTimeouts(int timeout)` returns the next wait and checks
   pending disconnects on every call; disconnect deadline computed for the send thread wait;
   send thread calls it before waiting.
2. `test/test_issue1776.c` (new) — regression test with an in-thread minimal MQTT 3.1.1 server (no
   broker needed), adapted from `test_issue1541.c` and the reproducer in issue #1776. Contributors
   line credits Ian Craggs (harness), skyscater (issue reproducer), Elsa-is-My-Muse (adaptation);
   EPL-2.0/EDL header and AI Disclosure/CC0-1.0 block as in upstream test files; skipped on Windows
   like #1541/#1689.
   - Test 1: one QoS 1 publish, PUBACK never sent, disconnect timeout 3500 ms → DISCONNECT,
     connection close and `onSuccess` must be within 3500 ms + 500 ms.
   - Test 2: one QoS 1 publish, PUBACK sent 500 ms after `MQTTAsync_disconnect()` with timeout
     10000 ms → completion must be within 500 ms + 500 ms.
3. `test/CMakeLists.txt` — registers `test_issue1776` / `test_issue1776-static` (shared/static,
   following the existing `foreach(SUFFIX -static "")` pattern) with tests
   `test_issue1776-1-disconnect-timeout[-static]` and
   `test_issue1776-2-disconnect-completes-on-puback[-static]`, TIMEOUT 60.
4. `test/test_issue1541.c` — one comment updated (the disconnect timeout is no longer checked only
   every 3 s); no behavioral change to that test.

## Build and test results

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
| repeat shared test 3× (`t23-repeat.sh`) | onSuccess after 3502/504 ms, 3501/500 ms, 3501/500 ms; all pass |
| `ctest -R "^(test_issue1776\|test_issue1541\|test_issue1689\|test1-\|test2-\|test4-\|test45-\|test10-\|test11-\|test_conformance)" -E "ws" --output-on-failure -j1` | **120/120 passed** (314.88 s): test1 14, test2 2, test4 16, test45 16, test10 18, test11 20, conformance 20, issue1541 4, issue1689 6, issue1776 4 |
| extra async/issue batch: `ctest -R "^(test_async_\|test_connect_\|test_create_cleanup\|test_pending_write\|test_queue_persistence\|test_persistence_restore\|test_issue1617\|test_issue1619\|test_issue1653\|test_issue1661\|test_issue1700\|test_issue1705\|test_issue1727\|test_issue1741\|test_issue1744\|test_issue1746\|test_issue1749\|test_issue1750\|test_issue1751\|test_issue1766\|test_malformed_packets\|test_unit_coverage)" -E "ws\|sync" --output-on-failure -j1` | **151/151 passed** (289.18 s) (note: the `-E "ws\|sync"` filter also excluded `test_async_*`, run separately below) |
| `ctest -R "^test_async_" --output-on-failure -j1` | **24/24 passed** (19.06 s) |

Logs in WSL: `~/osa-t23-rebuild.log`, `~/osa-t23-ctest-main.log`, `~/osa-t23-ctest-extra.log`,
`~/osa-t23-ctest-async.log`. Total existing + new tests run in the three CTest batches: **295, all
passed**.

### Baseline reproduction (unfixed `origin/develop` source)

`~/paho-base` is a copy of upstream `HEAD` (`d9771238`) source; verified with
`git archive HEAD | tar -x -C /tmp/paho-head && diff -rq /tmp/paho-head/src ~/paho-base/src` (no
differences) plus the new `test/test_issue1776.c` and CMake entry. Built in
`~/osa-t23-build-base` (shared only, Debug, testing on, SSL off; rc 0). Running the same test
binary:

- Test 1 (`./test_issue1776 --test_no 1`): DISCONNECT/close/onSuccess after **6002-6003 ms**
  (expected 3500 ms, 2502-2503 ms late) → 3 assertion failures, test failed.
- Test 2 (`./test_issue1776 --test_no 2`): DISCONNECT/close/onSuccess after **2500 ms** (expected
  500 ms, 2000 ms late) → 3 assertion failures, test failed. (In this run the 3 s periodic timer
  happened to line up at ~2.5 s after the call; the issue reported 3.5 s. Either way the 500 ms
  bound fails without the fix.)

So the new test fails on unfixed source and passes with the fix.

## Gaps / notes

- Human prerequisites before any upstream submission: sign the Eclipse ECA, link the GitHub
  username, confirm the commit `Signed-off-by` email matches the Eclipse account, review the
  AI-assisted code and confirm the AI Disclosure wording (the header states the human contributor
  has reviewed and verified the code).
- Tests use wall-clock bounds (500 ms lateness allowance on top of the expected time) and are
  timing-sensitive by nature; they were stable over 5 runs here, but heavily loaded CI could
  occasionally be near the margin.
- The test is skipped on Windows (same as `test_issue1541.c` / `test_issue1689.c`); it was not
  built or run on Windows. The `src/MQTTAsyncUtils.c` change is platform-neutral.
- Only 295 selected tests were run (the full CTest list is 540). WebSocket variants (`-ws-`,
  including `test_issue1592ws`) and SSL tests were not run because the build has `PAHO_WITH_SSL=FALSE`
  and the test broker setup here is plain TCP; tests with `sync` in their names (e.g.
  `test_issue1617-sync`, `test_issue1744-sync`) were excluded from the second batch (the
  `test1`/`test2`/`test4`/`test45`/`test10`/`test11` suites from the first batch did run and pass).
- The WSL broker (port 1883) and proxy (port 1884) started for the regression run were left
  running; logs `~/osa-t23-broker.log`, `~/osa-t23-proxy.log`.
