# osa-t26 Independent Verification Report — nanomq/nanomq issue #2524

Date: 2026-12-31 (UTC ~19:30–19:41)
Verifier: independent test worker (no tracked edits, no commit/push/PR/comment)
Task: verify commit `f933bf2920b63c012be483e493e57b04d509719c` on branch `osa/osa-t26`
(base `92777371eb78be07451189014017f304b3d6271f`) for issue #2524
(MQTT 5 client-to-server Topic Alias mapping persists across Network Connections).

**Verdict: PASS**

## 1. Repository and issue state

Checked at start of verification (before any build):

- `git rev-parse HEAD` = `f933bf2920b63c012be483e493e57b04d509719c`, branch `osa/osa-t26`, 2 commits
  on top of base `92777371` (`647dec2b`, `f933bf29`).
- `git status --porcelain` was **empty** at start (clean tree); submodules at expected commits
  (`nng` `ff43a7b`, `extern/l8w8jwt` `ee445f6`, `nanomq_cli/nftp-codec` `e14f181`), all clean.
  (See §7 for a concurrent-edit observation that occurred late in the run.)
- `gh api repos/nanomq/nanomq/issues/2524`: `state=open`, `assignees=[]`, `comments=0`,
  `labels=[]`, author `gcf3711`, created/updated `2026-12-17T05:38:50Z`,
  title "MQTT 5: Client-to-Server Topic Alias mapping carries forward across Network
  Connections ([MQTT-3.3.2-7], [MQTT-4.13.1-1])".
- `gh api repos/nanomq/nanomq/issues/2524/timeline --paginate --jq length` → `0`.
- Open PRs (11): #2539, #2538, #2504, #2450, #2444, #2405, #2255, #2063, #1991, #1901, #484.
  Keyword PR search (`open`, 2524 / "topic alias") returned only #2538 (for #2515) and #2450
  (log categories); none competes with/fixes #2524.

## 2. Diff review (brief)

`git diff --stat 92777371..HEAD`: 7 files, +642/−13:
`nanomq/apps/broker.c`, `nanomq/include/pub_handler.h`, `nanomq/pub_handler.c`,
`nanomq/tests/CMakeLists.txt`, `nanomq/tests/auth_http_fail_closed_test.c` (both commits),
`nanomq/tests/broker_topic_alias_test.c` (new, 364 lines), `nanomq/tests/pub_handler_test.c`.
`nng` submodule unchanged by the commits.

- `pub_handler.c`: per-connection key map `alias_conn_map` (khash keyed by `conn_param *`
  address) guarded by `nng_mtx`, rotating non-zero uint32 keys; `topic_alias_key()` used for
  both `dbhash_insert_atpair` and `dbhash_find_atpair` in `handle_pub()`; empty-topic PUBLISH
  with unestablished in-range alias now returns `PROTOCOL_ERROR` (was `TOPIC_ALIAS_INVALID`).
  `nmq_topic_alias_init/open/close` implemented; `close` removes only its own key's queue.
- `broker.c`: `nmq_topic_alias_init()` at broker startup; accepted CONNACK (`reason_code==0`)
  calls `nmq_topic_alias_connection_open(work->cparam)`; `CMD_DISCONNECT_EV` calls
  `nmq_topic_alias_connection_close(work->cparam)` instead of
  `dbhash_del_atpair_queue(work->pid.id)`. Rejected CONNACK does not rotate/clear.
- `broker_topic_alias_test.c`: drives real `server_cb()` with wrapped `nng_ctx_send/recv`;
  distinct conn_params same client-id hash `0x252410`; asserts accepted CONNACK, alias
  establish/use, rejected CONNACK leaves mapping, takeover delayed old PUBLISH does not
  populate new table, stale empty-topic reuse → state `CLOSE`, DISCONNECT header `E0 02`
  reason `0x82`, no PUBLISH, rearm; separate connection D fresh alias works; late disconnect
  of old A does not erase D's mapping; refcount checks and teardown.
- `pub_handler_test.c`: rewritten per-connection test using two distinct conn_params with same
  pid hash through the real `handle_pub()` path; release helper uses
  `nmq_topic_alias_connection_close`.
- `auth_http_fail_closed_test.c`: aliases 2–4 (in range, unestablished) now expect
  `PROTOCOL_ERROR`; alias 5 (> max) expects `TOPIC_ALIAS_INVALID`; alias 1 established by a
  real publish. Consistent with MQTT 5 §3.3.4 / [MQTT-3.3.2-7].
- No issue found in the diff. Minor non-blocking notes: lazy `nmq_topic_alias_init()` inside
  `topic_alias_key()` is not itself race-guarded, but the broker calls it at startup, so
  normal path is safe; `topic_alias_key()` falls back to `work->pid.id` only when
  `cparam == NULL` (not the broker path).

## 3. Environment and build

WSL2 Ubuntu 22.04, `Linux 6.18.58.1-microsoft-standard-WSL2`, GCC 11.4.0
(`Ubuntu 11.4.0-1ubuntu1~22.04.5`), CMake 3.22.1, Ninja 1.10.1, Python 3.10.12, 16 cores.

Independent fresh builds (not reusing dev build dirs), built from the clean committed tree
before the concurrent edits noted in §7:

| Build | Command | Result |
|---|---|---|
| HEAD tests build (`~/osa-t26-verify-build`) | `cmake -G Ninja -DNANOMQ_TESTS=ON /mnt/g/test/work/upstream/nanomq && ninja -j8` | rc 0, 647/647 targets, no errors; 11 warnings all pre-existing in `nng` (`stats.c`, `http_client.c`, `conf.c`, `mqtt_qos_db.c`), none in changed nanomq files |
| HEAD broker binary (`~/osa-t26-verify-bin`) | `cmake -G Ninja -DNANOMQ_TESTS=OFF ... && ninja -j8 nanomq` | rc 0, 146/146 targets, binary at `~/osa-t26-verify-bin/nanomq/nanomq` |
| Base broker binary (`~/osa-t26-verify-base-build`) | source tree from `git archive 92777371` (verified base `broker.c:617` `dbhash_del_atpair_queue(work->pid.id)`, no `nmq_topic_alias_*`), `cmake -G Ninja -DNANOMQ_TESTS=OFF ... && ninja -j6 nanomq` | rc 0, 146/146 targets, binary built ~03:37:10 (before concurrent nng edit at 03:37:43) |

## 4. Focused tests (HEAD build)

`ctest --output-on-failure -j1` on `~/osa-t26-verify-build`,
regex `^(nanomq\.(pub_handler_test|auth_http_fail_closed_test|broker_topic_alias_test|broker_order_test|broker_order_contract_test|broker_order_backpressure_test)|nng\.mqtt)`:

- **10/10 passed** (30.44 s): 4 NanoNNG (`nng.mqtt.transport.mqtt.mqtt_tcp_test`,
  `nng.mqtt_tcp`, `nng.mqtt_broker_tcp`, `nng.mqttv5_broker_tcp`) and 6 NanoMQ
  (`broker_topic_alias_test`, `pub_handler_test`, `auth_http_fail_closed_test`,
  `broker_order_test`, `broker_order_contract_test`, `broker_order_backpressure_test`).
- `nanomq.broker_recv_error_test` run separately: **passed** (so 11/11 across the dev-report
  focused set).
- Direct binary runs: `broker_topic_alias_test` → rc 0, `PASS broker topic alias ownership
  across connections`; `auth_http_fail_closed_test` → rc 0, `auth_http_fail_closed_test:
  passed`; `pub_handler_test` → rc 0.
- `broker_order` suite: 3/3 passed (`broker_order_test` 4.01 s, `broker_order_contract_test`
  0.03 s, `broker_order_backpressure_test` 13.01 s).

## 5. Full NanoMQ ctest (HEAD build)

`ctest --output-on-failure -j1 -R "^nanomq\."` on `~/osa-t26-verify-build`:

- **40/42 passed** (193.46 s). Failures only:
  - `nanomq.http_server_test` — Timeout 60 s. Log: `conf_parse_ver2: Configure file
    [../../../nanomq/tests/nanomq_test.conf] or [/etc/nanomq.conf] not found or unreadable`,
    then `curl: (7) Failed to connect to localhost port 8081`, repeat until timeout.
  - `nanomq.rule_engine_test` — Timeout 60 s. Same `nanomq_test.conf` not-found error and
    `curl` connection refused on 127.0.0.1:8081.
- Confirmed these are out-of-tree config-path failures: the tests reference
  `../../../nanomq/tests/nanomq_test.conf` relative to the WSL build dir
  (`~/osa-t26-verify-build/nanomq/tests` → `~/nanomq/...` does not exist), so the broker
  never binds port 8081. Unrelated to the change; matches dev report.

## 6. Issue #2524 end-to-end reproducer

Scripts run verbatim from the evidence dir; each run starts the locally built broker with
`.github/scripts/nanomq-topic-alias.conf` on ports 18850–18852 (isolated, no conflict with
1883/1884).

| Broker | Script | Result |
|---|---|---|
| **Base** (`92777371`, `/home/elsa/osa-t26-verify-base-build/nanomq/nanomq`) | `repro_nanomq_inbound_topic_alias_persists.py` | `leaked_to_obs=True`, `c2_closed=False`, `c2_pkts=[(4, 0)]`, observer received `PUBLISH topic='repro/ta/<id>' pay=b'leaked'`; **`RESULT: REPRODUCED (conn1 Topic Alias mapping persisted to conn2 and routed message)`** (the `run_repro.sh` wrapper itself exits 0) |
| **Fixed** (`f933bf29`, `/home/elsa/osa-t26-verify-bin/nanomq/nanomq`) | `repro_nanomq_inbound_topic_alias_persists.py` | rc 0, `leaked_to_obs=False`, control same-conn alias delivered=True; **`RESULT: NOT REPRODUCED (stale Topic Alias did not route across connections)`** |
| **Fixed** | `repro_probe_disconnect.py` | rc 0; `[conn2] <-- PUBACK pid=3 rc=0x00` then `[conn2] <-- DISCONNECT rc=0x82  e0028200`; `arm: sp=1 c2_closed=True c2_pkts=[(4, 0), (14, 130)] leaked_to_obs=False`; **NOT REPRODUCED** |
| **Fixed** | `repro_probe_takeover.py` (conn1 kept open for takeover) | rc 0; `[conn2] <-- DISCONNECT rc=0x82  e0028200`; `arm: sp=1 c2_closed=True c2_pkts=[(4, 0), (14, 130)] leaked_to_obs=False`; **NOT REPRODUCED** |

Fixed-broker observations match the requirement: stale empty-topic alias 1 on the new
connection yields DISCONNECT reason `0x82` (`E0 02 82 00`, cmd 14 / body 130), connection
closed, and no PUBLISH delivered to the observer (`leaked_to_obs=False`). Note the known
pre-existing NanoNNG early `PUBACK 0x00` before the DISCONNECT 0x82 (unchanged by this fix,
documented in dev report).

## 7. Concurrent-edit observation (not caused by verifier)

At the start of the run the working tree was clean at `f933bf29`. After the HEAD builds
finished (03:32–03:34 local WSL time) and while the full ctest was running, a **separate
process/worker** began modifying the shared working tree:

- First edit mtime: `nng/include/nng/protocol/mqtt/nmq_mqtt.h` 03:37:43, followed by
  `nng/src/sp/protocol/mqtt/nmq_mqtt.c` 03:38:06, `nanomq/pub_handler.c` 03:38:31,
  `nanomq/apps/broker.c` 03:38:42, tests 03:39:01–03:39:26 (WSL local time, UTC+8).
- Current uncommitted diff (not mine): adds `nng_mqtt_set_conn_event_hooks(...)`,
  `nmq_topic_alias_fini()`, and a `conn_open`/`conn_close` hook in the `nng` submodule
  (apparent round-3 work addressing the cached-persistent-session residual noted in the dev
  report). HEAD is still `f933bf29`; nothing was committed.
- The verifier did **not** touch or revert these files. All builds/tests above were produced
  from the committed tree before those edits: HEAD build 03:32–03:34 and base binary built by
  ~03:37:10, before the first nng edit at 03:37:43. Base `git archive 92777371` is unaffected
  by the working tree. Consequently the results in §3–§6 describe commit `f933bf29` exactly.

## 8. Cleanup

- Verifier temp artifacts removed from WSL: `~/osa-t26-verify-build`,
  `~/osa-t26-verify-bin`, `~/osa-t26-verify-base`, `~/osa-t26-verify-base-build`,
  `~/verify-repro`, `/tmp/osa26-ph.out`, `~/osa-t26-verify-*.log`. Dev-owned `~/osa-t26-*`
  directories and evidence logs were left untouched.
- Ports 1883, 1884, 18850–18852 verified free after runs (`ss -ltnp`); no leftover
  `nanomq`/broker/reproducer processes from this verification.
- Only file written by verifier under the evidence directory: this `tests.md`.

## 9. Summary

- Clean tree at start, HEAD `f933bf29`, issue #2524 open/unassigned/no competing PR.
- Fresh build rc 0; focused 11/11 pass (incl. new `broker_topic_alias_test`, rewritten
  `pub_handler_test`, updated `auth_http_fail_closed_test`, `broker_order` 3/3, 4 NanoNNG
  mqtt tests); full NanoMQ ctest 40/42, the 2 timeouts confirmed as out-of-tree
  relative-config-path failures unrelated to the fix.
- Reproducer: base `REPRODUCED` (`leaked_to_obs=True`); fixed `NOT REPRODUCED` with
  DISCONNECT `0x82`, connection close, no delivery, for both the plain disconnect and
  takeover variants.
- **Verdict: PASS** for commit `f933bf29`. Caveat: the shared worktree has since received
  uncommitted round-3 edits from another worker; a fresh verification will be needed for any
  follow-up commit, and the tree should be re-checked clean before handoff.
