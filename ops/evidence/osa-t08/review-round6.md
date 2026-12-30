# Round 6 independent review of osa-t08

**REQUEST CHANGES** for `05ee82c682820a27fe9a4f930dff13f157a3f2f5` on `osa/osa-t08`.

I reviewed the four-file delta from `0ec2b3ba3e4e8b0c1a8224a4e76949d1d69c4dbb` and the six-file change from `d90e59ab2b900efaecc496a803a6428366130238`. Short paths below are relative to `plugins/inputs/mqtt_consumer/`. Dependency references use the locally installed versions pinned in `go.mod`.

The property mapping and message-level batching look correct. The shared-channel fix bounds the callback wait but leaves the actual sender running. A legal mixed-QoS burst can still prevent SUBACK processing. The new WebSocket path can negotiate TLS twice with the same proxy.

## Findings

### High — Stop abandons a live accumulator sender

`mqtt_consumer.go:255-304,559-564,589-642,919-927` · `agent/accumulator.go:79-83,140-146` · `agent/agent.go:164-172,330-362,430-434,535-540,776`

In the new 37 + 64 scenario, the goroutine sending metric 101 blocks in `ac.metrics <- m`. Closing `abortCh` releases the callback, removes its inflight marker and returns its slot. Nothing cancels or joins the goroutine inside `AddTrackingMetricGroup`. Actual startup rollback returns without starting the output loop or closing that destination. The sender can remain blocked indefinitely, retaining the run, channel and metrics.

Both successful inputs have `started=true` even when a later input fails. Ordinary shutdown follows the same timeout path if a live reader pauses past disconnect and the 500 ms grace period. The agent then closes the channel while the sender is using it. Recovering a send panic neither synchronizes send with close nor preserves the rest of the group. For example, a 101-line QoS 0 or clean-session PUBLISH can leave only the first 100 metrics. Manual ACKs do fix the earlier premature acknowledgment of incomplete groups.

The rollback tests explicitly close the channel after Stop (`mqtt_consumer_test.go:5221-5225,5271-5273,5777-5793`), masking the real rollback leak and introducing an unsynchronized send/close. The graceful tests wait for the complete callback, PUBACK or all metrics **before** Stop (`5306-5323,5373-5392,5544-5554,5602-5610,5828-5846`). Coordinate rollback at the destination owner, for example by draining on startup failure or providing cancellation at the actual send. Join senders before returning. Verify sender exit without a test-side close and initiate ordinary Stop mid-group with a reader paused beyond the deadline.

### High — A QoS 1/2 callback can block the SUBACK it needs

`mqtt_consumer.go:870-886` · `mqtt_v5.go:771-776,789-796,853-868,1091,1262-1268` · Paho v0.24.0 `paho/client.go:261-265,464-496,571-585,780-791`

Set Receive Maximum to one. Before SUBACK, send one matching QoS 1 PUBLISH, two QoS 0 PUBLISHes, then SUBACK. Only one packet counts against Receive Maximum. Paho's sole dispatcher waits for readiness inside the first callback. The first QoS 0 packet fills its one-element publish channel. The reader blocks forwarding the second and cannot read SUBACK. Readiness requires Subscribe to return, so the attempt times out. The same cycle applies to QoS 2 and resumed connections.

Queue pre-ready QoS 1/2 work within the advertised window and return control to Paho without acknowledging. Drain after successful subscription, retaining the QoS 0 limit and generation checks. Exercise this order on startup and reconnect. The existing mixed test sends QoS 0 first and no trailing burst (`mqtt_consumer_test.go:5939-5945`). Its broker also waits inside the only packet reader at `2492-2494,2523-2556,5919-5922`, so the pre-SUBACK negative PUBACK assertion cannot detect an ACK already on the wire. Keep reading while deferring the SUBACK write and register plugin cleanup in both subtests.

### High — A valid early delivery can permanently consume the message window

`mqtt_consumer.go:264-303,767-800` · `agent/accumulator.go:140-159` · `models/running_input.go:116-118,205-212` · `metric/tracking.go:143-157`

An input filter can drop the final tracked metric synchronously and trigger delivery before the accumulator returns its ID. If returning or scheduling the registering callback takes over 100 ms with one submission in flight, the delivery loop retries once and discards the only notification as foreign. Registration then installs a message with no future completion. At a window of one, both protocols stop consuming. Persistent ACK or rejection recovery is also lost. The base v3 code serialized registration and lookup.

Reconcile early results by ID until the relevant submissions have registered or aborted. Use an explicit shutdown signal to bound waiting. Test an accumulator that announces completion and delays returning the ID beyond 100 ms, then verify a second message proceeds. The foreign-ID test at `mqtt_consumer_test.go:4461-4479` waits for registration first.

### High — WS and WSS perform two TLS handshakes to an HTTPS proxy with an explicit port

`mqtt_v5_transport.go:262-281,352-367` · Gorilla WebSocket `client.go:303-324,406-445,451-478`, `proxy.go:52-74`

For a proxy URL such as `https://proxy.example:8443`, the plugin's `NetDialContext` completes TLS to the proxy. Gorilla sees an HTTPS proxy and a nil `NetDialTLSContext`, so it wraps that connection in TLS again before writing CONNECT. The proxy expects an HTTP request after its first handshake. The separate TLS handshake to a WSS broker belongs after CONNECT.

Use a single owner for proxy TLS, keeping the proxy and broker configurations distinct. Test WS and WSS through an HTTPS listener with an explicit port. The existing HTTPS test uses a TCP broker (`mqtt_consumer_test.go:6078-6094`), while the WSS test uses an HTTP proxy (`6204-6234`).

### Medium — WebSocket proxy bypass fails for ordinary broker URLs

`mqtt_v5_transport.go:224-259` · x/net v0.65.0 `proxy/per_host.go:35-44,94-123`, `http/httpproxy/proxy.go:116-145,168-205,216-274`

For `wss://broker.example/mqtt` with `NO_PROXY=broker.example`, the code passes the portless host to `PerHost.Dial`. Its `SplitHostPort` fails, the error is ignored and the proxy is selected. Even with explicit ports, this matcher misses HTTP bypass forms such as `*`, domain suffixes and host-port pairs. With only a scheme-specific proxy configured it also loses Gorilla's implicit loopback bypass.

Use HTTP-compatible matching on the normalized broker URL with fresh environment values and one proxy selection. Cover portless WS/WSS and explicit-port bypass rules. Use a non-loopback broker name routed by the fake proxy in the single-CONNECT test. Current bypass and malformed-diagnostic coverage is TCP-only (`mqtt_consumer_test.go:5086-5150`).

### Medium — Mixed pre-ready traffic can retain old connection state

`mqtt_consumer.go:331-341,356-369,387-399,875-876`

When the QoS 0 flusher wins the only slot after readiness, it can finish while a QoS 1 reservation still exists. It exits without deleting the state or resetting `flushStarted`. The last reservation then cannot delete it because that flag remains true. Each affected reconnect leaves a map key and potentially the backing array holding parsed metrics and message references until Stop. Clear consumed entries and retire the flusher under the same lock. Check the actual map size after repeated mixed reconnects. The count helper at `mqtt_consumer_test.go:3630-3638` misses empty retained states.

### Medium — Recovered parser panics leave the input locked

`mqtt_consumer.go:816-825,888-921,940-942`

If Parse panics, the new outer recovery returns with `parserMutex` locked and any acquired slot held. All later parses block, even after restarting the same plugin instance. Scope the unlock with a defer, release untransferred slots on failure, and surface the error with an explicit disposition for pending manual ACKs. Verify progress after a parser panics once.

## Round 5 checks that passed static inspection

- Whole-group registration restores one slot per message. Both protocols disable automatic ACKs. Nonpersistent callbacks acknowledge after complete submission, and persistent callbacks defer acknowledgment to delivery. The 64-metric cap is gone. The paused-reader, 101-metric and out-of-order group tests exercise these paths (`mqtt_consumer.go:797-814,888-929,1061-1062`, `mqtt_v5.go:776`, `mqtt_consumer_test.go:5403-5516,5621-5689,5853-5905`).
- Readiness now belongs to each connection. The second-connection QoS 0 test holds a previous slot through resubscription. V3 bypasses the v5 pre-ready branch and keeps blocking admission, including persistent sessions (`mqtt_v5.go:193-223,860,1390-1403`, `mqtt_consumer.go:837-838,888-910`, `mqtt_consumer_test.go:5965-6042`). The mixed burst above remains unresolved.
- Raw cancellation tracking and final packet locking coexist for SOCKS5 and CONNECT. The original double CONNECT through an HTTP proxy is fixed (`mqtt_v5_transport.go:88-97,182-204,349-367`, Paho `packets/packets.go:368-374`, `mqtt_consumer_test.go:6044-6235`).
- The HTTP stall helper waits for read failure, both recovery cases require three attempts, and bypass cases clear both environment spellings. The fence test races a real callback with Stop without manually removing slots. Its destination has spare capacity, so it cannot establish blocked sender termination (`mqtt_consumer_test.go:4740-4744,4975-4983,5072-5080,5102-5111,6237-6290`). I found no reverse acquisition order among the lifecycle, pre-ready and tracking locks in the ordinary paths.
- Allowlisting, duplicate handling, application to every metric, topic precedence and default v3 selection agree with the documentation (`mqtt_consumer.go:467-483,953-975,1001-1007`, `mqtt_consumer_test.go:1899-1951,3080-3206`).

## Verification limits

This was static inspection of the two diffs, local agent and dependency sources, round-5 review and supplied development report. The developer reports passing short package tests, targeted repetitions, vet and lint. Race detection and real-broker integration remain unverified. The failure sequences above are deductions from the code.

**No repository files changed. I ran no builds, tests or probes and wrote, generated or compiled no test or probe programs. I made no upstream contact, commit, push or PR.** The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review-round6.md`.
