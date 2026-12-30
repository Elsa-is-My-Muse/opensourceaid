# osa-t26 Developer Report (rev 3) — nanomq/nanomq issue #2524 (MQTT 5 client Topic Alias mapping persists across Network Connections)

## Status

Round-2 review findings are fixed, built and tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake
3.22.1, Ninja 1.10.1), and committed locally on `osa/osa-t26`. Nothing was pushed, commented,
labelled, assigned, or opened upstream.

- **Repository:** `G:/test/work/upstream/nanomq` (base `master` `92777371eb78be07451189014017f304b3d6271f`).
- **Commits on `osa/osa-t26`:**
  1. `647dec2bc8c24e570aef499c2d1b21aac06dd548` — `* FIX [pub_handler] reset topic alias
     mapping per Network Connection` (round 1).
  2. `f933bf2920b63c012be483e493e57b04d509719c` — `* FIX [pub_handler] bind topic aliases to
     the network connection` (round 1 review fixes).
  3. **`43305b9504032ce67919c08583a0feaec36c72ba`** — `* FIX [pub_handler] own topic aliases
     for the connection lifetime` (round 2 review fixes; updates the `nng` submodule pointer).
- **Submodule `nng` (NanoNNG) commit:** **`7f20dcabc4a24ee35bf03ab084ef98069ae65903`**
  (`* NEW [mqtt] broker connection open/retire lifecycle hooks`), committed on local branch
  `osa/osa-t26-conn-hooks` in `G:/test/work/upstream/nanomq/nng` on top of `ff43a7b`. Upstreaming
  this needs a matching NanoNNG PR (or the maintainers may cherry-pick/land the hook first);
  the nanomq commit records the gitlink to it.
- Author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`; `Signed-off-by` on every
  commit per `CONTRIBUTING.md`; no AI attribution trailer (not required by upstream, per task).
- Other submodules unchanged: `extern/l8w8jwt` (2.5.0), `nanomq_cli/nftp-codec` (`e14f1811`).
- Working-tree line endings normalized to LF (local `core.autocrlf=false` in the repos only).

## Round-2 review findings and resolution (commit `43305b95` + NanoNNG `7f20dca`)

1. **HIGH — Persistent retirement left stale state that a reused address could expose.**
   - **Ownership established before dispatch:** NanoNNG now exposes
     `nng_mqtt_set_conn_event_hooks(open_cb, close_cb)` (`nng/.../nmq_mqtt.h`,
     `nmq_mqtt.c`). `nano_pipe_start()` calls the open callback for every accepted connection
     *after* admission and *before* `nni_aio_finish_sync()` hands CONNACK to the application
     (which rearms receive), so connection-scoped alias ownership exists before any packet from
     that connection can be dispatched to a broker worker. Rejected connections (`rv != 0` /
     not admitted) never fire open.
   - **Release on every retirement, including suppressed events:** the close callback is
     idempotent (`p->conn_open` guard) and is invoked from every `nano_pipe_close()` return path
     (normal close, direct/queued disconnect-event delivery, and — crucially — the persistent
     session cache branch that emits no disconnect event), and from `nano_pipe_fini()` for pipes
     that bypass `nano_pipe_close()`. A cached persistent session therefore drops its Network
     Connection alias state as soon as its TCP connection ends, while subscriptions/QoS state
     in `cached_sessions`/`db` are untouched. On resume, the new pipe's `conn_param` is a
     distinct object and gets its own fresh ownership key.
   - **Reject alias access without a current owner:** `handle_pub()` for
     `PROTO_MQTT_BROKER` requires an active ownership entry pinned via `alias_entry_acquire()`
     for the message's `work->cparam`; if the connection was never accepted, has retired, or
     ownership allocation failed, any PUBLISH carrying a TOPIC_ALIAS property is rejected with
     `PROTOCOL_ERROR` (fail closed). There is no lazy creation and no fallback to the shared
     pipe-id hash. (Lazy creation was removed, so a worker arriving after close cannot recreate
     an entry; the broker test verifies this.)
   - **Bridge scope:** non-broker (bridge) traffic keeps using `work->pid.id` in a disjoint
     low key namespace (`0x00000001..0x7FFFFFFF`); owned broker keys use the high namespace
     (`0x80000000..0xFFFFFFFF`), so the two can never collide.
   - **Free khash + mutex on destroy:** `nmq_topic_alias_fini()` frees all entries, both khash
     tables and the mutex; it is called at broker shutdown (`broker()` after
     `broker_release_workers`) and by the alias tests after `dbhash_destroy_alias_table()`.
2. **HIGH — Close could orphan a queue permanently / late worker could recreate.**
   - Ownership entries are now heap objects (`alias_conn_entry`) with a `refs` pin count and an
     `active` flag. Each alias insert/lookup calls `alias_entry_acquire()` (pins under the state
     mutex, only if `active`), performs the NanoNNG table operation, then
     `alias_entry_release()`. `nmq_topic_alias_connection_close()` removes the entry from the
     map and marks it inactive; if users are still pinned, deletion of the queue
     (`dbhash_del_atpair_queue(key)`) and release of the reserved key are deferred until the
     last pin is released in `alias_entry_reap()`. Therefore a concurrent close cannot delete a
     queue out from under an in-flight insert, and the queue/key is always reclaimed — never
     orphaned. A late PUBLISH after close finds no active map entry and is rejected
     (`PROTOCOL_ERROR`) instead of recreating state.
   - Deterministically covered by `check_retirement_during_publication()` in
     `broker_topic_alias_test.c`: a worker thread is paused inside wrapped
     `dbhash_insert_atpair`, the connection is closed (assert: no queue deletion yet), the same
     `conn_param` address is re-opened as a new connection, then the worker is released:
     handle_pub returns success on the pinned old key, the old queue is deleted exactly at
     release (`last_deleted_key == last_insert_key`), and the new owner does not see the alias
     the paused worker inserted (empty-topic reuse is rejected with DISCONNECT 0x82).
3. **MEDIUM — Key uniqueness was conditional.**
   - Owned keys are reserved in an `alias_key_set` khash for their entire lifetime, removed only
     in `alias_entry_reap()` after the table queue has been deleted. Allocation scans at most
     `size + 1` candidates from `ALIAS_KEY_OWNED_MIN` with wrap handling, skipping occupied keys,
     so a wrapped counter can never hand out a key that is still open, pinned, or pending
     cleanup. Any allocation failure (`nng_mtx_alloc`, khash allocation, entry allocation,
     `kh_put` failure) leaves the connection without ownership; `handle_pub()` then fails
     closed (`PROTOCOL_ERROR`) instead of falling back to a shared key.
4. **Test-coverage review points.**
   - `broker_topic_alias_test.c` now asserts exact DISCONNECT framing: header length 2
     (`E0 02`), body length 2 (`82 00`), not a truncated header or reason-only check.
   - Added deterministic coverage for reused ownership (close → reopen same `conn_param`
     address → old alias gone, new mapping works), rejected/unaccepted connection fail-closed,
     late retired PUBLISH rejected, and retirement during publication (above).
   - The unit harness comment no longer treats receive rearm as proof of transport closure;
     TCP closure is verified by the integration probe (`c2_closed=True`).
   - `pub_handler_test.c` and `auth_http_fail_closed_test.c` open ownership for their test
     `conn_param`s and call `nmq_topic_alias_init/fini` around the alias table lifecycle.

## Issue / policy verification

Checked read-only with `gh` on 2026-12-30 ~18:40Z and 19:06Z (UTC); no upstream actions taken:

- `gh api repos/nanomq/nanomq/issues/2524` → open, `assignees=[]`, `comments=0`, no labels,
  created/updated `2026-12-17T05:38:50Z`, author `gcf3711`.
- `gh api repos/nanomq/nanomq/issues/2524/timeline --paginate --jq length` → `0`.
- Open PRs (11): #2539, #2538 (for #2515), #2504, #2450, #2444, #2405, #2255, #2063, #1991,
  #1901, #484. Keyword PR search `topic alias OR alias OR pub_handler OR 2524` → #2538, #2450,
  #2255, #2444 only; none fixes #2524.
- Repo: MIT, default `master`, pushed `2026-12-30T13:46:30Z`, 69 open issues.
- `CONTRIBUTING.md`: PRs against `master`, tests expected, MIT, **Signed-off-by required**,
  commit format `* <type> [<scope>] <subject>`. No CLA, no AI clause, no assignment gate.

## Changed files

Round 3 (`43305b95` + nng `7f20dca`):
1. `nng/include/nng/protocol/mqtt/nmq_mqtt.h` — `nng_mqtt_conn_event_cb` and
   `nng_mqtt_set_conn_event_hooks()`.
2. `nng/src/sp/protocol/mqtt/nmq_mqtt.c` — hook storage, `conn_open` pipe flag,
   `nano_conn_opened()` before CONNACK delivery, `nano_conn_retired()` on cache close, normal
   close paths and `nano_pipe_fini()`.
3. `nanomq/include/pub_handler.h` — `nmq_topic_alias_fini()` declaration.
4. `nanomq/pub_handler.c` — ownership entry struct, reserved high-namespace key allocator,
   acquire/release pinning, deferred reap, `nmq_topic_alias_fini()`, fail-closed ownership
   check in `handle_pub()` (bridge low-namespace path preserved).
5. `nanomq/apps/broker.c` — registers the hooks at broker startup and calls
   `nmq_topic_alias_fini()` at shutdown; accepted CONNACK still calls
   `nmq_topic_alias_connection_open()` (idempotent rotation at broker layer; with NanoNNG hook it
   is a second rotation that discards any pre-CONNACK state).
6. `nanomq/tests/broker_topic_alias_test.c` — exact DISCONNECT assertions, fail-closed,
   reused-ownership, retirement-during-publication (wrapped alias table + pthread), late
   disconnect/late publish, fresh live connection cases.
7. `nanomq/tests/CMakeLists.txt` — adds `--wrap=dbhash_insert_atpair,--wrap=dbhash_del_atpair_queue`
   to `broker_topic_alias_test`.
8. `nanomq/tests/pub_handler_test.c`, `nanomq/tests/auth_http_fail_closed_test.c` — open
   ownership for test connections and call `nmq_topic_alias_fini()` at teardown.
9. `nng` (gitlink) — bumped to `7f20dcabc4a24ee35bf03ab084ef98069ae65903`.

Earlier commits `647dec2b` and `f933bf29` contain the empty-topic unknown-alias
`PROTOCOL_ERROR` / DISCONNECT 0x82 handling, the first per-connection isolation changes and the
broker/server_cb regression harness.

## Build and test results (round 3, commit `43305b95`)

Environment: WSL2 Ubuntu 22.04, `Linux 6.18.58.1-microsoft-standard-WSL2`,
`gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, `ninja 1.10.1`, Python 3.10.12.
Source `/mnt/g/test/work/upstream/nanomq`; build dirs on WSL ext4.

| Command | Result |
|---|---|
| `ninja -C ~/osa-t26-build -j8` | rc 0, 199 targets, **no warnings** (`logs/osa-t26-r3-build.log`) |
| `~/osa-t26-build/nanomq/tests/broker_topic_alias_test` | rc 0, `PASS broker topic alias ownership across connections` |
| `~/osa-t26-build/nanomq/tests/pub_handler_test` | rc 0 |
| `~/osa-t26-build/nanomq/tests/auth_http_fail_closed_test` | rc 0, `auth_http_fail_closed_test: passed` |
| `~/osa-t26-build/nanomq/tests/broker_recv_error_test` | rc 0 |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^(nanomq\.(pub_handler_test\|auth_http_fail_closed_test\|broker_topic_alias_test\|broker_recv_error_test\|broker_order_test\|broker_order_contract_test\|broker_order_backpressure_test)\|nng\.mqtt)"` | **11/11 passed** (7 NanoMQ + 4 NanoNNG; `logs/osa-t26-r3-ctest-focused.log`) |
| `ctest --test-dir ~/osa-t26-build --output-on-failure -j1 -R "^nanomq\."` | **40/42 passed** (`logs/osa-t26-r3-ctest-nanomq.log`). Only `nanomq.http_server_test` and `nanomq.rule_engine_test` time out because this out-of-tree build dir breaks their relative config/cert paths (`../../../nanomq/tests/nanomq_test.conf`, `../../../etc/certs/...` resolve under `~/` instead of the source tree); broker never binds port 8081. Unrelated to the change. |
| `ninja -C ~/osa-t26-build-bin -j8 nanomq` | rc 0 (`logs/osa-t26-r3-rebuild-bin.log`) |

Port cleanup from round 2: the leftover osa-t23 paho broker (`startbroker.py`, PID 5749, port
1883) and proxy (`mqttsas.py`, PID 5751, port 1884) were killed; ports verified free.

### End-to-end reproducer (issue #2524 script, round-3 broker with NanoNNG hooks)

- **Original reproducer (`logs/osa-t26-r3-repro-repro.log`):** `leaked_to_obs=False`,
  `RESULT: NOT REPRODUCED` (rc 0). Unfixed base `92777371` was captured in round 1:
  `REPRODUCED`, `leaked_to_obs=True`, rc 1 (`logs/osa-t26-repro-base.log`).
- **DISCONNECT/EOF probe (`repro_probe_disconnect.py`, `logs/osa-t26-r3-probe-repro.log`):**
  `[conn2] <-- PUBACK pid=3 rc=0x00` then `[conn2] <-- DISCONNECT rc=0x82  e0028200`;
  `arm: sp=1 c2_closed=True c2_pkts=[(4, 0), (14, 130)] leaked_to_obs=False`. This exercises the
  persistent-session cache path: conn1's Network Connection retires through the NanoNNG close
  hook (no disconnect event), conn2 opens a new ownership key, stale alias 1 is rejected.
- **Takeover probe keeping conn1 open (`repro_probe_takeover.py`,
  `logs/osa-t26-r3-takeover-repro.log`):** same — DISCONNECT `0x82`, connection closed,
  `leaked_to_obs=False`.

## Gaps / notes

- **Pre-existing early acknowledgment (NanoNNG, track separately):** QoS 1/2 PUBLISH packets
  are acknowledged in the NanoNNG transport receive path (`broker_tcp.c:716-746`,
  `nmq_mqtt.c:1228-1244`) before `handle_pub()` validates the topic alias, so a rejected client
  sees `PUBACK 0x00` followed by `DISCONNECT 0x82` and close. This is unchanged and out of
  scope; the broker unit test asserts the exact DISCONNECT frame and the integration probe
  asserts TCP closure.
- **NanoNNG submodule dependency:** commit `43305b95` points `nng` at local commit `7f20dca`,
  which is not upstream. A nanomq upstream PR for this design requires the hook commit to land
  in NanoNNG first (separate PR), or maintainers can replace it with an equivalent pipe
  lifecycle hook.
- **Alias value 0 / sanitizer detail:** `sanitize_out_pub_properties()`
  (`nng/src/supplemental/mqtt/mqtt_codec.c:4145-4149,4171-4174`) strips a `TOPIC_ALIAS`
  property with value 0 before `handle_pub()`; with an empty topic this reaches the
  missing-alias `PROTOCOL_ERROR` path. The `alias_val == 0` range check in `handle_pub()` is
  defensive only. An alias above `max_topic_alias` still returns `TOPIC_ALIAS_INVALID`
  (DISCONNECT `0x80` via `nano_dismsg_composer` default).
- **Hot path cost:** each broker v5 PUBLISH carrying TOPIC_ALIAS now takes the ownership mutex
  to pin/release its entry (one short critical section for acquire, one for release; the NanoNNG
  table operation runs outside the mutex). Empty-topic alias publishes and alias-establishing
  publishes only; publishes without TOPIC_ALIAS are unaffected.
- Only Linux/WSL GCC 11.4 Debug was exercised; no ASAN/TSAN, no Windows build, no upstream CI.
  The `http_server_test`/`rule_engine_test` failures are out-of-tree path assumptions in those
  tests, not regressions.

## Artifacts in this directory

- `dev-report.md` — this report.
- `issue-2524-body.md` — verbatim issue body captured at development time.
- `repro_nanomq_inbound_topic_alias_persists.py` — reproducer extracted verbatim from the issue.
- `repro_probe_disconnect.py`, `repro_probe_takeover.py` — variants that read past PUBACK to
  capture DISCONNECT/EOF, and keep conn1 open for the takeover case.
- `run_repro.sh` — starts a local broker and runs the reproducer.
- `logs/` — round-1/2/3 build and rebuild logs, reproducer/probe logs, and ctest logs
  (`osa-t26-r3-*` for the current round).
