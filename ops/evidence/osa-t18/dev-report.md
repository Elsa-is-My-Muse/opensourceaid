# osa-t18 Developer Report — eclipse-paho/paho.mqtt.c issue #1677 (wildcards in PUBLISH topic names)

> **Round 3 (after review-round2 REQUEST CHANGES):** the local-only branch commit was
> amended again to **`dd2a88937ddc5464dd39fed437e4f86e600f2f8e`** (previously reviewed
> `333855aa45f7cc0fff9217f7683d009740b5d993`, originally `3f1247a1e54a5a693460fd122ace86713058aad3`;
> single commit, parent `d9771238`, not pushed). Both round-2 review findings are fixed; see
> "Round 3 changes" and "Round 3 verification" below. Earlier sections are kept as history.

## Issue / policy verification (pre-flight, re-checked 2026-12-30T15:34Z)

- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677`:
  `{"assignees":[],"comments":0,"created_at":"2026-06-10T02:27:51Z","labels":[],"state":"open","title":"PUBLISH with wildcard characters (+/#) in topic name accepted — MQTT-3.3.2-2 violation","updated_at":"2026-06-10T02:27:51Z"}`. Unassigned, unlabelled, 0 comments.
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677/timeline --paginate` filtered for `cross-referenced`/`assigned`/`connected`/`commented`: **0 events**. No claiming comment, no linked PR, no assignment.
- `gh api repos/eclipse-paho/paho.mqtt.c/issues/1677/comments`: empty.
- `gh search prs --repo eclipse-paho/paho.mqtt.c "1677 OR wildcard"` (open): **0 results**; wider searches (`wildcard`, `MQTT-3.3.2 OR topic name`) also empty.
- Open PRs at check time: **46**. PRs whose open files touch `src/MQTTPacket.c`: `#1363`, `#1328`, `#1327` (all 2023, unrelated: Enhanced Authentication, SSL cert from plain text, Int/Int4 read/write). None touches PUBLISH topic validation.
- Issue body confirms the bug and the proposed fix location (`src/MQTTPacket.c`, `readUTFlen()` for the topic has no content validation); reported through differential fuzzing; MQTT v3.1.1 and v5.0 both affected.
- `CONTRIBUTING.md`: Eclipse ECA signing, GitHub username linked to Eclipse account, `Signed-off-by` on commits, **commit email must equal the Eclipse Foundation account email** (human prerequisite); branch from `develop`; tests required; PR from fork to `develop`. No AI-assistance clause; Eclipse GenAI disclosure guidance applies (repo files/commits already carry AI Disclosure headers and AI trailers, e.g. `98d5eddf` for #1746). `PULL_REQUEST_TEMPLATE.md`: at minimum sign ECA and sign off each commit. Nothing in policy blocks an AI-assisted contribution.
- `SECURITY.md`: suspected *vulnerabilities* go privately to Eclipse Security; #1677 is an already-public protocol-compliance issue, so normal public issue/PR process applies. No policy blocker; issue not claimed/fixed.

## Repository / branch / commit

- Clone: `G:/test/work/upstream/paho.mqtt.c` from `https://github.com/eclipse-paho/paho.mqtt.c.git`.
- Base: `origin/develop` = `d9771238c54d300e5d6e66ab73467f711ccc295c` ("Update version numbers for 1.3.17", 2026-12-12).
- Branch: `osa/osa-t18` (local only; never pushed; no fork/PR/comment/label upstream).
- **Final commit: `dd2a88937ddc5464dd39fed437e4f86e600f2f8e`** — `fix: reject wildcard characters in PUBLISH topic names` (single commit on `osa/osa-t18`, parent `d9771238`; amended from `333855aa45f7cc0fff9217f7683d009740b5d993`, which was local-only).
  - Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>`.
  - Trailers: `Assisted-by: Claude Code (deepseek-flash[1m]) <noreply@anthropic.com>` and `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`; also `Fixes #1677`. **`Co-Authored-By: Claude Code` removed** per review (no tool listed as a contributor).
  - **Human prerequisite:** before upstream submission the human must sign the Eclipse ECA, link their GitHub username, confirm the commit `Signed-off-by` email matches their Eclipse account, confirm the AI disclosure wording, and actually review the AI-assisted code (the files' AI Disclosure statement says the human contributor has reviewed and verified it).

## Round 2 changes (reviewed as `333855aa`; now part of final commit `dd2a8893`, addressed round-1 review findings)

1. **HIGH — restored/persisted wildcard PUBLISH commands (`src/MQTTAsyncUtils.c`).**
   - In `MQTTAsync_processCommand()`, after a queued/restored command's content has been fully restored and `MQTTAsync_unpersistCommand()` has already removed its persisted command record (existing code just above), and before any protocol exchange, a PUBLISH whose `destinationName` contains `+`/`#` is discarded:
     - logs `LOG_ERROR` "Discarding a publish command with a wildcard topic name for client %s";
     - invokes `onFailure` / `onFailure5` (`MQTTASYNC_BAD_STRUCTURE`, `packet_type = PUBLISH`) if set (restored commands have no callbacks);
     - calls `MQTTAsync_freeCommand(command)` once (frees topic, payload, properties);
     - does **not** call `MQTTProtocol_startPublish`, does not append to `outboundMsgs`, and does not disconnect;
     - sets `command_handled = 1` so the send thread keeps draining following commands immediately (`exit:` returns `(command != NULL || command_handled)`).
   - Persisted *wire* packets (`s-`/`s5-` outbound PUBLISH records) with a wildcard topic are rejected during `MQTTPersistence_restorePackets()` by `MQTTPacket_publish()` and removed via the existing bad-record `premove` path; persisted *command* records (`c-`/`c5-`) are handled by the new check.
   - Both the delete-oldest-buffer path and `MQTTAsync_destroy` already unpersist/free queued commands as before.
2. **HIGH — test harness attribution (`test/test_issue1677.c`, `test/test_issue1677_sync.c`).**
   - Restored `Copyright (c) 2026 Ian Craggs` and the EPL-2.0 / EDL-v1.0 notice, matching `test_issue1746*.c`.
   - Contributors lines now identify the source harness and the adaptation:
     - `Ian Craggs - initial implementation of test_issue1746.c, the harness this test is adapted from` / `... test_issue1746_sync.c ...`
     - `Elsa-is-My-Muse - adaptation for issue #1677, wildcard topic names`
   - `@file` comment states the options, logging, client setup and round-trip helpers are adapted from `test_issue1746.c` / `test_issue1746_sync.c` by Ian Craggs, and that tests 3/4 use `mem_persistence.c`.
   - Retained the AI Disclosure + `SPDX-License-Identifier: EPL-2.0 and CC0-1.0` block with the human-verified statement.
3. **MEDIUM — parallel static/shared broker tests (`test/test_issue1677.c`, `test/test_issue1677_sync.c`, `test/CMakeLists.txt`).**
   - Added `unique_id()` generating client IDs from a per-test stem plus the process ID (`t1677a1_<pid>`, `t1677a2_<pid>`, `t1677s1_<pid>`, `t1677s2_<pid>`, `t1677r5_<pid>`, `t1677r3_<pid>`; observer `o<clientid>`), with topics derived from the client ID (`test_issue1677/<clientid>...`). Static and shared variants are separate processes, so they use distinct IDs/topics and cannot take over each other's sessions. No CTest resource lock was needed; verified with `ctest -j6`.
4. **LOW — serializer test (`test/test_unit_coverage.c`).**
   - `SERIALIZER_CASES` increased 10 → 11 (new case for MQTT 5 `#`).
   - Added MQTT 5 `#` zero-write case (`sensor/#`, `SOCKET_ERROR`, 0 bytes).
   - Empty MQTT 5 topic name test now supplies a real Topic Alias 1 property and verifies the exact **8-byte** QoS 0 packet: `30 06 00 00 03 23 00 01` (header, remaining length, zero topic length, property length 3, Topic Alias id 0x23, alias 1). Added `bytes_sent_into()` so the test checks both length and bytes; `bytes_sent()` now wraps it.
   - Added parser boundary case: UTF-8 topic `sensors/café` (`0xc3 0xa9`) with payload `'+', '#', 0x00, 0xc3, 0xa9` accepted with the payload intact (wildcards/NUL only in payload, multibyte topic accepted).
5. **New tests — legacy persisted wildcard command across session resumption (`test/test_issue1677.c` tests 3 and 4, MQTT 5 and 3.1.1).**
   - Uses the existing in-memory user persistence `test/mem_persistence.c`; `mem_persistence.c` is now linked into `test_issue1677` (`test/CMakeLists.txt`), and `main()` calls `mem_persistence_init(MQTTAsync_malloc)`.
   - Writes legacy persisted PUBLISH command records in the `MQTTAsync_persistCommand` format: `c5-1`/`c-1` QoS 1 to `sensor/+/legacy` (token 1) followed by `c5-2`/`c-2` QoS 1 to the unique restored topic (token 2).
   - First clears any broker session with an empty store (clean connect/disconnect/destroy), then stores the legacy records, starts an observer client subscribed to the restored topic, creates the test client with the persistence, and connects with a persistent session (`cleansession=0`; MQTT 5 `cleanstart=0` with Session Expiry Interval 60).
   - Asserts: the valid publish after the discarded command arrives at the observer; the client remains connected with no `connectionLost`; both command records are removed from persistence; the QoS 1 wire record clears; after disconnecting, reconnecting with `cleanstart=0`/`cleansession=0` (session resumption) and waiting 1 s, the client is still connected with no `connectionLost`, and a subscribe/publish round trip succeeds; finally clears the server session.
   - CMake registers `test_issue1677-3-restored-mqtt5[-static]` and `test_issue1677-4-restored-mqtt311[-static]` (tests 3/4 are MQTTAsync only; the sync client has no async command persistence). Names: `ISSUE1677_NAMES "" mqtt5-requests mqtt311-requests restored-mqtt5 restored-mqtt311`.

## Round 2 verification (WSL2 Ubuntu 22.04, GCC 11.4, CMake 3.22.1, make 4.3, Python 3.10.12)

Environment: paho.mqtt.testing `startbroker.py -c localhost_testing.conf` (port 1883) and `test/mqttsas.py` (proxy 1884) from the repo, as in CI. Main build `~/osa-t18-build`: `PAHO_BUILD_STATIC=TRUE PAHO_BUILD_SHARED=TRUE CMAKE_BUILD_TYPE=Debug PAHO_ENABLE_TESTING=TRUE` (SSL off). Build completed with **no warnings/errors** (fixed a `-Wformat-truncation` by enlarging the test `topic` buffer to 160).

| Command | Result |
|---|---|
| `ctest -R 'malformed\|test_unit_coverage\|unexpected_packets\|test_issue1677' --output-on-failure` | **29/29 passed** (8 malformed, 1 unit_coverage, 8 unexpected, 12 issue1677 incl. 4 restore) |
| `./test/test_issue1677 --test_no 3 --connection tcp://localhost:1883` | **40 tests run, 0 failures, verdict pass** (MQTT 5 restored command) |
| `./test/test_issue1677 --test_no 4 --connection tcp://localhost:1883` | **40 tests run, 0 failures, verdict pass** (MQTT 3.1.1 restored command) |
| `ctest -j6 -R 'test_issue1677' --output-on-failure` | **12/12 passed in 1.38 s** (parallel static+shared, unique IDs/topics) |
| `ctest -R 'test_persistence_restore\|test_queue_persistence\|test_issue1746'` | **32/32 passed** (4 persistence_restore + 12 queue_persistence + 16 issue1746) |
| `ctest -R '^test(4\|45\|10\|11)-'` | **70/70 passed** (test4 16, test45 16, test10 18, test11 20; incl. topic-alias tests) |
| `ctest -R '^test1-\|^test2-\|test_conformance'` | **44/44 passed** (24 test1/test2 + 20 conformance) |
| HIGH_PERFORMANCE build (`~/osa-t18-build-hp`, static only, rebuilt): `ctest -R 'malformed\|test_unit_coverage'` | **9/9 passed** |
| HIGH_PERFORMANCE `./test/test_issue1677-static --test_no 3` and `--test_no 4` | **40 tests, 0 failures each** |
| `gcc -Wall -Wextra -Wno-unused-parameter -fsyntax-only` on modified test files and `src/MQTTAsyncUtils.c` | no new warnings |

### Regression proof for the new restore tests (reviewed commit `3f1247a1`, without the `MQTTAsyncUtils.c` fix)

Extracted `git archive HEAD` (at `3f1247a1`) into `~/osa-t18-reviewbase`, overlaid only the updated `test/test_issue1677.c`, `test/mem_persistence.c/.h`, `test/CMakeLists.txt`, built static (`~/osa-t18-reviewbase-build`), ran:

- `./test/test_issue1677-static --test_no 3 --connection tcp://localhost:1883` → **FAILED: 28 tests run, 6 failures** — `connection lost` after the restored wildcard command, a command record left in persistence (`1 command records left`), disconnect failures, and reconnect failed (`connected 0, failed 1`). Confirms the test reproduces finding 1.

### Round 1 baseline results (still valid; origin/develop `d9771238` / reviewed `3f1247a1`)

- `test_malformed_packets-static --test_no 5..8` on `origin/develop`: each failed (2 tests, 2 failures: pack not NULL, heap changed).
- `test_issue1677_sync-static --test_no 1` on `origin/develop`: 20 tests, 17 failures; `test_issue1677-static --test_no 1`: 30 tests, 26 failures (wildcard publish accepted, broker closed the connection).
- On the fixed build, `test10-1-client_topic_aliases` / `test11-1-client_topic_aliases` publish with `""` topic + Topic Alias and pass (empty topic names preserved).

## Changed files (commit `333855aa` vs `origin/develop` d9771238)

1. `src/MQTTPacket.h` — declare `MQTTPacket_topicNameHasWildcard()`.
2. `src/MQTTPacket.c` — helper (rejects ASCII `+`/`#` within the declared topic length; zero length allowed); `MQTTPacket_publish()` rejects a wildcard topic, frees topic+pack, returns NULL; `MQTTPacket_send_publish()` refuses a wildcard topic before sending (`SOCKET_ERROR`, 0 bytes).
3. `src/MQTTClient.c` — `MQTTClient_publish5()` returns `MQTTCLIENT_BAD_STRUCTURE` for a wildcard topic (covers publish / publish5 / publishMessage / publishMessage5).
4. `src/MQTTAsync.c` — `MQTTAsync_send1()` returns `MQTTASYNC_BAD_STRUCTURE` for a wildcard topic (covers send / publish / sendMessage).
5. `src/MQTTAsyncUtils.c` — `MQTTAsync_processCommand()` keeps the original persisted key through decoding, removes the exact record with `premove(phandle, key)` (falling back to `MQTTAsync_unpersistCommand()` when there is no saved key, and freeing the key once on each path), and discards a restored/queued wildcard PUBLISH command after restoring/unpersisting it, invoking failure callbacks if present, freeing it once, keeping the connection up, and reporting the command as handled.
6. `src/MQTTClient.h`, `src/MQTTAsync.h` — document `BAD_STRUCTURE` and the publish topic-name restriction.
7. `test/test_malformed_packets.c` — tests 5–8 (wildcard `+`/`#` in MQTT 3.1.1 and MQTT 5 PUBLISH rejected, no heap leak).
8. `test/test_unit_coverage.c` — `test_publish_topic_names()` (helper, plain topic, MQTT 5 Topic Alias empty topic, UTF-8 topic with wildcards/NUL in payload, wildcard rejections, no heap left); serializer cases: MQTT 3.1.1 `+`/`#`, MQTT 5 `+`/`#` zero-write, and empty MQTT 5 topic with Topic Alias 1 verified as the exact 8-byte QoS 0 packet.
9. `test/test_issue1677.c` — new: MQTTAsync broker test (requests; tests 3/4 restored legacy wildcard command + valid publish across persistent session resumption for MQTT 5/3.1.1; test 5 cross-version c-1 wildcard + c5-2 valid with an MQTT 5 client; CONNACK `sessionPresent` required on resumption; c-/c5- and s-/s5- cleanup asserted; attribution restored; PID-unique IDs).
10. `test/test_issue1677_sync.c` — new: MQTTClient broker test (requests; attribution restored; PID-unique IDs).
11. `test/CMakeLists.txt` — malformed tests 5–8; `test_issue1677` linked with `mem_persistence.c`, tests 1–5 (static+shared), `test_issue1677_sync` tests 1–2 (static+shared).

## Round 3 changes (after review-round2; final commit `dd2a88937ddc5464dd39fed437e4f86e600f2f8e`)

1. **MEDIUM — cross-version persistence cleanup (`src/MQTTAsyncUtils.c`, `MQTTAsync_processCommand()`).**
   - The restore/unpersist block now keeps the original key from `command->key` in a local `key` variable through decoding (detaching it from the command first so `MQTTAsync_restoreCommand()` cannot leak or free it), chooses the decoder from that key's prefix (`c5-` → MQTT 5, `c-` → MQTT 3.1.1), and then removes the persisted record with `persistence->premove(phandle, key)` — the exact key the record was stored under — instead of `MQTTAsync_unpersistCommand()`, which derives `c5-`/`c-` from the *client's* MQTT version and seqno.
   - The local `key` is freed once on every path (success, pget/afterRead failure, decode failure, success without a key). Commands without a saved key (`command->key == NULL`, e.g. non-persisted or non-PUBLISH commands) keep the existing `MQTTAsync_unpersistCommand(command)` fallback.
   - The wildcard discard branch then runs as before (frees the command once, calls failure callbacks if present, keeps the connection up).
2. **MEDIUM — tests exercise real session resumption and assert cleanup (`test/test_issue1677.c`, `test/CMakeLists.txt`).**
   - `onConnect()` and `onConnect5()` now capture `response->alt.connect.sessionPresent` into a shared `session_present` (reset to -1 on each connect). After the second persistent connection (session resumption) `run_restore_test()` asserts `session_present == 1`.
   - After polling for the QoS 1 wire record, the test now asserts `mem_persistence_count("s-") == 0 && mem_persistence_count("s5-") == 0` (no longer falls through on timeout). The command-record assertion likewise checks both `c-` and `c5-` prefixes are zero.
   - Added **test 5** (`test_issue1677-5-restored-cross-version[-static]`, MQTT 5 client): stores a 3.1.1-format wildcard command `c-1` (`sensor/+/legacy`, QoS 1) followed by a valid MQTT 5-format command `c5-2` (unique restored topic, QoS 1), connects with a persistent MQTT 5 session, verifies delivery of the valid publish, that both `c-`/`c5-` records are removed and that the connection stays up, then resumes the session (`sessionPresent == 1`) and round-trips. `run_restore_test()` was parameterized with `legacy_version` and uses `legacy_prefix`/`valid_prefix` for the two records.
   - CMake registers tests 3, 4 and 5 (MQTTAsync static+shared); `ISSUE1677_NAMES` gained `restored-cross-version`.

## Round 3 verification (WSL2 Ubuntu 22.04, GCC 11.4, CMake 3.22.1, paho.mqtt.testing broker/proxy)

Main build `~/osa-t18-build` rebuilt with no warnings/errors.

| Command | Result |
|---|---|
| `ctest -R 'malformed\|test_unit_coverage\|unexpected_packets\|test_issue1677'` | **31/31 passed** (8 malformed, 1 unit_coverage, 8 unexpected, 14 issue1677 incl. tests 3/4/5 static+shared) |
| `ctest -j6 -R 'test_issue1677'` | **14/14 passed in 1.60 s** (parallel static+shared with PID-unique IDs) |
| `ctest -R 'test_persistence_restore\|test_queue_persistence\|test_issue1746'` | **32/32 passed** |
| `ctest -R '^test(4\|45\|10\|11)-'` | **70/70 passed** |
| `ctest -R '^test1-\|^test2-\|test_conformance'` | **44/44 passed** |
| HIGH_PERFORMANCE build (`~/osa-t18-build-hp`, static): `ctest -R 'malformed\|test_unit_coverage'` | **9/9 passed** |
| HIGH_PERFORMANCE `./test/test_issue1677-static --test_no 3/4/5` | **verdict pass each** |
| `gcc -Wall -Wextra -Wno-unused-parameter -fsyntax-only` on modified test files and `src/MQTTAsyncUtils.c` | no new warnings |

### Regression proof for the cross-version fix (reviewed commit `333855aa`, before the key fix)

Extracted `git archive HEAD` (at `333855aa`) into `~/osa-t18-r2base`, overlaid the updated `test/test_issue1677.c`, `mem_persistence.c/.h` and `test/CMakeLists.txt`, built static (`~/osa-t18-r2base-build`), ran:

- `./test/test_issue1677-static --test_no 5 --connection tcp://localhost:1883` → **FAILED: 42 tests run, 1 failure** — `the command records were removed` with `1 and 0 command records left` (the `c-1` record was left in the store because `c5-1` was removed instead). Confirms test 5 reproduces review-round2 finding 1; with the fix it passes (42 tests, 0 failures).

### Round 2 verification (kept for history; commit `333855aa` / now `dd2a8893`)

- 29/29 focused, 12/12 parallel, 32/32 persistence+issue1746, 70/70 test4/45/10/11, 44/44 test1/2+conformance, HIGH_PERFORMANCE 9/9 + restore tests; restore test failed on `3f1247a1` (28 tests, 6 failures). Details as in the tables above.

## Known gaps / unverified items

1. **Human prerequisites for upstream submission (not done here):** Eclipse ECA signing, GitHub username link, `Signed-off-by` email matching the Eclipse account (commit uses `Elsa-is-My-Muse <chenkanghao001@outlook.com>`), human review/verification of the AI-assisted code, and confirmation of the `Assisted-by` wording. Nothing was pushed or submitted.
2. **Maintainer acceptance not verified:** issue is untriaged; scope follows repo precedent (#1746) and the issue's suggested fix.
3. **Not run:** native Windows/MinGW build and tests (WSL GCC 11.4 used; serializer socketpair tests are `#if !defined(_WIN32)`), SSL/LibreSSL build and TLS tests, macOS, select-socket variant, fuzz targets, and the full ~560-test ctest suite (only the listed subsets were run). The proxy/WebSocket tests were included only where they appear in test1/test2.
4. **Will topic wildcards** are out of scope (PUBLISH topic names only).
5. **Incoming wildcard PUBLISH handling is generic:** `MQTTPacket_publish()` returns NULL → `SOCKET_ERROR` → client closes the connection; for MQTT 5 the client does not send DISCONNECT reason 0x82 for this case (pre-existing generic malformed-packet behavior).
6. **Persisted wildcard wire packets** (`s-`/`s5-` outbound PUBLISH records) are handled by the existing bad-record removal path through `MQTTPacket_publish()`; not separately exercised by a new test (the new tests cover persisted *command* records `c-`/`c5-`).
7. **Attribution wording:** `Elsa-is-My-Muse` and the `Assisted-by: Claude Code (deepseek-flash[1m])` wording should be confirmed by the human submitter; the AI Disclosure statement assumes human review before submission.
