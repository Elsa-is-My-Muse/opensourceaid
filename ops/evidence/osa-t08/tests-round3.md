# Round 3 independent testing/verification — osa-t08 (influxdata/telegraf issue #11258)

Date: 2026-12-30
Repository: `G:/test/work/upstream/telegraf`
Branch: `osa/osa-t08`
Commit under verification: `411f73c2e2501a2521e728737dfb9c1e09c5c68a`
Base: `d90e59a`

**Verdict: PASS**

## 1. Tree, HEAD, and issue re-check

- `git status --porcelain` -> empty (clean working tree).
- `git rev-parse HEAD` -> `411f73c2e2501a2521e728737dfb9c1e09c5c68a`; `git branch --show-current` -> `osa/osa-t08`.
- `git log --oneline -5` -> `411f73c` (HEAD), `a3eee35`, `993e852`, `d90e59a` (base).
- Scope check `git diff --name-only d90e59a..HEAD` -> 6 files, all under `plugins/inputs/mqtt_consumer/`:
  `README.md`, `mqtt_consumer.go`, `mqtt_consumer_test.go`, `mqtt_v5.go`, `mqtt_v5_transport.go`, `sample.conf`.
  `go.mod`/`go.sum` untouched. No tracked file edits were made by this verification.
- README embedded `@sample.conf` block equals `sample.conf` -> `sample block matches: True`.

Issue #11258 (`gh api repos/influxdata/telegraf/issues/11258`):
- `state: open`, `closed_at: null`, `locked: false`, `assignees: []`, `comments: 10`,
  labels `help wanted`, `feature request`, `area/mqtt`, `size/m`, `updated_at: 2026-02-05T07:48:14Z`.
- Timeline cross-reference/connected/referenced PR events -> 0 (no linked PR).
- Competing PR search: `"mqtt consumer user properties"` -> `[]`; `"user_properties"` -> only merged
  PR #12678 (`feat(outputs.mqtt): add support for MQTT 5 publish properties`); `"MQTT 5"` -> PR #20089
  (open, `outputs.mqtt` last will, unrelated) and #12678 (merged). No competing input-plugin PR.

## 2. Commands and results

Environment: Windows 11, Git Bash, Go 1.27.5, `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod`,
golangci-lint 2.15.0 at `G:/test/work/tools/bin/golangci-lint.exe`.

| Command | Result |
|---|---|
| `go test -short -count=1 ./plugins/inputs/mqtt_consumer/` | `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 8.036s` (exit 0) |
| `go test -short -count=3 ./plugins/inputs/mqtt_consumer/` | `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 22.278s` (exit 0) |
| `go vet ./plugins/inputs/mqtt_consumer/` | exit 0, no output |
| `gofmt -l plugins/inputs/mqtt_consumer/` | no output |
| `/g/test/work/tools/bin/golangci-lint.exe run ./plugins/inputs/mqtt_consumer/...` | `0 issues.` (exit 0) |

Extra independent stress (not required, read-only):
`go test -short -count=5 -run 'TestMQTTv5(CallbackIsolationAcrossRuns|StalledSubscribeWrite|WithheldSubackDeadline|RecoveryRequestGenerationIsolation|SilentBrokerTimeoutClassification|SubscriptionClassification|FailedStartupRetiresRunState|AsyncAckErrorCause|StopUnblocksStalledAckWrite)$' ./plugins/inputs/mqtt_consumer/`
-> `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 24.583s` (50/50 test executions passed).

## 3. Diff review `a3eee35..HEAD` vs round-2 findings

Diff stats: 4 files (`mqtt_consumer.go`, `mqtt_consumer_test.go`, `mqtt_v5.go`, `mqtt_v5_transport.go`), +1756/-168.

| Round-2 finding | Production change verified | Regression test verified (present & passing) |
|---|---|---|
| High: callback publishes into stopped/restarted input | `consumerRun` holds per-run ctx/cancel, accumulator/tracking channel, semaphore, messages map, client, handler. `beginCallback`/`endCallback` with `callbacksDone` channel; `fence()` sets stopped; `submit()` checks stopped atomically with `addError`/`AddTrackingMetricGroup` + messages insert; `onMessage` acquires `parserMutex` and re-checks cancellation then fenced submit. `Stop` fences+cancels before disconnect, retires messages, waits `deliveryDone` bounded by `stopDeliveryTimeout = 2s`; onDelivered looks up/removes its own run entry before releasing that run's semaphore. New run installed in `Start` before `connect`. | `TestMQTTv5CallbackIsolationAcrossRuns`: subtest 1 holds parser past Stop deadline, asserts bounded Stop (<3s), no metric, `run1.sem` retains slot, explicit `run1.callbacksDone` and `cm.Done()` completion, metrics 0, sem empty after release; subtest 2 restarts while old parser blocked, asserts old callback cannot submit, new message waits on shared parser lock, exactly 1 metric (seq=2) after release, `run1.sem` empty, `run2.sem` and `plugin.messages` length 1, bounded Stop of run 2. Uses QoS-0 second publish / MaxUndeliveredMessages=1. |
| High: stalled transport write beats connect/shutdown deadlines | New `mqtt_v5_transport.go`: `trackedConn` (sync.Locker + `interrupt()` via deadline+close) wraps every dialed conn; `v5Attempt.watchCancellation` interrupts after `v5InterruptGrace = 100ms`; `OnConnectionUp` short (records manager/conn, `signalConnected`), subscription runs in `connectAttempt` goroutine under `waitCtx`/parent/cm.Done selects with `waitChannel(..., v5SubscribeDrainTimeout)`; on timeout/abort `att.abort()` interrupts transport and `closeAttempt(att, joinOnError)` optionally joins old manager; `v5CloseTimeout` + interrupts unblock Paho's ack-tracker-lock-held PUBACK/DISCONNECT writes. | `TestMQTTv5StalledSubscribeWrite` (48 x ~60KB topics, 4KB write buffer, keepalive 0, server stalls after CONNACK: bounded `Start` <3s, `context.DeadlineExceeded`, retriable `StartupError`, bounded `Stop`); `TestMQTTv5WithheldSubackDeadline` (keepalive 0, writable socket, withheld SUBACK: deadline + retriable, bounded Stop); `TestMQTTv5StopUnblocksStalledAckWrite` (`notifyPubackConn` blocks PUBACK write on `net.Pipe`, Stop <3s). |
| Medium: recovery request from one generation can disconnect next | `v5Generation.recoverCh` per generation; `RecoverSession(msg)` calls `msg.requestRecovery()` on the originating generation; `reconnectLoop` selects on `conn.gen.recoverCh` of the current attempt only; `v5Message.requestRecovery` targets its own `gen`; `deactivate` closes generation `done`. | `TestMQTTv5RecoveryRequestGenerationIsolation`: persistent session, reject message 2 queued before withheld SUBACK on attempt 2, assert signal queued on `gen2.recoverCh`; release attempt 2 failure -> attempt 3 connects and stays up for 400ms, `IsConnected()`, message 3 delivered (no disconnect from stale signal). |
| Medium: previous refusal masks later timeout | `waitError` includes `context.DeadlineExceeded` when wait expired, joining previously collected refusal errors; completed refusals still return joined plain errors early (non-retriable). | `TestMQTTv5SilentBrokerTimeoutClassification`: subtest 1 refusal broker A + silent broker B with 300ms connect timeout -> error contains `server denied connect` AND `context.DeadlineExceeded`, retriable `StartupError`; subtest 2 two completed refusals (bad credentials, not authorized) -> no deadline, no `StartupError`. |
| Medium: subscription permanence depends on SUBACK existence | `evaluateSuback` validates one granted reason per requested filter, length match, valid granted codes 0-2; `subscriptionReasonPermanent` (0x87, 0x8F, 0x9E, 0xA1, 0xA2); `ErrInvalidArguments` -> permanent local failure; recoverable codes (0x97, 0x80, 0x83, 0x91, short/missing SUBACK) stay retriable; errors include filter names and hex/name reason; `classifyConnectError` and reconnect loop keep permanent failures non-retriable (wait for shutdown) and report retriable ones. | `TestMQTTv5SubscriptionClassification`: (1) CONNACK `WildcardSubAvailable=0` with `sensors/#` -> non-retriable error containing "subscription configuration rejected", filter and "wildcard", no SUBSCRIBE sent; (2) 0x97 temporary quota on attempt 2 -> reported "quota exceeded" with filter, attempt 3 succeeds and delivers; (3) partial SUBACK (1 reason for 2 filters) -> error lists both filters, retriable; (4) partial 0x87 -> filter `"b/#"`, `0x87`, "not authorized", non-retriable. |
| Medium: failed startup retains old message groups | `consumerRun.messages` per run; `submit` inserts into run map; `Stop` (called on `Start` failure and normal stop) fences, retires/clears run's messages; `onDelivered` removes from and releases only the owning run's map/semaphore; foreign/late track IDs ignored; delayed completions cannot release another run's slot. | `TestMQTTv5FailedStartupRetiresRunState`: two failed starts (withheld SUBACK) each deliver a pre-SUBACK message; after each failure run message count 0 and `plugin.messages` empty; third start succeeds, run3 has 1 message/slot; accepting old metrics does not release run3 slot; current message accepted -> PUBACK on attempt 3, slot released. |
| Low: natural connection loss leaves attempt context attached | `OnConnectionDown` deactivates generation, clears connection, calls `att.cancel()` and reports cause; `reconnectLoop` also cancels/deactivates on `cm.Done()`/`ctx.Done()`; `watchCancellation` interrupts transport shortly after cancel; `connectAttempt` cancellation paths call `att.abort()`. | Exercised indirectly by reconnect tests (e.g. `TestMQTTv5RecoveryRequestGenerationIsolation`, `TestMQTTv5LocalBrokerReconnect`, existing saturated connection-loss tests) plus full suite; no stuck context observed (bounded Stops). |
| Low: async ack failure cause lost | `v5Session` wrapper implements `Ack`, calls `State.Ack`, and on error reports `session failed acknowledging publish <id>: <err>` via `att.recordCause`; `OnClientError`/`OnServerDisconnect` record causes; `reportConnectionDown` takes first cause within `v5CauseTimeout = 200ms` once, falling back to generic `connection to MQTT broker lost`; single report per down event. | `TestMQTTv5AsyncAckErrorCause`: `failOnPubackConn` injects PUBACK write error; asserts exactly one `connection lost` error containing `session failed acknowledging publish 1` and `injected PUBACK write failure` (no generic duplicate). |
| v3 preserved | `connect()` selects v5 only when `Protocol == "5"`; else copies v3 `m.opts` with run-bound OnConnect/ConnectionLost handlers, `AddRoute(topic, run.handler)`, same subscribe/startup-error semantics via `subscribeRun`/`reportRunError`; explicit 3.1.1 protocol level selection unchanged; existing v3 tests untouched and passing. | Existing v3 tests (`TestLifecycleSanity`, `TestTopicTag`, omit/content-encoding, route/subscribe/session tests, `TestProtocolVersionSelection`, etc.) pass in `-short` runs; integration tests skipped by `-short` as before. |

Observed notes (non-blocking):
- `TestMQTTv5RecoveryRequestGenerationIsolation` reads `len(gen2.recoverCh)` directly, which would be a data race if `-race` were run; the race detector is not runnable on this machine (local C compiler lacks 64-bit support), so this matches the existing limitation and does not affect normal test runs.
- Remaining verification gaps unchanged from dev report: no real-broker/Docker integration, no live TLS/WebSocket/auth tests, no race detector, no full-repo/markdownlint runs. In-process scripted broker/pipes cover the failure sequences.

## 4. Restrictions check

- No tracked repository files were modified (`git status --porcelain` empty before and after).
- No commit, push, PR, or upstream comment/action was made.
- Only file written by this verification: `G:/test/opensourceaid/ops/evidence/osa-t08/tests-round3.md`.
