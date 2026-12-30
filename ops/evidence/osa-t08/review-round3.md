# Round 3 independent review of osa-t08

**Verdict — REQUEST CHANGES**

Reviewed `411f73c2e2501a2521e728737dfb9c1e09c5c68a` on `osa/osa-t08` against its parent `a3eee3547c098cbbbf25f93083385ab1f5c80953` and base `d90e59ab2b900efaecc496a803a6428366130238`. The incremental change touches four files and the full change touches six, all under `plugins/inputs/mqtt_consumer/`. Plugin line numbers below refer to the reviewed commit. Dependency references use the local sources pinned by `go.mod:88-89,124`.

The MQTT 5 property mapping works as documented in the inspected paths. Two failures can still halt startup or recovery. The passing short tests use an in-memory accumulator and exercise stalled writes over TCP or a pipe, leaving the production metric channel, proxied TLS handshake and WebSocket cancellation paths uncovered.

## Findings

### High — A full metric channel can deadlock startup and Stop

`mqtt_consumer.go:160-180,325-327,348-377,637-649` · `agent/accumulator.go:79-83,140-146` · `agent/agent.go:164-188,350-353,776`

Telegraf starts the output and processor loops only after the service inputs finish starting. With no processors or aggregators, the destination channel holds 100 metrics. A resumed broker can send **one** queued PUBLISH containing 101 valid Influx lines before SUBACK, then withhold SUBACK. The callback takes both `r.mu` and `r.messagesMu` and blocks sending metric 101 inside `AddTrackingMetricGroup`. The connection deadline expires, Start calls Stop, and `run.fence()` waits indefinitely for `r.mu`. Start cannot return to let the agent drain the channel. The Stop timer has not started. Even moving the fence off that lock leaves `retireMessages` waiting for the second lock.

Keep pre-readiness data out of the blocking accumulator during initial startup, with bounded buffering and cancellation that leaves failed persistent deliveries eligible for redelivery. Keep lifecycle and map locks free of blocking accumulator calls while preserving completion ordering and safe shutdown. A detached sender could outlive the agent's channel close at `agent/agent.go:430-433`. Cover a withheld SUBACK and a multi-metric group exceeding the undrained channel capacity, with an independent timeout around Start. The existing failed-start test at `mqtt_consumer_test.go:3861-3935` appends a single metric per attempt to a slice.

### High — A proxied TLS handshake can permanently stop reconnects

`mqtt_v5_transport.go:83-103` · `mqtt_v5.go:655-674,766-771,855-868,919` · `plugins/common/tls/client.go:35-51,99-101`

With `all_proxy` set, the TCP dial observes the context, then `tlsConn.Handshake()` uses a background context. The attempt only tracks the connection after that call returns. If the proxy establishes a tunnel and the peer stalls during TLS, cancellation has no handle on that socket. Initial failure can leave a manager and socket behind. During reconnect, `closeAttempt(..., true)` waits for that manager until the entire input shuts down, preventing further attempts. The same branch also omits the hostname inference provided by `tls.Dialer`. Ordinary verified TLS with no explicit `tls_server_name` fails before contacting the TLS peer.

Use a per-dial TLS configuration with the broker hostname when no override is set, and use `HandshakeContext(ctx)` with cleanup on failure. Cover verified proxy TLS with an implicit hostname and a second handshake that stalls, then verify manager exit and a subsequent connection attempt. See local Go `crypto/tls/conn.go:1498-1507` and `crypto/tls/handshake_client.go:44-48,251-262`.

### Medium — WebSocket interruption races a packet write

`mqtt_v5_transport.go:33-55,144-166` · `mqtt_v5.go:475-481,533-540`

The new packet lock serializes Paho writes, but the cancellation watcher calls the wrapper's `SetDeadline` concurrently with a possible `WriteMessage` or `NextReader`. Gorilla lists the deadline setters among methods requiring single-writer or single-reader ownership (`websocket/doc.go:124-134`). In particular, `SetWriteDeadline` assigns `c.writeDeadline` while the frame writer reads it (`websocket/conn.go:630,796-798`). The problem occurs precisely when cancellation overlaps active I/O.

Use Gorilla's concurrency-safe Close for interruption or apply deadlines directly to the underlying network connection. Taking the packet lock to interrupt a stalled writer would defeat cancellation. Exercise cancellation during an active WebSocket write under the race detector when available.

### Medium — A timed-out subscription can run against the following connection

`mqtt_v5.go:780-816,833-841,855-869,954-979` · `mqtt_consumer.go:389-392,453-464`

The subscription goroutine captures the run. It looks up the current attempt later through `c.conn`. On timeout, `waitChannel` silently gives up after one second. Joining AutoPaho's manager does not join this separately launched goroutine. For example, pause a reconnect's subscription before `SubscribeMultiple` during logging or filter preparation, let the attempt expire and the next one connect, then resume the old callback. It can now send an extra SUBSCRIBE through the new manager with the new context. Its result goes to an abandoned channel and the broker can replay retained messages.

Bind subscription to the originating attempt and its cancellation context. Ensure a timed-out worker cannot access a replacement session before allowing reuse. Check that delaying an old subscription past the drain timeout produces exactly one SUBSCRIBE on the next connection.

### Medium — An oversized filter can be silently changed on the wire

`mqtt_consumer.go:230-250,411-413,453-463` · `mqtt_v5.go:968-985,1121-1147` · Paho `packets/subscribe.go:132-139` and `packets/packets.go:482-488`

The v5 path registers the configured string verbatim, but Paho's encoder truncates strings to 65,535 bytes. With a 65,536-byte ASCII filter, the broker can grant the shortened filter and Start succeeds. A publish matching that wire filter fails local matching and is discarded, including manual acknowledgment in a persistent session. Reject oversized filters before dialing. Also reject empty filters and an empty subscription list locally so configuration errors cannot become repeated transport failures. Cover byte-length boundaries, including multibyte text.

### Medium — Two new lifecycle assertions depend on scheduling

`mqtt_consumer_test.go:3485-3500,3584-3588,3873-3879,3920-3926` · `testutil/accumulator.go:193-216,227-243`

The restarted-run test reads `len(plugin.messages)` without `messagesMu`. The accumulator increments its count and unlocks before `submit` inserts the map entry at `mqtt_consumer.go:176-179`. Observing the count or retrieving metrics does not synchronize that later insertion. Use the existing locked `runMessageCount(run2)` helper.

The failed-start test reuses a test accumulator whose `WithTracking` replaces its delivery channel. Both old completions therefore target the newest channel, of capacity one. If the current listener has not drained the first, the second synchronous Accept can panic with `channel is full`. The sleep follows both sends. Give each run a distinct tracking accumulator as production does (`agent/accumulator.go:122-127`), and exercise foreign IDs separately with synchronized consumption. Contrary to the note in `tests-round3.md`, reading `len(gen2.recoverCh)` at line 3656 is safe for a channel. The unsynchronized map read is the race.

## Disposition of the eight round-2 findings

| # | Result | Static evidence |
|---|---|---|
| 1 | Partial | Run-bound handlers, slot ownership and the post-parse fence fix the delayed parser case (`mqtt_consumer.go:110-166,493-532,554-566,637-649`). Only tests wait on `callbacksDone`. Stop can return with a parser still running, and the next run shares its mutex. The blocking submission above defeats bounded Stop. |
| 2 | Partial | `OnConnectionUp` is short, tracked TCP writes can be interrupted, and recovery waits for manager shutdown (`mqtt_v5.go:676-683,855-869,896-899`). The proxy handshake, WebSocket race and detached subscription remain. |
| 3 | Fixed | Each generation owns its recovery channel. The reconnect loop reads only the current generation's channel (`mqtt_v5.go:178-210,896-899,1051-1059`). The failed resubscription sequence is covered at `mqtt_consumer_test.go:3590-3670`. |
| 4 | Fixed for the reported cases | `waitError` joins an expired deadline with earlier refusals, while a completed set of refusals cancels early (`mqtt_v5.go:693-704,819-830`, `mqtt_consumer_test.go:3672-3727`). |
| 5 | Fixed for the reported cases | Sorted filters, reason counts, 0x87 denial, transient 0x97, local wildcard rejection and filter diagnostics are covered (`mqtt_v5.go:227-310,975-999`, `mqtt_consumer_test.go:3729-3859`). As a further check, reject grants above the requested QoS and retain available reason codes on count mismatch. The current early return reports only counts and filter names. |
| 6 | Fixed when cleanup completes | Each Start allocates a fresh map and delivery channel. Stop clears the old map, and unknown IDs release no slot (`mqtt_consumer.go:110-122,308-326,369-371,493-508`). The startup deadlock and test caveat above still apply. |
| 7 | Fixed | Natural loss cancels the attempt directly, including before the reconnect loop reads the connection (`mqtt_v5.go:684-691,889-893`). Coverage is indirect. |
| 8 | Fixed for the reported case | The session records the acknowledgment failure before Paho's competing teardown callbacks. One down reporter consumes the first cause (`mqtt_v5.go:369-381,499-518,684-689,719-724,845-853`). The injected PUBACK test checks the cause and a single report at `mqtt_consumer_test.go:4000-4064`. |

## Compatibility and verification limits

The allowlist, duplicate-key handling, multi-metric tagging and topic-parsing precedence agree with the sample and tests (`mqtt_consumer.go:610-635`, `mqtt_consumer_test.go:1871-1922,3055-3161`). The v3 factory, default fallback, explicit level 4, subscription error reporting and persistent acknowledgment policy are preserved (`mqtt_consumer.go:399-425,439-467,675-739`). Shared shutdown now fences callbacks earlier, so pending v3 work can be skipped and nonpersistent Paho still auto-acknowledges on callback return (`paho.mqtt.golang/router.go:228-234`). The blocking accumulator lock affects both protocols.

`dev-report.md` and `tests-round3.md` report passing short package tests, stress runs, vet, formatting, package lint and sample synchronization. Race detection, a real broker, live TLS/WebSocket/authentication and repository-wide checks remain unverified. The findings above come from static inspection.

**No repository files were changed. No builds, tests or probes were run. No test or probe programs were written, generated or compiled. No upstream contact, push, commit or PR occurred.** The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review-round3.md`.
