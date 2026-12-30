# osa-t26 Developer Report — nanomq/nanomq issue #2524 (MQTT 5 client Topic Alias mapping persists across Network Connections)

## Status

Fix implemented, built and tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1, Ninja 1.10.1),
and committed locally on `osa/osa-t26`. Nothing was pushed, commented, labelled, assigned, or
opened upstream.

- **Repository:** `G:/test/work/upstream/nanomq` (cloned with `git clone --recursive` from
  `https://github.com/nanomq/nanomq.git`, default branch `master`).
- **Branch:** `osa/osa-t26` created from `master` at `92777371eb78be07451189014017f304b3d6271f`
  (`* MDF [nng] move submodule head for CI`).
- **Commit:** `647dec2bc8c24e570aef499c2d1b21aac06dd548` (single commit, working tree clean,
  submodule `nng` unchanged at `ff43a7b641634b3086d4c698bd819a530901bb76`).
- Author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`; `Signed-off-by` trailer per
  `CONTRIBUTING.md`; no AI attribution trailer (not required by upstream, per task).
- Submodules present: `nng` (NanoNNG `ff43a7b`, 0.25.7-106), `extern/l8w8jwt` (2.5.0),
  `nanomq_cli/nftp-codec` (`e14f1811`); the recursive clone also pulled NanoNNG's own nested
  submodules (including msquic), which are not built by this configuration.
- Working-tree line endings were normalized to LF (local `core.autocrlf=false` in the repo and
  the `nng` submodule only; no tracked file content changed outside the commit).

## Issue / policy verification

Checked read-only with `gh` on 2026-12-30 ~18:40Z and again at 2026-12-30T19:06Z (UTC):

- `gh api repos/nanomq/nanomq/issues/2524 --jq '{state,assignees,comments,...}'` →
  `{"state":"open","assignees":[],"comments":0,"labels":[],"created_at":"2026-12-17T05:38:50Z","updated_at":"2026-12-17T05:38:50Z","user":"gcf3711","title":"MQTT 5: Client-to-Server Topic Alias mapping carries forward across Network Connections ([MQTT-3.3.2-7], [MQTT-4.13.1-1])"}`.
- `gh api repos/nanomq/nanomq/issues/2524/timeline --paginate --jq length` → `0` (no assignment,
  cross-reference or claim).
- `gh pr list -R nanomq/nanomq --state open --limit 100` → 11 open PRs: #2539 (overlapping
  deliveries), #2538 (for #2515), #2504 (docs), #2450 (log trace), #2444 (retain SQLite),
  #2405 (sanitizer flags), #2255 (bridge exclusion), #2063 (NanoNNG Raft config), #1991
  (nanort), #1901 (ACL docs), #484 (nng msg alloc).
- `gh api -X GET search/issues -f q="repo:nanomq/nanomq is:pr is:open topic alias OR alias OR pub_handler OR 2524"` →
  `#2538`, `#2450`, `#2255`, `#2444` only — none addresses #2524.
- Repo metadata: MIT, default branch `master`, pushed `2026-12-30T13:46:30Z`, 69 open issues.
- `CONTRIBUTING.md`: PRs against `master`, tests expected (`cmake .. -DDEBUG=ON -DASAN=ON -DNANOMQ_TESTS=ON`, `ctest`),
  MIT license for contributions, **Signed-off-by required on every commit** (`git commit -s`),
  commit format `* <type> [<scope>] <subject>`. No CLA, no DCO beyond sign-off, no AI-assistance
  clause, no assignment gate. `CodeGuidance.md` reviewed (no additional restriction).
- Nothing in policy blocks an external/AI-assisted patch; the human submitter must still own the
  `Signed-off-by` and any upstream PR.

Upstream write actions taken: **none** (no comments, no push, no PR, no labels/assignment).

## Root cause

1. In NanoNNG, `nano_pipe_start()` (`nng/src/sp/protocol/mqtt/nmq_mqtt.c:729-730`) replaces the
   NNG pipe id with `nanomq_siphash_32(clientid)` via `nni_pipe_set_pid()` and copies it into
   `nano_pipe.id`. `work->pid` is that id (`nanomq/apps/broker.c:377`). So reconnects of the same
   client id — exactly what a persistent session does — reuse the same `work->pid.id`.
2. `handle_pub()` (`nanomq/pub_handler.c:1673-1717`) stores client-to-server Topic Alias mappings
   in the global NanoNNG `dbhash` alias table keyed by `work->pid.id`
   (`dbhash_insert_atpair(work->pid.id, alias_val, topic)`), and resolves empty-topic PUBLISH
   packets with `dbhash_find_atpair(work->pid.id, alias_val)`.
3. The only cleanup, `dbhash_del_atpair_queue(work->pid.id)` in the `CMD_DISCONNECT_EV` branch
   (`nanomq/apps/broker.c:617`), is not reached for a persistent session that disconnects cleanly:
   in NanoNNG `nano_pipe_fini()` (`nmq_mqtt.c:925-947`) a pipe with `clean_start == 0` is cached
   in `s->cached_sessions` and its `p->event` is cleared, so no disconnect event (and no alias
   deletion) is emitted. The alias mapping therefore survived on the shared pipe id into the next
   Network Connection and was resolved/routed instead of raising a Protocol Error.
4. On a lookup miss for an empty-topic PUBLISH, `handle_pub()` returned `TOPIC_ALIAS_INVALID`
   (`0x94`), which `nano_dismsg_composer()` maps to DISCONNECT `0x80` (Unspecified error). MQTT 5
   §3.3.4 requires a Protocol Error, i.e. DISCONNECT `0x82`.

## Changes (commit `647dec2b`)

1. `nanomq/apps/broker.c:577-587` — in `server_cb()` `CMD_CONNACK` handling for
   `PROTO_MQTT_BROKER`, when the connection is accepted (`reason_code == 0`), call
   `dbhash_del_atpair_queue(work->pid.id)` before sending CONNACK. Every new Network Connection
   for that client id (fresh session or persistent-session resume/takeover) therefore starts with
   no Topic Alias mappings `[MQTT-3.3.2-7]`. Rejected connections (auth failure) do not clear an
   existing client's mappings.
2. `nanomq/pub_handler.c:1706-1719` — an empty-topic MQTT 5 PUBLISH whose Topic Alias is not
   mapped on the current connection now logs the alias and returns `PROTOCOL_ERROR` (broker
   `CLOSE` state sends DISCONNECT `0x82` and closes the pipe) instead of `TOPIC_ALIAS_INVALID`.
   Alias value 0 / greater than `max_topic_alias` still returns `TOPIC_ALIAS_INVALID` (unchanged).
3. `nanomq/tests/pub_handler_test.c:278-363,521` — new regression test
   `test_pub_v5_topic_alias_per_connection`: connection 1 establishes alias 1 and reuses it with
   an empty topic (success); the alias queue is cleared as on a new CONNACK
   (`dbhash_del_atpair_queue(work->pid.id)`); connection 2's empty-topic PUBLISH with alias 1 now
   returns `PROTOCOL_ERROR`; connection 2 re-establishes alias 1 with a different topic and the
   alias resolves to the new topic, not connection 1's.
4. `nanomq/tests/auth_http_fail_closed_test.c:255-266` — expected result for an empty-topic
   PUBLISH with an in-range but unestablished alias updated from `TOPIC_ALIAS_INVALID` to
   `PROTOCOL_ERROR`; only alias 5 (> `max_topic_alias = 4`) keeps `TOPIC_ALIAS_INVALID`.

## Build and test results

Environment: WSL2 Ubuntu 22.04, `Linux 6.18.58.1-microsoft-standard-WSL2`,
`gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, `ninja 1.10.1`, Python 3.10.12.
Source tree `/mnt/g/test/work/upstream/nanomq`; build dirs on the WSL ext4 filesystem.

| Command | Result |
|---|---|
| `cmake -S /mnt/g/test/work/upstream/nanomq -B ~/osa-t26-build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DNANOMQ_TESTS=ON` | rc 0 (log `logs/osa-t26-configure.log`) |
| `ninja -C ~/osa-t26-build -j8` | rc 0, 645 targets, no warnings (log `logs/osa-t26-build.log`) |
| `ninja -C ~/osa-t26-build -j8` after fix | rc 0, 43 targets, no warnings in rebuild (`logs/osa-t26-rebuild.log`) |
| `cmake ... -B ~/osa-t26-build-bin` (no tests; executable target `nanomq`) + `ninja -C ~/osa-t26-build-bin -j8 nanomq` | rc 0 (`logs/osa-t26-rebuild-bin.log`) |
| `~/osa-t26-build/nanomq/tests/pub_handler_test` | rc 0, pass (new test included) |
| `~/osa-t26-build/nanomq/tests/auth_http_fail_closed_test` | rc 0, `auth_http_fail_closed_test: passed` |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^(nanomq\.(pub_handler_test\|auth_http_fail_closed_test\|broker_recv_error_test\|properties_test\|sub_handler_test\|unsub_handler_test\|hashmap_test\|acl_deny_action_test\|broker_test\|broker_disconnect_lifetime_test\|broker_dup_test\|broker_auth_anon_test\|connect_limit_test)\|nng\.mqtt)"` | **15/15 nanomq tests passed**; 2 nng tests (`nng.mqtt_broker_tcp`, `nng.mqttv5_broker_tcp`) failed before touching our code because TCP port 1883 is already bound by a leftover `python3 startbroker.py -c localhost_testing.conf` (PID 5749, started 02:12 by the earlier osa-t23 paho testing setup); `nng_listener_start` → `Address in use` (`logs/osa-t26-ctest-focused.log`) |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^nanomq\.broker_order"` | **3/3 passed** (`broker_order_test`, `broker_order_contract_test`, `broker_order_backpressure_test`; `logs/osa-t26-ctest-order.log`) |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^nanomq\."` | **38/41 passed** (`logs/osa-t26-ctest-nanomq.log`). Failures are environment/port conflicts, not code regressions: `nanomq.http_server_test` and `nanomq.rule_engine_test` time out because `broker nng_listen: Address in use` (port 1883 occupied by the same leftover PID 5749) and never reach the broker; `nanomq.mqtt_api_test` fails `pipe_get()` at `tcp://127.0.0.1:1883` for the same reason. The leftover paho broker was left untouched (started by osa-t23). |

### End-to-end reproducer (issue #2524 script)

Reproducer extracted verbatim from the issue body:
`repro_nanomq_inbound_topic_alias_persists.py` (in this directory); helper `run_repro.sh` starts a
local broker with `.github/scripts/nanomq-topic-alias.conf` on an ephemeral port (18833–18843) and
runs it. Base broker = `~/osa-t26-build-bin/nanomq/nanomq` built from unmodified `master`
(`92777371`) before the fix; fixed broker = same build after the commit.

- **Unfixed base (`logs/osa-t26-repro-base.log`):** `repro rc=1`,
  `arm (conn2 stale alias=1): sp=1 c2_closed=False c2_pkts=[(4, 0)] leaked_to_obs=True`,
  `RESULT: REPRODUCED (conn1 Topic Alias mapping persisted to conn2 and routed message)` —
  identical to the issue's trace.
- **Fixed, original reproducer 3× (`logs/osa-t26-fixed-run{1,2,3}-repro.log`):** all three
  `repro rc=0`, `leaked_to_obs=False`, `RESULT: NOT REPRODUCED (stale Topic Alias did not route
  across connections)`. The script stops at the PUBACK (see limitation below).
- **Fixed, probe variant reading until DISCONNECT/EOF (`repro_probe_disconnect.py`,
  `logs/osa-t26-probe-fixed-repro.log`):**
  `[conn2] <-- PUBACK pid=3 rc=0x00` then `[conn2] <-- DISCONNECT rc=0x82  e0028200`;
  `arm: sp=1 c2_closed=True c2_pkts=[(4, 0), (14, 130)] leaked_to_obs=False`. Broker log shows
  `pub_handler.c:1714 handle_pub: Topic Alias 1 is not established on this connection` and
  `tcptran_pipe_recv_cb: recv_error rv: 139` (connection closed).
- **Fixed, takeover variant where conn1 stays connected while conn2 connects with the same client
  id (`repro_probe_takeover.py`, `logs/osa-t26-probe-takeover-repro.log`):** same result —
  DISCONNECT `0x82`, connection closed, `leaked_to_obs=False`.

## Gaps / notes

- **PUBACK ordering is a pre-existing NanoNNG transport behaviour, not changed here.** QoS 1/2
  PUBLISH packets are acknowledged in the NanoNNG transport receive path
  (`nng/src/sp/transport/mqtt/broker_tcp.c:716-746` constructs the PUBACK and
  `nng/src/sp/protocol/mqtt/nmq_mqtt.c:1228-1240` sends `ack_msg` when delivering the message to
  the application), i.e. before `handle_pub()` validates the topic alias. The rejected connection
  therefore receives `PUBACK 0x00` followed by `DISCONNECT 0x82` and close. Suppressing the
  PUBACK for rejected publishes would require a NanoNNG submodule change and would affect every
  QoS 1 validation error (malformed topic, ACL deny, etc.); it is out of scope for this
  nanomq-repo-only fix and should be a separate NanoNNG issue/PR.
- Because the fix lives in the nanomq broker layer, the alias table remains keyed by the hashed
  client id. Two residual edge cases follow: (a) if an old pipe's `CMD_DISCONNECT_EV` (emitted
  only when the session is not resumed) is processed after the new connection's CONNACK and after
  the new connection has already stored a mapping, the existing `dbhash_del_atpair_queue` at
  `broker.c:617` could clear the new connection's mapping; (b) the reset happens when CONNACK is
  processed by a broker worker, which is before the new client can legally send PUBLISH (it must
  wait for CONNACK), but a pipelining/buggy client sending PUBLISH immediately after CONNECT on a
  second worker could race. A fully connection-scoped table would need a per-connection id in
  NanoNNG (`conn_param`/`nano_pipe`); that is a larger submodule change.
- The alias value `0` / `> max_topic_alias` path was left unchanged (`TOPIC_ALIAS_INVALID` →
  DISCONNECT `0x80` via `nano_dismsg_composer` default); the issue only concerns the
  cross-connection mapping and the empty-topic unknown-alias case, which now yields `0x82`.
- Only the Linux/WSL GCC 11.4 Debug build was exercised; no ASAN/TSAN run, no Windows build, no
  upstream CI. The `nng` submodule and its nested submodules were not modified.
- The 3 failing `nanomq.*` ctests and 2 failing `nng.mqtt*` ctests listed above all fail due to
  TCP port 1883 being occupied by the leftover `python3 startbroker.py -c localhost_testing.conf`
  from the earlier osa-t23 task (PID 5749). They were not re-run after freeing the port to avoid
  interfering with another task's broker; the two changed/related unit tests and all 15 focused
  nanomq tests including `broker_test`, `broker_dup_test`, `broker_disconnect_lifetime_test`,
  `properties_test` and the three `broker_order` tests pass.

## Artifacts in this directory

- `dev-report.md` — this report.
- `issue-2524-body.md` — verbatim issue body captured at development time.
- `repro_nanomq_inbound_topic_alias_persists.py` — reproducer extracted verbatim from the issue.
- `repro_probe_disconnect.py`, `repro_probe_takeover.py` — variants that read past PUBACK to
  capture DISCONNECT/EOF, and keep conn1 open for the takeover case.
- `run_repro.sh` — starts a local broker and runs the reproducer.
- `logs/` — configure/build/rebuild logs, base/fixed/probe reproducer logs, and the three ctest
  logs.
