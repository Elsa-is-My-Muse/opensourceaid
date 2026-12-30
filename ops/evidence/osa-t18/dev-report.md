# osa-t18 Developer Report — eclipse-paho/paho.mqtt.c issue #1677 (wildcards in PUBLISH topic names)

## Issue / policy verification (pre-flight, re-checked 2026-12-30T15:34Z)

- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677`:
  `{"assignees":[],"comments":0,"created_at":"2026-06-10T02:27:51Z","labels":[],"state":"open","title":"PUBLISH with wildcard characters (+/#) in topic name accepted — MQTT-3.3.2-2 violation","updated_at":"2026-06-10T02:27:51Z"}`. Unassigned, unlabelled, 0 comments.
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677/timeline --paginate` filtered for `cross-referenced`/`assigned`/`connected`/`commented`: **0 events**. No claiming comment, no linked PR, no assignment.
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677/comments`: empty.
- `gh search prs --repo eclipse-paho/paho.mqtt.c "1677 OR wildcard"` (open): **0 results**; the scout's wider searches (`wildcard`, `MQTT-3.3.2 OR topic name`) were also empty and were re-run at dispatch.
- Open PRs at check time: **46**. PRs whose open files touch `src/MQTTPacket.c`: `#1363` (2023, MQTT v5 Enhanced Authentication), `#1328` (2023, SSL cert from plain text), `#1327` (2023, read/write Int/Int4 error). None touches PUBLISH topic validation or `MQTTPacket_publish` / `MQTTPacket_send_publish`; none is from the active packet/validation contributor Roman3349 (his recent PRs #1768/#1770/#1773/#1774/#1775/#1784 touch other files).
- Issue body confirms the bug and the proposed fix location (`src/MQTTPacket.c`, `readUTFlen()` for the topic has no content validation); reported through differential fuzzing; MQTT v3.1.1 and v5.0 both affected.
- `CONTRIBUTING.md` (read from clone):
  - Legal: Eclipse ECA signing, GitHub username linked to Eclipse account, `Signed-off-by` on commits (`git commit -s`), and **commit email must equal the Eclipse Foundation account email** (human prerequisite for submission).
  - Contributing: branch from latest `develop`; tests required; commit with `-s`; squash; PR from fork to `develop`.
  - `PULL_REQUEST_TEMPLATE.md`: "At a minimum, you must sign the Eclipse ECA, and sign off each commit."
  - No AI-assistance clause in CONTRIBUTING; Eclipse Foundation GenAI disclosure guidance applies (existing repo files and commits — e.g. `98d5eddf` for #1746, `test_malformed_packets.c` — already carry an "AI Disclosure" file header and AI commit trailers). Nothing in policy blocks an AI-assisted contribution.
- `SECURITY.md`: suspected *vulnerabilities* go privately to Eclipse Security; #1677 is an already-public protocol-compliance issue (open since 2026-06-10, found by fuzzing), so normal public issue/PR process applies. No policy blocker; issue not claimed/fixed.

## Repository / branch / commit

- Clone: `G:/test/work/upstream/paho.mqtt.c` from `https://github.com/eclipse-paho/paho.mqtt.c.git` (was absent).
- Base: `origin/develop` = `d9771238c54d300e5d6e66ab73467f711ccc295c` ("Update version numbers for 1.3.17", 2026-12-12). `master` and `origin/develop` pointed at the same commit.
- Branch: `osa/osa-t18` (created from `origin/develop`).
- Commit: `3f1247a1e54a5a693460fd122ace86713058aad3` — `fix: reject wildcard characters in PUBLISH topic names`
  - Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (set with `git -c user.name=... -c user.email=...`).
  - Trailers: `Co-Authored-By: Claude Code <noreply@anthropic.com>`, `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>`, `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`, plus `Fixes #1677`.
  - **Human prerequisite:** before submitting upstream, the human must sign the Eclipse ECA and confirm the commit's `Signed-off-by` email matches their Eclipse account email (amend with the correct identity if not).
- Nothing pushed; no fork, PR, comment, label, or assignment on GitHub. Hub files only this report.

## Changed files (commit `3f1247a1`)

1. `src/MQTTPacket.h`
   - Declared `int MQTTPacket_topicNameHasWildcard(const char* topic, int len);` (internal header, no `LIBMQTT_API`; hidden in shared lib on Linux, library-internal only).
2. `src/MQTTPacket.c`
   - Added `MQTTPacket_topicNameHasWildcard(topic, len)` → non-zero if `len > 0` and `memchr(topic, '+', len)` or `memchr(topic, '#', len)` matches; `len == 0` returns 0 (empty topic name allowed, MQTT 5 topic alias).
   - `MQTTPacket_publish()` (deserializer, used by `MQTTPacket_Factory` for incoming packets, WebSocket and `MQTTPersistence_restore`): after `readUTFlen()` of the topic, rejects a topic containing `+`/`#` (MQTT-3.3.2-2 / MQTT-4.7.1-1): logs `LOG_ERROR`, frees topic and pack, returns `NULL` (no leak). All incoming PUBLISH paths go through this function, so no separate `MQTTProtocolClient` check was added; `MQTTProtocol_handlePublishes()` only ever receives a `Publish` built by this parser.
   - `MQTTPacket_send_publish()` (serializer backstop): refuses a topic with a wildcard before allocating/sending, returning `SOCKET_ERROR` and sending 0 bytes, consistent with the existing >65535-byte field check.
3. `src/MQTTClient.c`
   - `MQTTClient_publish5()` (covers `MQTTClient_publish`, `MQTTClient_publishMessage`, `MQTTClient_publishMessage5`): topic with `+`/`#` → `MQTTCLIENT_BAD_STRUCTURE` before queueing/sending (mirrors the #1746 field-length validation; prevents the serializer backstop's `SOCKET_ERROR` from disconnecting the client or returning success for QoS>0). Empty topic name still accepted (MQTT 5 topic alias, exercised by `test10-1-client_topic_aliases`).
4. `src/MQTTAsync.c`
   - `MQTTAsync_send1()` (`MQTTAsync_send`, `MQTTAsync_publish`, `MQTTAsync_sendMessage`): topic with `+`/`#` → `MQTTASYNC_BAD_STRUCTURE`; empty topic name still accepted.
5. `src/MQTTClient.h`, `src/MQTTAsync.h`
   - Documented `MQTTCLIENT_BAD_STRUCTURE` / `MQTTASYNC_BAD_STRUCTURE` as also returned for a publish topic name containing `+`/`#`; documented the requirement on `topicName`/`destinationName` of the publish/send functions.
6. `test/test_malformed_packets.c`
   - Tests 5–8: MQTT 3.1.1 and MQTT 5 PUBLISH with topic `sensor/+/temp` and `sensor/#` rejected by `MQTTPacket_publish()`, with the existing heap-tracking check (pack NULL and nothing left allocated).
7. `test/test_unit_coverage.c`
   - New `test_publish_topic_names()`: helper positive/negative cases; `MQTTPacket_publish()` accepts a plain topic (`sensor/temp`) and an MQTT 5 zero-length topic with Topic Alias property; rejects `+`/`#` for 3.1.1 and 5; no heap left allocated.
   - Extended `test_serializer_lengths()` (bumped `SERIALIZER_CASES` 7→10; Linux-only socketpair harness): `MQTTPacket_send_publish()` refuses `+`/`#` for MQTT 3.1.1 and MQTT 5 with 0 bytes written, and still sends an empty MQTT 5 topic name (5 bytes on the wire).
8. `test/test_issue1677.c` (new, MQTTAsync, broker-based, modeled on `test_issue1746.c`)
   - Tests 1 (MQTT 5) and 2 (3.1.1): for 6 wildcard topics (`sensor/+/temp`, `sensor/#`, `+`, `#`, `a/+/b/#`, `sensor/temp#`) `MQTTAsync_send` / `MQTTAsync_sendMessage` (and with response options on v5) return `MQTTASYNC_BAD_STRUCTURE`; a plain topic is accepted; then subscribe/publish/receive round trip succeeds and the client is still connected.
9. `test/test_issue1677_sync.c` (new, MQTTClient)
   - Same coverage via `MQTTClient_publish5` / `MQTTClient_publishMessage5` / `MQTTClient_publish` / `MQTTClient_publishMessage` returning `MQTTCLIENT_BAD_STRUCTURE`, plus round trip and still-connected check.
10. `test/CMakeLists.txt`
    - Added ctest entries for malformed tests 5–8, and `test_issue1677` / `test_issue1677_sync` (static + shared) with tests 1–2, timeout 60, using `MQTT_TEST_BROKER` (same pattern as #1746).

New test file headers carry the repo's standard EPL-2.0/EDL + AI Disclosure block; copyright/contributor lines use neutral "Eclipse Paho Contributors" placeholders (human submitter should replace with their own attribution if desired).

## Exact commands and results

### Environment

- Windows 11 host; no native build attempted (MinGW GCC 6.3 is old).
- WSL2 Ubuntu 22.04: `gcc 11.4.0`, `cmake 3.22.1`, `make 4.3`, `python3 3.10.12`, `git`.
- Test broker: cloned `https://github.com/eclipse/paho.mqtt.testing.git` (shallow) into `~/paho-testing-osa` (outside the repo, not committed); started per CI:
  - `cd ~/paho-testing-osa/interoperability && python3 startbroker.py -c localhost_testing.conf &` (listens on 1883)
  - `cd /mnt/g/test/work/upstream/paho.mqtt.c && python3 test/mqttsas.py &` (proxy on 127.0.0.1:1884)
- Main build (WSL ext4 dir `~/osa-t18-build`, source on `/mnt/g/...`):
  ```
  cmake -DPAHO_BUILD_STATIC=TRUE -DPAHO_BUILD_SHARED=TRUE -DCMAKE_BUILD_TYPE=Debug \
        -DPAHO_BUILD_DOCUMENTATION=FALSE -DPAHO_BUILD_SAMPLES=TRUE -DPAHO_ENABLE_TESTING=TRUE \
        /mnt/g/test/work/upstream/paho.mqtt.c
  make -j$(nproc)
  ```
  Result: Configured and built 100%, no errors. (SSL/LibreSSL not enabled: `PAHO_WITH_SSL` is OFF, so `paho-mqtt3as/3cs` and SSL tests were not built.)
- HIGH_PERFORMANCE build (`~/osa-t18-build-hp`, `PAHO_HIGH_PERFORMANCE=TRUE`, static only):
  `make test_malformed_packets-static test_unit_coverage test_issue1677-static test_issue1677_sync-static` — built with no warnings/errors.

### Tests on the fixed build (`~/osa-t18-build`)

| Command | Result |
|---|---|
| `ctest -R malformed --output-on-failure` | **8/8 passed** (tests 1–4 existing, 5–8 new) |
| `ctest -R test_unit_coverage --output-on-failure` | **1/1 passed** |
| `ctest -R unexpected_packets --output-on-failure` | **8/8 passed** |
| `ctest -R test_issue1677 --output-on-failure` | **8/8 passed** (static+shared, async+sync, MQTT 5 + 3.1.1); direct runs show 20 assertions (sync MQTT 5) and 30 assertions (async MQTT 5), 0 failures |
| `ctest -R 'test_mqtt4sync\|test_mqtt4async\|test_issue1746\|test_conformance' -j2` | 35/36 passed; **1 failure: `test_conformance-2-keepalive_ping-static`** under parallel load; **re-run alone passed** (24.05 s) — timing-sensitive flake, unrelated to this change |
| `ctest -R '^test1-\|^test2-'` | **24/24 passed** (MQTTClient/MQTTAsync basic suites, static/shared/ws, incl. will-message, persistence, proxy tests) |
| `ctest -R '^test(4\|45)-'` | **32/32 passed** (MQTTAsync 3.1.1 and MQTT 5 suites) |
| `ctest -R '^test(10\|11)-'` | **38/38 passed** (MQTT 5 sync/async conformance; includes `test10-1-client_topic_aliases`, which publishes with `""` topic + Topic Alias, and `test10-2-server_topic_aliases` — confirms empty PUBLISH topic names still work) |
| `ctest -R 'test(10\|11)-[12]-.*topic_aliases'` | **8/8 passed** (explicit topic-alias subset) |

### HIGH_PERFORMANCE build (`~/osa-t18-build-hp`)

- `ctest -R 'malformed|test_unit_coverage'` → **9/9 passed** (8 malformed + unit_coverage).
- `./test/test_issue1677_sync-static --test_no 1 --connection tcp://localhost:1883` → 20 tests, 0 failures, verdict pass.
- `./test/test_issue1677-static --test_no 2 --connection tcp://localhost:1883` → 24 tests, 0 failures, verdict pass.

### Regression proof against baseline (`origin/develop`, without the fix)

Baseline tree extracted with `git archive origin/develop` to `~/osa-t18-baseline`, overlaid only with the new/updated test sources + `test/CMakeLists.txt`, built static (`~/osa-t18-baseline-build`), run:

- `test_malformed_packets-static --test_no 5` / `6` / `7` / `8`: **each failed** ("2 tests run, 2 failures": pack not NULL and heap not unchanged) — new parser tests catch the bug for both 3.1.1 and MQTT 5, `+` and `#`.
- `test_issue1677_sync-static --test_no 1 --connection tcp://localhost:1883`: **failed, 20 tests run, 17 failures** — wildcard publishes were accepted by the API; the test broker then closed the connection (connection lost, round trip failed).
- `test_issue1677-static --test_no 1 --connection tcp://localhost:1883`: **failed, 30 tests run, 26 failures**.

### Baseline tests (unchanged areas)

Existing malformed tests 1–4, unexpected packets, test1/test2, test4/test45, test10/test11, test_issue1746, and unit_coverage all pass on the fixed build (see table), including all topic-alias tests.

## Known gaps / unverified items

1. **Human prerequisite (blocker for upstream submission only, not for local work):** Eclipse ECA must be signed by the human, GitHub username linked to the Eclipse account, and the commit `Signed-off-by` email must match the Eclipse account. Current commit uses `Elsa-is-My-Muse <chenkanghao001@outlook.com>`; verify/amend identity before submitting. Nothing was pushed or submitted.
2. **Maintainer acceptance not verified:** the issue is untriaged (no labels, no maintainer comment since 2026-06-10). Scope (rejecting at parse + API + serializer, returning `BAD_STRUCTURE`) follows the #1746 precedent in this repo but has not been confirmed by a maintainer.
3. **Windows native build/tests not run.** WSL GCC 11.4 was used; MinGW GCC 6.3 was not attempted, and clang 16 was not used. The socketpair-based serializer tests in `test_unit_coverage.c` are `#if !defined(_WIN32)` and were not compiled on Windows; `test_issue1677*` use standard C/Winsock-compatible code but were only run under Linux.
4. **SSL/LibreSSL, WebSocket-specific, macOS, select-socket variant, fuzz targets, and the full ~540-test ctest suite were not run.** Only the listed subsets (publish/sync/async/conformance/issue tests) were executed. One conformance keepalive test flaked under `-j2` and passed alone.
5. **`test_mqtt4sync.c` / `test_mqtt4async.c` are not wired into `test/CMakeLists.txt`** in this repo, so they were not built/run.
6. **Will topic wildcards not addressed.** `MQTTClient_connect`/`MQTTAsync_connect` will topics are not checked for `+`/`#`; the task scope was PUBLISH topic names only. (Spec follow-up worth considering separately.)
7. **Incoming wildcard PUBLISH handling is generic:** `MQTTPacket_publish()` returns `NULL` → `MQTTPacket_Factory` sets `SOCKET_ERROR` → the client closes the connection/connectionLost, consistent with other malformed packets. For MQTT 5 the client does not send a DISCONNECT with reason code `0x82` (Protocol Error) for this case; that is pre-existing generic malformed-packet behavior.
8. **Documentation/attribution:** new test files use "Eclipse Paho Contributors" copyright/contributor placeholders and the existing AI Disclosure block; the human should adjust attribution as needed and add a Contributors line to modified files if the maintainer expects it.
9. **Unused helper declaration risk:** `MQTTPacket_topicNameHasWildcard` is declared in the internal `MQTTPacket.h` without `LIBMQTT_API` (hidden in the shared library, as intended); not part of the public ABI.
