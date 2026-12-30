# osa-t23 independent test/verification — eclipse-paho/paho.mqtt.c issue #1776

**Verdict: PASS** for commit `f1d13743bb24b8727d368dcc6dbc014a383b9ff0` on branch `osa/osa-t23`
(shared and static new test pass, unfixed base fails both cases, 144 regression tests pass, issue
state and commit content check out), with the caveats listed at the end. Verification was run
2026-12-31 ~02:24–02:34 CST (UTC+8) from an exported archive of the commit; no tracked repo file
was edited, committed, pushed, or touched upstream by this tester. Only this file was written.

## 1. Repository, issue and commit checks

- Working tree at task start (02:24–02:25 CST): `git status --porcelain=v1 --untracked-files=all`
  = 0 lines (clean). `git rev-parse HEAD` =
  `f1d13743bb24b8727d368dcc6dbc014a383b9ff0`; branch `osa/osa-t23`, tracking `origin/develop`
  (`d9771238`), `ahead 1`. `git log -1 --format='%H %P'` →
  `f1d13743bb24b8727d368dcc6dbc014a383b9ff0 d9771238c54d300e5d6e66ab73467f711ccc295c`
  (sole parent = base `d9771238`).
- **Concurrent change during the run (not made by this tester):** `git status` first showed
  0 modified files at 02:24, then 3 modified files from ~02:32:40–02:33:15 CST
  (`src/MQTTAsyncUtils.c`, `test/CMakeLists.txt`, `test/test_issue1776.c`, uncommitted, content
  not in `f1d13743`, e.g. a new `SEND_COMMAND_BATCH` define and a rewritten
  `test/test_issue1776.c`). This coincides with `review.md` (02:27, verdict REQUEST CHANGES) in
  this evidence directory; another worker appears to be applying review fixes on top of the
  commit. HEAD stayed `f1d13743` throughout. All test results below were produced from a
  `git archive f1d13743...` export taken at 02:25, so they describe the committed code only,
  not the later working-tree edits.
- Issue #1776 via `gh api repos/eclipse-paho/paho.mqtt.c/issues/1776`:
  `state=open`, `assignee=null`, `assignees=[]`, `labels=[]`, `comments=0`,
  `created_at=2026-12-11T14:40:49Z`, `updated_at=2026-12-11T14:40:49Z`,
  title "MQTTAsync_disconnect() with messages in flight completes up to ~3 s after its timeout
  or the last PUBACK". Timeline events (`issues/1776/timeline --paginate`): 0.
- Competing PRs: `gh search prs --repo eclipse-paho/paho.mqtt.c "1776"` → only `#1182` (closed,
  unrelated `MQTTASyncSocketConnected`). `gh pr list --state open --search "1776 OR disconnect
  timeout OR checkTimeouts OR issue1776"` → `[]`. `--state all --search "disconnect in:title"`
  → `#1784` (open, server-sent DISCONNECT, fixes #1781), `#1767` (closed), `#1728` (merged) and
  older closed/merged PRs; none address #1776. No open PR or comment claims #1776.

## 2. Commit / diff inspection

`git show --stat f1d13743`: single commit, author/committer `Elsa-is-My-Muse
<chenkanghao001@outlook.com>`, 4 files, +625/-9:
`src/MQTTAsyncUtils.c` (+48/-9 net), `test/CMakeLists.txt` (+18), `test/test_issue1541.c` (1
comment line), `test/test_issue1776.c` (new, 566 lines). Commit message describes the root
cause (3 s throttle in `MQTTAsync_checkTimeouts`), the fix (check pending disconnect on every
send-thread scan; return wait bounded by earliest pending disconnect timeout), tests, and has
`Fixes #1776`, `Assisted-by:` and `Signed-off-by:` matching author, no AI `Co-Authored-By`.

Diff read-through:
- `MQTTAsync_checkTimeouts()` now returns `int wait`, checks `DISCONNECTING` clients on every
  call, leaves connect-timeout / reconnect checks behind the 3000 ms `periodic` flag, and
  returns `min(timeout, remaining disconnect deadline)`. `MQTTAsync_sendThread()` calls it
  before `Thread_wait_evt(send_evt, wait)` instead of after the wait. No lock-order change;
  mutex is unlocked before the wait.
- `test/CMakeLists.txt` registers `test_issue1776`/`-static` with `--test_no 1|2`, TIMEOUT 60,
  following the existing `foreach(SUFFIX -static "")` pattern.
- `test/test_issue1776.c`: self-contained loopback MQTT 3.1.1 server in a pthread; QoS 1
  publish with withheld PUBACK. Skipped on Windows (`#if !defined(_WINDOWS)`). Checks:
  onSuccess called once, no onFailure, no connectionLost, DISCONNECT seen, connection closed,
  and each of onSuccess / DISCONNECT / close at most 500 ms after the expected time.
  **Note (independently observed, same as review item 2):** the assertions are upper bounds
  only — a client that disconnected immediately would produce negative lateness and pass; there
  is no lower-bound check that the in-flight message was actually waited for. The shared
  fields are plain `volatile` with no atomics/mutex (review item 3). Test 2's `send_puback()`
  is a no-op if the connection already closed.

## 3. Environment and builds (fresh, independent of dev's build dirs)

WSL2 `Ubuntu 22.04.5 LTS`, `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, 16
cores. Fresh exports in `/tmp/osa-t23-verify` (outside the tracked tree):
- `fixed/` = `git archive f1d13743`; `build-fixed/`: CMake
  `PAHO_BUILD_STATIC=TRUE PAHO_BUILD_SHARED=TRUE CMAKE_BUILD_TYPE=Debug PAHO_ENABLE_TESTING=TRUE
  PAHO_WITH_SSL=FALSE`; configure rc 0, full build rc 0, **0 warnings** in the build log;
  `test_issue1776` and `test_issue1776-static` built.
- `base/` = `git archive d9771238` (blob hash of `src/MQTTAsyncUtils.c` =
  `ae4be257…`, matching `git show d9771238:src/MQTTAsyncUtils.c`; `diff -rq base/src fixed/src`
  shows only `MQTTAsyncUtils.c` differing) plus `test/test_issue1776.c`, `test/CMakeLists.txt`,
  `test/test_issue1541.c` from the fixed export; `build-base/` shared only (`PAHO_BUILD_STATIC=FALSE`),
  Debug/tests/SSL off, `--target test_issue1776`, rc 0, 0 warnings.
- Sanity: working-tree `src/MQTTAsyncUtils.c` (CRLF checkout) equals the archive export
  (LF blob) `diff --strip-trailing-cr` → identical; WSL `git status` "all files modified" is
  only CRLF/filemode drift on `/mnt/g`, Windows `git status` was authoritative and clean.

## 4. New test: fixed vs unfixed base

Fixed, `build-fixed/test/test_issue1776` (shared) and `test_issue1776-static`, 5 runs each, both
tests in each run (all `rc=0`, "verdict pass", 15 then 30 assertions, 0 failures):

| Run | shared test 1 (expected 3500) | shared test 2 (expected 500) | static test 1 | static test 2 |
|---|---|---|---|---|
| 1 | 3501 ms | 505 ms | 3501 ms | 501 ms |
| 2 | 3501 ms | 502 ms | 3502 ms | 502 ms |
| 3 | 3501 ms | 503 ms | 3504 ms | 503 ms |
| 4 | 3500 ms | 501 ms | 3501 ms | 500 ms |
| 5 | 3502/3503 ms | 500 ms | 3501 ms | 501 ms |

(DISCONNECT, socket close and onSuccess timestamps were within 0–1 ms of each other in every
run; all well within the 500 ms allowance.)

Unfixed base (`build-base/test/test_issue1776`, shared):

| Case | DISCONNECT / closed / onSuccess | Late vs expected | Assertions | Result |
|---|---|---|---|---|
| test 1, `--test_no 1` | 6001 ms | 2501 ms | 3 failures | verdict fail, rc 3 |
| test 2, `--test_no 2` | 3515 ms | 3015 ms | 3 failures | verdict fail, rc 3 |
| both, test 1 | 6006 ms | 2506 ms | 3 failures | fail |
| both, test 2 | 2501 ms | 2001 ms | 3 failures | fail, rc 6 |
| test 1 repeat | 6002 ms | 2502 ms | 3 failures | fail |
| test 2 repeat | 2501 ms | 2001 ms | 3 failures | fail |

So the reported bug reproduces on `d9771238` (test 1 ~6.0 s instead of 3.5 s; test 2 2.5–3.5 s
instead of 0.5 s) and both cases pass with the commit.

## 5. Regression tests on fixed build (ctest, `-j1`, WSL broker on 1883 + proxy 1884)

Broker/proxy used were the ones already listening in WSL from the dev run (`startbroker.py -c
localhost_testing.conf` pid 5749 on 0.0.0.0:1883; `mqttsas.py 127.0.0.1 1883 1884` pid 5751 on
127.0.0.1:1884); this tester started no additional broker processes.

| Batch | Command | Result | Time |
|---|---|---|---|
| A | `ctest -R "^(test_issue1776\|test_issue1541\|test_issue1689\|test_conformance)" -E "ws" --output-on-failure -j1` | **34/34 passed** (issue1541 4, issue1689 6, conformance 20, issue1776 4: 4.01 s / 1.00 s / 4.01 s / 1.01 s) | 140.24 s |
| B | `ctest -R "^(test1-\|test2-\|test4-\|test45-\|test10-\|test11-)" -E "ws" --output-on-failure -j1` | **86/86 passed** | 172.64 s |
| C | `ctest -R "^test_async_" --output-on-failure -j1` | **24/24 passed** | 18.96 s |

Total: 144/144 passed, 0 failed (120 requested selection + 24 extra `test_async_*` tests, the
latter added because `src/MQTTAsyncUtils.c` is the async client). WebSocket, SSL and Windows
variants were not run (build is `PAHO_WITH_SSL=FALSE`, plain TCP broker, WSL only).

## 6. Cleanup and notes

- Temp artifacts: `/tmp/osa-t23-verify` (exports, out-of-tree build dirs, logs) was created only
  in WSL `/tmp` and removed after the run. Nothing was written into the repository or into the
  evidence directory except this `tests.md`. The dev-run broker/proxy processes on 1883/1884
  were left as found.
- Caveats for the coordinator:
  1. Verify against the **committed** `f1d13743` only. The working tree was edited by another
     worker at 02:32–02:33 CST after `review.md` (uncommitted changes to `MQTTAsyncUtils.c`,
     `test/CMakeLists.txt`, `test/test_issue1776.c`); those edits are untested here and the tree
     is no longer clean at hand-off.
  2. The new test checks only upper bounds, so premature disconnect completion would not be
     caught; it also uses plain `volatile` shared state (matches review findings 2 and 3).
     Review finding 1 (multi-client staggered disconnect deadlines) is not exercised by the
     test; the single-client scenario verified here is correct.
  3. Results are wall-clock timing based (500 ms allowance); observed margins here were 0–5 ms.
