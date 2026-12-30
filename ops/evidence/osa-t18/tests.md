# osa-t18 independent final testing / verification

**Verdict: PASS**

Independent verification of eclipse-paho/paho.mqtt.c issue #1677, branch `osa/osa-t18`,
commit `dd2a88937ddc5464dd39fed437e4f86e600f2f8e` (base `d9771238c54d300e5d6e66ab73467f711ccc295c`),
performed 2026-12-31 on the reviewer's side from the dev report and round-3 review. No tracked
repository file was modified; nothing was committed, pushed, commented or opened upstream. The
only file written is this report. (Temporary build copies were created under `/tmp` inside WSL.)

## 1. Repository, commit and issue checks

| Check | Command / source | Result |
|---|---|---|
| Working tree clean | `git status --porcelain` (Windows side, `G:/test/work/upstream/paho.mqtt.c`) | empty (clean) |
| Branch | `git branch --show-current` | `osa/osa-t18` |
| HEAD | `git rev-parse HEAD` | `dd2a88937ddc5464dd39fed437e4f86e600f2f8e` (matches task) |
| Parent / base | `git log -1 --format='%P'`; `git merge-base --is-ancestor d9771238 HEAD` | sole parent `d9771238c54d300e5d6e66ab73467f711ccc295c`; ancestor check OK |
| Author / committer | `git log -1 --format='%an <%ae> \| %cn <%ce>'` | `Elsa-is-My-Muse <chenkanghao001@outlook.com>` both |
| Trailers | `git log -1 --format=%B` | `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>`, `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`, `Fixes #1677`; **no `Co-Authored-By`** |
| Diff whitespace | `git diff --check d9771238..HEAD` | clean (exit 0) |
| Diff stat | `git diff --stat d9771238..HEAD` | 12 files, 1547 insertions(+), 18 deletions(-): `src/MQTTAsync.c` +2, `src/MQTTAsync.h` 9, `src/MQTTAsyncUtils.c` 66, `src/MQTTClient.c` +2, `src/MQTTClient.h` 15, `src/MQTTPacket.c` +33, `src/MQTTPacket.h` +2, `test/CMakeLists.txt` +53, `test/test_issue1677.c` +750 (new), `test/test_issue1677_sync.c` +412 (new), `test/test_malformed_packets.c` 46, `test/test_unit_coverage.c` 175 |
| Issue #1677 state | `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677` | `state=open`, `assignees=[]`, `labels=[]`, `comments=0`, title "PUBLISH with wildcard characters (+/#) in topic name accepted — MQTT-3.3.2-2 violation", created/updated 2026-06-10T02:27:51Z |
| Issue timeline | `gh api .../issues/1677/timeline --paginate` filtered on `cross-referenced`/`assigned`/`connected`/`commented` | 0 events |
| Issue comments | `gh api .../issues/1677/comments` | 0 |
| Competing PRs | `gh search prs --repo eclipse-paho/paho.mqtt.c "1677"` | `[]` (0 results) |

Diff stat and commit message match the dev report and review-round3 description.

## 2. Test environment

- WSL2 Ubuntu 22.04, GCC 11.4.0, CMake 3.22.1 (confirmed in WSL).
- Broker: `~/paho-testing-osa/interoperability/startbroker.py -c localhost_testing.conf` (port 1883),
  proxy: repo `test/mqttsas.py 127.0.0.1 1883 1884` (port 1884), both started fresh for this run and
  stopped afterwards.
- Main build `~/osa-t18-build`: `CMAKE_HOME_DIRECTORY=/mnt/g/test/work/upstream/paho.mqtt.c`,
  Debug, `PAHO_BUILD_STATIC=TRUE`, `PAHO_BUILD_SHARED=TRUE`, `PAHO_ENABLE_TESTING=TRUE`,
  `PAHO_HIGH_PERFORMANCE=OFF`. `make -j6` ran with no work/warnings: binary matches HEAD content.
  (WSL's `git status` over `/mnt/g` reports every file modified because of CRLF vs. the Windows
  checkout; `git -c core.fileMode=false diff --ignore-cr-at-eol --stat` is empty, and the Windows-side
  tree is clean.)
- HIGH_PERFORMANCE build `~/osa-t18-build-hp`: same source dir, static only,
  `PAHO_HIGH_PERFORMANCE=TRUE`. `make -j6` succeeded.

## 3. Test results (all run on commit `dd2a8893`)

### Focused batch — `ctest -R 'malformed|test_unit_coverage|unexpected_packets|test_issue1677' --output-on-failure`

**31/31 passed** (11.74 s):
- `test_malformed_packets-1..8` (static; tests 5–8 = publish-topic-plus/hash in MQTT 3.1.1 and 5): **8/8 passed**
- `test_unit_coverage` (test #208): passed (1/1)
- `test_sync/async_unexpected_packets-1..3` (static + shared): **8/8 passed**
- `test_issue1677` static + shared: tests 1 (mqtt5-requests), 2 (mqtt311-requests), 3 (restored-mqtt5),
  4 (restored-mqtt311), 5 (restored-cross-version) → **10/10 passed**; plus `test_issue1677_sync`
  static + shared tests 1, 2 (mqtt5-requests, mqtt311-requests) → **4/4 passed**; total **14/14** issue tests.

### Direct issue1677 runs (`--connection tcp://localhost:1883`)

| Binary | Test | Result |
|---|---|---|
| `test_issue1677-static` | `--test_no 3` | 42 tests run, 0 failures, verdict pass |
| `test_issue1677-static` | `--test_no 4` | 42 tests run, 0 failures, verdict pass |
| `test_issue1677-static` | `--test_no 5` | 42 tests run, 0 failures, verdict pass |
| `test_issue1677` (shared) | `--test_no 5` | 42 tests run, 0 failures, verdict pass |

### Parallel — `ctest -j6 -R 'test_issue1677'`

**14/14 passed in 1.60 s** (static + shared issue1677 and issue1677_sync, PID-unique client IDs/topics).

### Persistence + issue1746 — `ctest -R 'test_persistence_restore|test_queue_persistence|test_issue1746'`

**32/32 passed** (4 persistence_restore, 12 queue_persistence, 16 issue1746).

### test4 / test45 / test10 / test11 — `ctest -R '^test(4|45|10|11)-'`

**70/70 passed** (91.22 s).

### test1 / test2 / conformance — `ctest -R '^test1-|^test2-|test_conformance'`

**44/44 passed** (188.73 s; includes proxy/WebSocket paths where registered).

### HIGH_PERFORMANCE build (`~/osa-t18-build-hp`, `PAHO_HIGH_PERFORMANCE=TRUE`)

- `ctest -R 'malformed|test_unit_coverage'`: **9/9 passed** (8 malformed incl. tests 5–8 + unit_coverage).
- `test_issue1677-static --test_no 3`, `4`, `5` against port 1883: **42 tests, 0 failures, verdict pass** each.

## 4. Independent regression proof — cross-version test 5 fails on `333855aa`

Without touching the repository, `git archive 333855aa45f7cc0fff9217f7683d009740b5d993 | tar -x`
into `/tmp/osa-t18-verify-r2base`, overlaid only the HEAD versions of `test/test_issue1677.c`,
`test/mem_persistence.c`, `test/mem_persistence.h`, `test/CMakeLists.txt` (i.e. the test code is
identical to `dd2a8893`, while `src/MQTTAsyncUtils.c` is the pre-key-fix version from `333855aa`),
configured static-only Debug and built `test_issue1677-static` successfully, then ran:

```
./test/test_issue1677-static --test_no 5 --connection tcp://localhost:1883
```

Result on `333855aa`: **FAILED — 42 tests run, 1 failure**:
`Assertion failed, file /tmp/osa-t18-verify-r2base/test/test_issue1677.c, line 610, description: the command records were removed / 1 and 0 command records left`, verdict fail. The `c-1` record
persisted by the 3.1.1-format legacy wildcard command is left behind because the wrong `c5-1` key is
removed. The identical test passes (42 tests, 0 failures) on `dd2a8893`, confirming both the test's
sensitivity and the round-3 fix.

## 5. Notes / limits

- Verified by running: focused malformed/unit/unexpected/issue1677, direct tests 3/4/5, parallel
  issue tests, persistence + issue1746, test4/45/10/11, test1/2 + conformance, HIGH_PERFORMANCE
  malformed/unit/restore tests, and the `333855aa` regression reproduction.
- Not run (consistent with the dev report's declared gaps): full ~560-test suite, native
  Windows/MinGW build, SSL/TLS build and tests, macOS, select-socket variant, fuzz targets.
- Human upstream prerequisites (Eclipse ECA, account email match, human code review/verification of
  AI-assisted code) remain for the submitter and are outside this test task.
