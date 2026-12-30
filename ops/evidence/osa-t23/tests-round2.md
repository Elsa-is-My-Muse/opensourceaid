# osa-t23 independent final testing/verification — round 2

**Verdict: PASS.**

Independent verification of `osa/osa-t23` (HEAD `5a6bfd37188561f1c24ea87a90b17fd36cedca14`,
base `d9771238c54d300e5d6e66ab73467f711ccc295c`) for eclipse-paho/paho.mqtt.c issue #1776.
No tracked files were modified; no commit, push, PR, comment, label or assignment was made.
The only file written is this report.

## 1. Repository and issue state

- `git status --porcelain` empty (clean tree), branch `osa/osa-t23`, `HEAD` =
  `5a6bfd37188561f1c24ea87a90b17fd36cedca14`, ahead of `origin/develop` by 2 commits.
- `git diff --check d9771238..HEAD`: clean (rc 0).
- Issue #1776 via `gh api repos/eclipse-paho/paho.mqtt.c/issues/1776`:
  `state=open`, `assignee=null`, `assignees=[]`, `labels=[]`, `comments=0`.
  Timeline events: 0. Comments: 0.
- Competing PRs: `gh pr list --state open --search '1776'` → empty;
  `--search 'disconnect in:title'` → only #1784 ("Call either disconnected or
  connectionLost on a server DISCONNECT - fixes #1781", unrelated);
  `gh pr list --state all --search '1776'` → only closed #1182 (unrelated).
  No competing or duplicate work found.

## 2. Commit messages, trailers, diff stat

- `5a6bfd37` parent `f1d13743bb24b8727d368dcc6dbc014a383b9ff0`, parent `f1d13743` = `d9771238`.
- Both commits authored and committed by `Elsa-is-My-Muse <chenkanghao001@outlook.com>`.
- Trailers on both commits (exactly two each):
  - `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>`
  - `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`
  No `Co-Authored-By` / AI co-author trailer. `f1d13743` message has `Fixes #1776`;
  `5a6bfd37` message has `Issue #1776`.
- `git diff --stat d9771238..HEAD`:
  - `src/MQTTAsyncUtils.c` | 90 ++-
  - `test/CMakeLists.txt` | 18 +
  - `test/test_issue1541.c` | 2 +-
  - `test/test_issue1776.c` | 1021 ++++++++++
  - 4 files changed, 1119 insertions(+), 12 deletions(-).

## 3. Environment and build

WSL2 `Ubuntu-22.04`, `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`,
Python 3.10.12. Fresh build directory created from the committed tree (not the developer's
build dir) with `-DPAHO_BUILD_STATIC=TRUE -DPAHO_BUILD_SHARED=TRUE
-DCMAKE_BUILD_TYPE=Debug -DPAHO_ENABLE_TESTING=TRUE -DPAHO_WITH_SSL=FALSE`:
configure rc 0, build rc 0, 0 warnings in the build log. Both `test/test_issue1776` (shared)
and `test/test_issue1776-static` were built.

## 4. test_issue1776 repeated runs (fresh shared + static binaries)

Bounds enforced by `check_timing()`: not more than 100 ms early and not more than 500 ms late
relative to `t_call + expected` (and, test 2, not before the recorded PUBACK time).
Test 1: 3500 ms timeout, no PUBACK (accepted 3400-4000 ms). Test 2: 500 ms PUBACK, 10 s
timeout (accepted 400-1000 ms, and >= t_puback - 100 ms). Test 3: client A timeout 1200 ms
(accepted 1100-1700 ms), client B timeout 300 ms with 700 ms slow onSuccess callback
(accepted 200-800 ms).

**Shared (`test/test_issue1776`)** — 5 full runs (all 3 tests) + 3 standalone `--test_no 3` runs:

| Run | Test 1 | Test 2 | Test 3 A | Test 3 B | Result |
|---|---|---|---|---|---|
| full 1 | 3501 ms | 505 ms | 1201 ms | 301 ms | pass, rc 0 |
| full 2 | 3501 ms | 502 ms | 1201 ms | 301 ms | pass, rc 0 |
| full 3 | 3501 ms | 501 ms | 1200 ms | 300 ms | pass, rc 0 |
| full 4 | 3501 ms | 500 ms | 1201 ms | 301 ms | pass, rc 0 |
| full 5 | 3501 ms | 502 ms | 1201 ms | 300 ms | pass, rc 0 |
| test3 1 | - | - | 1203 ms | 301 ms | pass, rc 0 |
| test3 2 | - | - | 1202 ms | 301 ms | pass, rc 0 |
| test3 3 | - | - | 1201 ms (onSuccess 1202) | 302 ms | pass, rc 0 |

For every observation (DISCONNECT received, connection closed, onSuccess) the same value
within 0-1 ms was recorded; no "not premature" or "in time" assertion failed.

**Static (`test/test_issue1776-static`)** — 5 full runs + 3 standalone `--test_no 3` runs:

| Run | Test 1 | Test 2 | Test 3 A | Test 3 B | Result |
|---|---|---|---|---|---|
| full 1 | 3502 ms | 502 ms | 1202 ms | 301 ms | pass, rc 0 |
| full 2 | 3501 ms | 500-501 ms | 1200 ms | 300 ms | pass, rc 0 |
| full 3 | 3501 ms | 500 ms | 1201 ms | 301 ms | pass, rc 0 |
| full 4 | 3501 ms | 501 ms | 1202 ms | 301 ms | pass, rc 0 |
| full 5 | 3501 ms | 501 ms | 1201 ms | 300 ms | pass, rc 0 |
| test3 1 | - | - | 1201 ms | 301 ms | pass, rc 0 |
| test3 2 | - | - | 1201 ms | 301 ms | pass, rc 0 |
| test3 3 | - | - | 1200 ms | 300 ms | pass, rc 0 |

All 16 runs ended with `verdict pass`, 0 failures, exit code 0. Test 3's two-client deadlines
sat at 1200-1203 ms (A) and 300-302 ms (B), matching the expected ~1200/300 ms and not the
~1900 ms A regression seen on round 1.

## 5. Failure on unfixed / earlier code (new tests are regression tests)

Built independently in fresh directories (shared only, same Debug/SSL-off settings), using
`git archive` of the respective commit with `test/test_issue1776.c` and `test/CMakeLists.txt`
overlaid from HEAD:

- **Unfixed base `d9771238`** (confirmed no `static int MQTTAsync_checkTimeouts(int ...)`
  in its `src/MQTTAsyncUtils.c`): `./test_issue1776` → **rc 12, verdict fail**, 12 assertion
  failures. Test 1 completed at 6000 ms (onSuccess 6001 ms, 2500-2501 ms late); test 2 at
  2501 ms (2001 ms late); test 3 client A at 3001 ms (1801 ms late), client B at 3001 ms
  (2701 ms late). Each observation failed the "in time" (500 ms) assertion.
- **Round-1 fix `f1d13743`** with the round-2 tests: `./test_issue1776 --test_no 3` →
  **rc nonzero, verdict fail**, 3 failures. Client A completed at 1901 ms (701 ms late,
  exceeding the 500 ms limit); client B at 300 ms. Confirms test 3 specifically catches the
  staggered-deadline bug that commit `5a6bfd37` fixes.

## 6. Regression ctest batches (fresh build, plain-TCP broker 1883 and proxy 1884)

Broker `startbroker.py -c localhost_testing.conf` (port 1883) and proxy
`mqttsas.py 127.0.0.1 1883 1884` (port 1884) were running in WSL (left by the developer) and
used as-is; no broker/proxy was restarted.

| Command | Result |
|---|---|
| `ctest -R '^(test_issue1776\|test_issue1541\|test_issue1689\|test1-\|test2-\|test4-\|test45-\|test10-\|test11-\|test_conformance)' -E 'ws' --output-on-failure -j1` | **122/122 passed** (320.62 s). Breakdown: test1 14, test2 2, test4 16, test45 16, test10 18, test11 20, test_conformance 20, test_issue1541 4, test_issue1689 6, test_issue1776 6 (shared + static tests 1-3, each passed in 1.0-4.0 s) |
| `ctest -R '^test_async_' --output-on-failure -j1` | **24/24 passed** (18.97 s) |

## 7. Cleanup and limits

- All temporary verification directories and logs created in WSL (`~/osa-t23-verify-*`, fresh
  build dirs for HEAD, base and round-1 trees) were removed after extracting the results. The
  developer's pre-existing `~/osa-t23-*` directories and the broker/proxy processes were left
  untouched. No tracked or untracked file changes remain in the repository (`git status
  --porcelain` empty after testing).
- Not verified (outside scope / environment): Windows, SSL and WebSocket variants, and the
  full 542-test suite. Timing assertions are wall-clock based; under this run's load they had
  ample margin (0-5 ms late vs. 500 ms allowed, 0-3 ms early vs. 100 ms allowed).
