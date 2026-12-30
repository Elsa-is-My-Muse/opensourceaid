# Round 4 independent review of osa-t08

**Verdict — REQUEST CHANGES**

Reviewed `4e2042e20ada939b500c8541b957d1295716c424` on `osa/osa-t08` against parent `411f73c2e2501a2521e728737dfb9c1e09c5c68a` and base `d90e59ab2b900efaecc496a803a6428366130238`. The incremental diff touches four files and the full diff touches six, all under `plugins/inputs/mqtt_consumer/`. Unqualified file names below refer to that directory at the reviewed commit. Dependency references use the locally installed versions pinned by `go.mod`.

The original withheld-SUBACK deadlock is fixed. Startup can still hang during rollback of an already started input, and the new shared queue can discard acknowledged messages during ordinary shutdown. The MQTT 5 property mapping itself agrees with the sample and README.

## Findings

### High — Startup rollback can still wait forever on a full metric channel

`mqtt_consumer.go:233-266,438-443,471-493` · `agent/agent.go:164-171,350-362,536-540,776` · `agent/accumulator.go:79-83,140-146` · `models/running_input.go:192-195`

Start MQTT first, let SUBACK succeed and deliver one 101-line PUBLISH. With no processors or aggregators the submit worker can now fill the 100-element channel and block on metric 101. If a second service input then fails startup with the default error behavior, the agent synchronously stops the previously started inputs. It has yet to launch the output loop. MQTT Stop waits at line 486 for the very worker that needs that loop. Neither cancellation nor the later delivery timeout can unblock the send. This affects both protocols.

The successful branch of `mqtt_consumer_test.go:4387-4404` explicitly drains all 101 metrics **before** Stop. Cover the same state with a later input failure and no running output loop. Ensure the agent drains during rollback or provide a cancellable submission path that can join before channel closure. Simply timing out the join risks a send after close during normal shutdown (`agent/agent.go:430-433`).

### High — Normal shutdown can discard already acknowledged v3 and v5 messages

`mqtt_consumer.go:233-250,284-293,471-486,793-796,882-883` · base `mqtt_consumer.go:318-322` · Paho v3 `router.go:228-234` · Paho v5 `paho/client.go:480-496`, `mqtt_v5.go:767`

In a nonpersistent session, the callback now returns as soon as it enqueues a group. Both libraries may then acknowledge QoS 1 before Telegraf receives any metric from that group. For example, let the worker stall on group A and let the callback enqueue B and return. After PUBACK for B, call Stop, then let the downstream consumer drain A. The worker sees the fence and discards B in its deferred drain. B never reaches the accumulator and the broker has already finished it. The base v3 callback submitted the entire group before returning.

Separate failed-start disposal from a successful run's graceful shutdown. Preserve the submission guarantee for acknowledged work, either by draining admitted groups safely on normal Stop or by coordinating acknowledgment with submission. Cover an immediate Stop after the second callback returns under backpressure for default v3 and v5. The waits added at `mqtt_consumer_test.go:597-602,716-721` skip this window.

### High — A stalled HTTP CONNECT tunnel can prevent all further reconnects

`mqtt_v5_transport.go:74-91,128-145` · `mqtt_v5.go:579-599,820-825,910-923,974` · `plugins/common/proxy/connect.go:31-53,89-105,133-137`

The SOCKS5 case now closes a stalled broker TLS handshake. There is an earlier blocking step for HTTP and HTTPS proxies in a standard Telegraf build. The common proxy package registers both schemes through imports such as `plugins/inputs/all/http_response.go:1-5` and `plugins/inputs/http_response/http_response.go:27`. Its context dialer uses the context to establish the proxy connection, then writes CONNECT and reads the response without a socket deadline or cancellation handler. A proxy that accepts CONNECT and never replies leaves `dialProxyOrDirect` blocked before `track` sees the socket. On reconnect, the manager cannot exit and the join at lines 917-920 waits until plugin shutdown.

Track and interrupt the underlying forward dial as soon as it connects, including during tunnel negotiation. Cover a second attempt stalled before the proxy's HTTP response, socket closure and a successful third attempt. The SOCKS5 test at `mqtt_consumer_test.go:4669-4708` exercises a completed tunnel.

### Medium — Proxy bypass settings are ignored and malformed proxy URLs can enter logs

`mqtt_v5_transport.go:74-90` · parent `mqtt_v5_transport.go:74-80,83-94` · `golang.org/x/net/proxy/dial.go:25-30`, `proxy/proxy.go:40-62,112-119`

Replacing `proxy.Dial` with `proxy.FromURL` removed the per-host bypass. With `all_proxy` set and `NO_PROXY=localhost`, a local TCP or TLS broker now goes through the proxy. This changes routing for deliberately excluded hosts and can expose plaintext MQTT traffic to the proxy. The parse error at line 83 also includes the entire environment value, potentially including proxy credentials, in a returned connection error.

Honor both bypass variable spellings using the existing per-host matching behavior, keep credentials out of parse diagnostics, and test bypass and proxy use separately. Clear inherited bypass settings in the test that intentionally proxies localhost.

### Medium — A pre-SUBACK QoS 0 burst can prevent the client from reading SUBACK

`mqtt_consumer.go:221-247,438-443,691-697` · `mqtt_v5.go:780-788,834-858` · Paho v5 `paho/client.go:261-265,464-496,553-585`

With `max_undelivered_messages = 1`, send four matching QoS 0 messages on a resumed session followed by a successful SUBACK. The first group owns the slot while waiting for readiness. The second blocks Paho's single callback worker on the semaphore. The third fills Paho's one-element publish channel. Its incoming reader blocks forwarding the fourth, so it cannot process the SUBACK behind it. No slot can be freed until Start succeeds. The attempt times out even though the broker responded. Receive Maximum only limits QoS 1/2.

Define a bounded pre-readiness overflow policy that leaves control packets able to progress and preserves unacknowledged persistent deliveries. Exercise this sequence with a sent SUBACK. The one-PUBLISH cases at `mqtt_consumer_test.go:4307-4405` do not saturate the reader.

### Medium — An enqueue can succeed after the worker's final drain

`mqtt_consumer.go:181-218,233-235,284-293,471-486,793-796`

A callback can pass the first select, pause, and resume after Stop has fenced the run and the worker has drained and exited. The buffered send and closed cancellation channels are then all selectable. If Go picks the send, the callback relinquishes its slot to a worker that has already gone. The stopped run retains that entry, its metrics and the occupied slot. The run isolation prevents this from consuming a new run's slot.

Serialize the final stopped check and queue transfer with the fence. A callback already holds a semaphore slot, so a queue with that capacity has room for its entry. Keep the critical section short and free of accumulator calls. Verify the queue and slot after a callback races the fence and completes.

### Medium — Several tracking assertions still depend on scheduling

`mqtt_consumer_test.go:2622-2625,3512-3527,3611-3615,3992-3997,4424-4434` · `testutil/accumulator.go:49-51,193-210,227-232` · `mqtt_consumer.go:260-275`

The helper now locks the map, fixing the data race. The worker releases that lock before calling the accumulator, which increments its count before returning the ID. A test can observe the count, acquire the map lock and read zero before the worker inserts the ID. Even getting the accumulated metrics only waits for the accumulator's own lock. The restarted-run, successful third-run and foreign-completion tests all assert a count of one in that window. At `mqtt_consumer_test.go:716-724`, Stop can also win immediately after the count increments, causing the worker to release the slot at `mqtt_consumer.go:278-281` before the test expects it to remain occupied.

Wait for the expected locked map state before asserting ownership or stopping. Distinct failed-start accumulators and the signaling foreign ID avoid the old channel-capacity problem. The signal at `mqtt_consumer_test.go:4189-4194` establishes receipt during lookup. The subsequent real PUBACK and slot release are useful checks.

## Remaining round-3 checks

| Area | Static disposition |
|---|---|
| Submission and persistent delivery | The per-run queue is bounded and the submit worker joins before Stop returns. The blocking metric call holds neither lifecycle nor map lock. Early completions wait for insertion and unknown IDs release no slot (`mqtt_consumer.go:126-143,253-281,621-662`). Failed initial startup leaves queued valid persistent deliveries unacknowledged. The tests check absence of PUBACK and separately script QoS 1/2 redelivery after rejection (`mqtt_consumer_test.go:2651-2733,4336-4347`). They do not replay the failed startup packet on the next run. `addError` still holds the lifecycle lock during synchronous logging (`mqtt_consumer.go:295-305`, `agent/accumulator.go:99-106`). |
| Broker TLS and WebSocket interruption | Per-dial cloning, implicit hostname, explicit override, raw tracking before broker TLS, context handshake and failure cleanup are present (`mqtt_v5_transport.go:57-72,134-145`). The normal WS/WSS path interrupts the underlying socket, avoiding concurrent Gorilla deadline mutation (`mqtt_v5_transport.go:44-55,175-218`). The large-frame test at `mqtt_consumer_test.go:4760-4791` checks the timeout but does not synchronize on a blocked write. A fully buffered write followed by withheld SUBACK would also pass. |
| Attempt isolation | The subscription worker passes its original attempt through the context, checks cancellation and generation activity, and subscribes through that attempt's manager (`mqtt_consumer.go:515-516,584-592`, `mqtt_v5.go:834-841,1019-1027,1049-1081`). The paused logger test spans a replacement connection (`mqtt_consumer_test.go:4815-4868`). |
| Filters and SUBACK | Empty strings and byte lengths above 65,535 fail locally, and an empty list fails before dialing. Grants above request fail and mismatched counts retain reason details (`mqtt_consumer.go:507-514`, `mqtt_v5.go:142-149,297-359,1029-1053`). Tests cover ASCII and multibyte boundaries, excessive grants and a short denial (`mqtt_consumer_test.go:3887-3935,4444-4486`). |
| Mapping and v3 configuration | Allowlists, duplicate-key order and topic parser precedence match documentation (`mqtt_consumer.go:350-361,747-772`, `mqtt_consumer_test.go:1886-1938,3081-3188`). Default v3 fallback, explicit protocol level 4, callback error reporting and persistent manual acknowledgment selection remain intact (`mqtt_consumer.go:524-528,565-568,822-829,878-886`). The shared queue changes shutdown behavior as described above. |

## Verification limits

I inspected both diffs, the agent and local dependency sources, the round-3 review and the supplied development report. The developer reports passing short package tests, targeted repetitions, vet, lint, formatting and sample synchronization. Race detection and real-broker integration remain unverified. The failure sequences above are from static inspection.

**No repository files were changed. No builds, tests or probes were run. No test or probe programs were written, generated or compiled. No upstream contact, commit, push or PR occurred.** The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review-round4.md`.
