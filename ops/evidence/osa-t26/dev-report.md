# osa-t26 Developer Report (rev 2) — nanomq/nanomq issue #2524 (MQTT 5 client Topic Alias mapping persists across Network Connections)

## Status

Fix implemented, built and tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1, Ninja 1.10.1),
and committed locally on `osa/osa-t26` as two commits on top of `master` (`92777371`). Nothing was
pushed, commented, labelled, assigned, or opened upstream.

- **Repository:** `G:/test/work/upstream/nanomq` (cloned with `git clone --recursive` from
  `https://github.com/nanomq/nanomq.git`, default branch `master`).
- **Branch:** `osa/osa-t26`, base `92777371eb78be07451189014017f304b3d6271f` (`master`).
- **Commit 1 (round 1):** `647dec2bc8c24e570aef499c2d1b21aac06dd548` — `* FIX [pub_handler] reset
  topic alias mapping per Network Connection` (clears the pipe alias queue on accepted CONNACK,
  returns `PROTOCOL_ERROR` / DISCONNECT 0x82 for empty-topic unknown alias, unit test).
- **Commit 2 (round 2, addresses Codex review):**
  **`f933bf2920b63c012be483e493e57b04d509719c`** — `* FIX [pub_handler] bind topic aliases to
  the network connection` (per-connection ownership, broker `server_cb` regression test).
- Author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`; `Signed-off-by` trailer per
  `CONTRIBUTING.md`; no AI attribution trailer (not required by upstream, per task).
- Submodules present and unchanged: `nng` (NanoNNG `ff43a7b641634b3086d4c698bd819a530901bb76`),
  `extern/l8w8jwt` (2.5.0), `nanomq_cli/nftp-codec` (`e14f1811`). The recursive clone also pulled
  NanoNNG's nested submodules (msquic etc.), which are not built by this configuration. The
  `nng` submodule is untouched by both commits.
- Working-tree line endings normalized to LF (local `core.autocrlf=false` in the repo and `nng`
  submodule only; no tracked content changes outside the commits).

## Review findings and resolution

Codex review (`review.md`) verdict REQUEST CHANGES, two findings:

1. **HIGH — old PUBLISH can restore an alias after takeover; late old disconnect can delete the
   new connection's mapping.** Resolved in commit `f933bf29`:
   - Client-to-server Topic Alias mappings are no longer keyed by `work->pid.id` (the client-id
     hash shared by persistent-session reconnects/takeovers) or cleared by pipe id. A new
     connection-owned key map in `nanomq/pub_handler.c` (`alias_conn_map`, khash keyed by
     `uintptr_t conn_param *`, guarded by an `nng_mtx`) assigns a unique uint32 key per
     Network Connection; the global NanoNNG alias table is keyed by that key.
   - `conn_param` is allocated per Network Connection and refcounted by every message cloned from
     it, so its address is unique among all connections that still have messages in flight. A
     delayed PUBLISH from replaced connection A can only write under A's key, never B's; a late
     disconnect event for A removes only A's key, never B's.
   - `nmq_topic_alias_connection_open(work->cparam)` is called on accepted broker CONNACK
     (`reason_code == 0`, `broker.c:577-588`): it rotates the key for that conn_param and deletes
     any queue left under a previous key for a reused conn_param address. Rejected CONNACK
     (`reason_code != 0`) does not rotate or clear anything.
   - `nmq_topic_alias_connection_close(work->cparam)` replaces the old
     `dbhash_del_atpair_queue(work->pid.id)` in the `CMD_DISCONNECT_EV` handler
     (`broker.c:625-627`). The broker `CONNACK`/`CMD_PUBLISH` error flow (DISCONNECT 0x82, CLOSE)
     is unchanged.
   - Session subscriptions (`dbtree`) and QoS state are untouched.
2. **MEDIUM — regression test performed the reset itself and reused one connection.** Resolved in
   commit `f933bf29`:
   - New `nanomq/tests/broker_topic_alias_test.c` (registered in `nanomq/tests/CMakeLists.txt`
     with `--wrap=nng_ctx_send,--wrap=nng_ctx_recv`) drives the real `server_cb()` state machine
     using the pattern from `broker_recv_error_test.c` with distinct `conn_param` connections
     sharing one client id / pipe-id hash (`0x252410`, client id `ta-client`):
     accepted CONNACK for A → A establishes alias 1 and resolves it (delivery to subscriber pipe
     7 asserted); rejected CONNACK (0x05) for C leaves A's mapping intact; takeover CONNACK for B
     → a delayed PUBLISH from A with alias 1 does **not** populate B's table; B's empty-topic
     alias 1 reuse fails with state `CLOSE`, no outbound PUBLISH, and a captured DISCONNECT frame
     `E0 02 82 00` (reason `0x82`), followed by the CLOSE rearm; a separate live connection D
     registers alias 1 fresh and resolves it to D's topic/pipe 9; a late `CMD_DISCONNECT_EV` for
     old connection A does not erase D's mapping (D still resolves alias 1 afterwards).
   - `test_pub_v5_topic_alias_per_connection` in `pub_handler_test.c` no longer deletes the
     table: it uses two distinct conn_params with the same pid id and the real publish path to
     check per-connection isolation in both directions.
   - `auth_http_fail_closed_test.c` still passes unchanged in round 2 (its alias 1 setup is a real
     publish on one connection; unknown in-range aliases 2–4 expect `PROTOCOL_ERROR`, alias 5
     above the maximum expects `TOPIC_ALIAS_INVALID`).

## Issue / policy verification

Checked read-only with `gh` on 2026-12-30 ~18:40Z and again 2026-12-30T19:06Z (UTC); no upstream
actions were taken:

- `gh api repos/nanomq/nanomq/issues/2524` → open, `assignees=[]`, `comments=0`, no labels,
  created/updated `2026-12-17T05:38:50Z`, author `gcf3711`.
- `gh api repos/nanomq/nanomq/issues/2524/timeline --paginate --jq length` → `0`.
- Open PRs (11): #2539, #2538 (for #2515), #2504, #2450, #2444, #2405, #2255, #2063, #1991,
  #1901, #484. Keyword PR search for `topic alias OR alias OR pub_handler OR 2524` → #2538,
  #2450, #2255, #2444 only; none fixes #2524.
- Repo: MIT, default `master`, pushed `2026-12-30T13:46:30Z`, 69 open issues.
- `CONTRIBUTING.md`: PRs against `master`, tests expected (`cmake .. -DDEBUG=ON -DASAN=ON
  -DNANOMQ_TESTS=ON`, `ctest`), MIT, **Signed-off-by required**, commit format
  `* <type> [<scope>] <subject>`. No CLA, no AI clause, no assignment gate. `CodeGuidance.md`
  reviewed.

## Root cause

1. `nano_pipe_start()` (`nng/src/sp/protocol/mqtt/nmq_mqtt.c:729-730`) replaces the NNG pipe id
   with `nanomq_siphash_32(clientid)` via `nni_pipe_set_pid()`; `work->pid.id` is that shared
   client-id hash (`broker.c:377`).
2. `handle_pub()` stored client-to-server aliases in the global NanoNNG alias table keyed by
   `work->pid.id`, so reconnects/takeovers of one persistent session shared one alias table.
3. Persistent cached sessions suppress `CMD_DISCONNECT_EV` (`nmq_mqtt.c:925-947` sets
   `p->event = false`), so the old cleanup did not run on clean persistent disconnect.
4. Even with a CONNACK clear (round 1), the key was still the shared pipe id: a delayed PUBLISH
   from replaced connection A could insert after B's clear (restoring the alias for B), and a late
   A disconnect event could delete B's fresh mapping. NanoNNG releases the socket lock before
   invoking the application and can retire/rearm pipes during delivery, so this ordering is
   reachable.
5. On lookup miss for an empty-topic PUBLISH, `handle_pub()` returned `TOPIC_ALIAS_INVALID` →
   DISCONNECT `0x80`; MQTT 5 §3.3.4 requires Protocol Error, DISCONNECT `0x82`.

## Changed files

Commit `647dec2b` (round 1):
1. `nanomq/apps/broker.c` — accepted CONNACK clears the alias queue (round 2 changes this to
   `nmq_topic_alias_connection_open`).
2. `nanomq/pub_handler.c` — empty-topic unknown-alias lookup returns `PROTOCOL_ERROR` (kept).
3. `nanomq/tests/pub_handler_test.c` — initial regression test (rewritten in round 2).
4. `nanomq/tests/auth_http_fail_closed_test.c` — unknown in-range alias expects
   `PROTOCOL_ERROR`; only alias above maximum expects `TOPIC_ALIAS_INVALID` (kept).

Commit `f933bf29` (round 2):
5. `nanomq/include/pub_handler.h` — declares `nmq_topic_alias_init`,
   `nmq_topic_alias_connection_open`, `nmq_topic_alias_connection_close`.
6. `nanomq/pub_handler.c` — connection-owned alias key map (`alias_conn_map`, `nng_mtx`,
   rotating keys), `topic_alias_key()` used for insert/lookup in `handle_pub()`, connection
   open/close/init functions.
7. `nanomq/apps/broker.c` — `nmq_topic_alias_init()` at broker startup (next to
   `dbhash_init_alias_table()`); CONNACK reason 0 calls `nmq_topic_alias_connection_open`;
   `CMD_DISCONNECT_EV` calls `nmq_topic_alias_connection_close(work->cparam)`.
8. `nanomq/tests/broker_topic_alias_test.c` (new) — broker `server_cb` regression described above.
9. `nanomq/tests/CMakeLists.txt` — registers `broker_topic_alias_test` with
   `-Wl,--wrap=nng_ctx_send,--wrap=nng_ctx_recv`.
10. `nanomq/tests/pub_handler_test.c` — rewritten per-connection test using distinct conn_params,
    real publish path, and `nmq_topic_alias_connection_close` in the release helper.

## Build and test results (round 2, commit `f933bf29`)

Environment: WSL2 Ubuntu 22.04, `Linux 6.18.58.1-microsoft-standard-WSL2`,
`gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, `ninja 1.10.1`, Python 3.10.12.
Source `/mnt/g/test/work/upstream/nanomq`; build dirs on WSL ext4.

| Command | Result |
|---|---|
| `ninja -C ~/osa-t26-build -j8` | rc 0, 57 targets, **no warnings** (`logs/osa-t26-r2-build.log`) |
| `~/osa-t26-build/nanomq/tests/broker_topic_alias_test` | rc 0, `PASS broker topic alias ownership across connections` |
| `~/osa-t26-build/nanomq/tests/pub_handler_test` | rc 0 (rewritten per-connection test included) |
| `~/osa-t26-build/nanomq/tests/auth_http_fail_closed_test` | rc 0, `auth_http_fail_closed_test: passed` |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^(nanomq\.(pub_handler_test\|auth_http_fail_closed_test\|broker_topic_alias_test\|broker_recv_error_test\|broker_order_test\|broker_order_contract_test\|broker_order_backpressure_test)\|nng\.mqtt)"` | **11/11 passed** (7 NanoMQ + 4 NanoNNG; `logs/osa-t26-r2-ctest-focused.log`) |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^nanomq\."` | **40/42 passed** (196 s; `logs/osa-t26-r2-ctest-nanomq.log`). Only `nanomq.http_server_test` and `nanomq.rule_engine_test` time out: this out-of-tree build dir breaks their relative config/cert paths (`../../../nanomq/tests/nanomq_test.conf` and `../../../etc/certs/...`, resolved from `~/osa-t26-build/nanomq/tests` → `~/nanomq/...` does not exist), so the broker never binds port 8081. They are unrelated to the change and previously failed for a port conflict as well. |

Port cleanup: the leftover `python3 startbroker.py -c localhost_testing.conf` (PID 5749, port
1883) and its `python3 mqttsas.py 127.0.0.1 1883 1884` proxy (PID 5751, port 1884), both from
the earlier osa-t23 task, were stopped (`kill`, then `kill -9`; ports 1883 and 1884 verified free).
After that, the round-1 "NanoNNG listener failures" are gone: `nng.mqtt_broker_tcp`,
`nng.mqttv5_broker_tcp`, `nng.mqtt_tcp`, `nng.mqtt.transport.mqtt.mqtt_tcp_test` and
`nanomq.mqtt_api_test` all pass.

Correction to the round-1 report: the round-1 focused log actually contained **13 NanoMQ + 2
NanoNNG passes** (not 15 NanoMQ passes) plus 2 NanoNNG listener failures caused by port 1883
contention, and `nanomq.mqtt_api_test` failed for the same reason. The full NanoMQ run in round 1
was 38/41 (the 3 failures all from port 1883 contention); with the port freed and the new test
added, round 2 is 40/42 (only the two out-of-tree relative-path tests).

### End-to-end reproducer (issue #2524 script, round 2 broker)

Reproducer extracted verbatim from the issue body:
`repro_nanomq_inbound_topic_alias_persists.py`; helper `run_repro.sh` starts the locally built
broker with `.github/scripts/nanomq-topic-alias.conf` on an ephemeral port (18850–18852).

- **Original reproducer (`logs/osa-t26-r2-repro-repro.log`):** `stale Topic Alias did not route
  across connections`, `leaked_to_obs=False`, `RESULT: NOT REPRODUCED` (rc 0). Unfixed base
  (`92777371`) was captured in round 1: `REPRODUCED`, `leaked_to_obs=True`, rc 1
  (`logs/osa-t26-repro-base.log`).
- **DISCONNECT/EOF probe (`repro_probe_disconnect.py`, `logs/osa-t26-r2-probe-repro.log`):**
  `[conn2] <-- PUBACK pid=3 rc=0x00` then `[conn2] <-- DISCONNECT rc=0x82  e0028200`;
  `arm: sp=1 c2_closed=True c2_pkts=[(4, 0), (14, 130)] leaked_to_obs=False`.
- **Takeover probe keeping conn1 open (`repro_probe_takeover.py`,
  `logs/osa-t26-r2-takeover-repro.log`):** same — DISCONNECT `0x82`, connection closed,
  `leaked_to_obs=False`.

## Gaps / notes

- **Pre-existing early acknowledgment (NanoNNG, track separately):** QoS 1/2 PUBLISH packets are
  acknowledged in the NanoNNG transport receive path (`broker_tcp.c:716-746`,
  `nmq_mqtt.c:1228-1244`) before `handle_pub()` validates the topic alias, so a rejected client
  sees `PUBACK 0x00` followed by `DISCONNECT 0x82` and close. Fixing that needs a NanoNNG
  submodule change and affects all QoS 1 validation errors; out of scope for this nanomq-only
  fix. The broker-level unit test verifies the DISCONNECT frame `E0 02 82 00` and no delivery.
- **Alias value 0 / sanitizer detail (corrects round-1 report):** in v5 PUBLISH decode,
  `sanitize_out_pub_properties()` (`nng/src/supplemental/mqtt/mqtt_codec.c:4145-4149,4171-4174`)
  strips a `TOPIC_ALIAS` property whose value is 0 before `handle_pub()` runs. With an empty
  topic this reaches the missing-alias `PROTOCOL_ERROR` path (asserted by
  `auth_http_fail_closed_test`); the `alias_val == 0` range check in `handle_pub()` is a
  defensive check that is not reached through the broker decoder. An alias above
  `max_topic_alias` still returns `TOPIC_ALIAS_INVALID` (DISCONNECT `0x80` via
  `nano_dismsg_composer` default).
- **Residual lifecycle note:** a persistent cached session that is resumed (old pipe retired
  without a disconnect event) leaves its old `conn_param` entry/key in the nanomq map and the
  alias queue in the global table until that `conn_param` address is reused (rotated by the next
  accepted CONNACK) or `dbhash_destroy_alias_table()` runs. This matches the old table's
  cleanup behavior and is bounded by allocator address reuse within the process; a stricter
  cleanup would need a teardown hook in NanoNNG's cached-session path (submodule change).
- A misbehaving client that pipelines a PUBLISH before receiving CONNACK could have that
  PUBLISH processed before the CONNACK worker rotates the key; it would only touch the new
  connection's own conn_param key and the subsequent rotation drops it, so it cannot leak to or
  corrupt another connection.
- Only Linux/WSL GCC 11.4 Debug was exercised; no ASAN/TSAN, no Windows build, no upstream CI.
  The `nng` submodule and its nested submodules were not modified.

## Artifacts in this directory

- `dev-report.md` — this report.
- `issue-2524-body.md` — verbatim issue body captured at development time.
- `repro_nanomq_inbound_topic_alias_persists.py` — reproducer extracted verbatim from the issue.
- `repro_probe_disconnect.py`, `repro_probe_takeover.py` — variants that read past PUBACK to
  capture DISCONNECT/EOF, and keep conn1 open for the takeover case.
- `run_repro.sh` — starts a local broker and runs the reproducer.
- `logs/` — round-1 and round-2 build/rebuild logs, reproducer/probe logs, and ctest logs
  (`osa-t26-r2-*`).
