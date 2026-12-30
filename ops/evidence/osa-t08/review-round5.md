# Round 5 independent review of osa-t08

**Verdict — REQUEST CHANGES**

I reviewed `0ec2b3ba3e4e8b0c1a8224a4e76949d1d69c4dbb` on `osa/osa-t08` against `4e2042e20ada939b500c8541b957d1295716c424` and base `d90e59ab2b900efaecc496a803a6428366130238`. The incremental diff covers three files and the full diff covers six. Unqualified paths refer to `plugins/inputs/mqtt_consumer/`. Dependency references use the locally installed versions pinned in `go.mod`.

The selected MQTT 5 properties reach each parsed metric with the documented precedence. The shared submission path still allows an indefinite startup rollback and loss of acknowledged data on ordinary shutdown. The new window also limits healthy v3 and v5 inputs to 64 metrics per output flush in a common configuration.

## Findings

### High — Two inputs can still deadlock startup rollback

`mqtt_consumer.go:151-165,362-382,627-639` · `agent/agent.go:164-172,330-362,536-540,776` · `agent/accumulator.go:79-83,140-146`

Every started input gets its own 64 credits, while the agent gives them all the same destination channel. With no processors or aggregators, start two MQTT inputs. Let A send 64 metrics and B send 37 before a third service input fails startup. B fills the remaining 36 positions and blocks inside the synchronous send for its 37th metric. The output loop has yet to start. The one-second timer cancels credit acquisition, but the worker has already acquired its credit. Stop then waits forever at line 635. Stopping A first cannot retrieve its metrics from the shared channel.

The rollback tests at `mqtt_consumer_test.go:5131-5208` each use one input and wait for only 64 of 100 positions to fill. Exercise two runs sharing a destination, or prefill 37 positions before starting a 64-metric group. Make rollback drain the shared channel or provide cancellation at the actual send, retaining the join before channel closure. Reducing the per-input limit cannot guarantee space across producers.

### High — A normal Stop can silently truncate an acknowledged PUBLISH

`mqtt_consumer.go:29-33,283-329,354-382,408-434,627-641,981-984,1083-1084` · `mqtt_v5.go:767` · Paho v3 `router.go:228-234` · Paho v5 `paho/client.go:480-496` · `agent/agent.go:430-433,855-867,887-906`

On either nonpersistent protocol, send one QoS 1 PUBLISH containing 65 metrics just after a periodic flush. The callback returns on enqueue and Paho can send PUBACK. Let the output consume all 64 submitted metrics into its buffer without writing them yet. The worker needs a delivery notification for credit 65 even though the agent channel is empty. Call Stop with more than one second until the next flush. It aborts the group and discards metric 65 and any queued groups. The agent's final flush follows input shutdown and cannot recover the missing data. The broker has already received PUBACK. The base v3 callback submitted the whole group before returning (`d90e59a`, `mqtt_consumer.go:318-322`).

Preserve all admitted work through normal shutdown, and distinguish agent rollback from a slow output explicitly. Coordinate acknowledgments with complete submission if any admitted work can be aborted. The tests at `mqtt_consumer_test.go:5210-5288` submit two metrics against four credits, then start reading immediately without synchronizing on the fence. The v3 fake messages also default to QoS 0. Cover a full credit window with a live channel reader that withholds delivery until final flush, and verify complete groups and acknowledgment timing on both protocols.

### High — The delivery window prevents normal output batching

`mqtt_consumer.go:32,164,354-382,799-818` · `sample.conf:66-77` · `models/running_output.go:20,286-305,381-388,416-421` · `models/buffer.go:183-187` · `config/config.go:143`

Each metric takes a credit until output delivery. With a single busy MQTT input, a standard buffered output and no filtering, the default 1,000-metric batch threshold is unreachable. The output buffers 64, then the plugin waits until the 10-second periodic flush. That limits sustained throughput to about 6.4 metrics per second even with a fast output. Increasing `max_undelivered_messages` cannot raise the limit. At a setting of one, a 101-line PUBLISH can require 101 flushes. This affects existing v3 configurations during steady operation.

Decouple startup send safety from downstream delivery. Preserve the configured message-level window and group acknowledgment semantics during normal operation. Cover a buffered output that accepts only once a batch larger than 64 has been submitted. Also test a persistent multi-metric group with out-of-order completions and one rejection, including exactly one recovery request and no early ACK.

### High — The pre-ready overflow path can acknowledge and discard QoS 1/2

`mqtt_consumer.go:865-884,987-998,1084` · `mqtt_v5.go:767,780-788` · Paho v5 `paho/client.go:474-496` · Paho v3 `client.go:320-332,681-682,726`, `router.go:228-234`

With a nonpersistent v5 subscription at QoS 1 and a one-message limit, have the broker send a matching QoS 0 message followed by a QoS 1 message before SUBACK. This respects Receive Maximum because QoS 0 does not count. The first message takes the slot. If the second callback runs before readiness, it returns through the debug-only drop branch and Paho automatically acknowledges it. No metric for the QoS 1 payload is ever submitted. The same branch applies to QoS 2. It also runs during v3 startup, where Paho starts workers before completing the connect token. For persistent v3 the optional `RecoverSession` assertion fails, leaving an overflowed delivery unprocessed until an unrelated reconnect.

Restrict deliberate shedding to excess QoS 0. Reserve capacity or otherwise coordinate admission and acknowledgment for QoS 1/2. Keep the v3 path's prior backpressure semantics. Cover mixed QoS with a successful SUBACK, including nonpersistent and persistent cases. The failed-start replay at `mqtt_consumer_test.go:5323-5372` exercises a single admitted persistent message, leaving this overflow branch untested.

### Medium — The pre-SUBACK burst fix only applies to the first connection

`mqtt_consumer.go:237-240,578-583,865-884` · `mqtt_v5.go:834-858,974-995` · Paho v5 `paho/client.go:261-265,464-496,574-585`

Readiness belongs to the whole Start/Stop run and remains true during every reconnect. With one slot still held by an undelivered metric from the prior connection, let a resumed broker send three matching QoS 0 messages followed by SUBACK. The callback blocks on the first, the one-element Paho channel holds the second, and the reader blocks forwarding the third. If the outstanding metric waits longer than the connection deadline, the attempt times out despite the sent SUBACK. The same sequence works with four messages and an initially free slot if delivery is slow.

Track subscription readiness per connection generation. Extend `mqtt_consumer_test.go:5093-5129` to a second connection while withholding the first delivery. The existing startup case demonstrates control-packet progress. Its sleep and metric count cannot distinguish dropping the last callback from blocking it on the occupied slot.

### Medium — Proxy wrappers can remove MQTT packet write serialization

`mqtt_v5_transport.go:37-46,135-144,181-194` · `plugins/common/proxy/connect.go:43-54,115` · x/net `internal/socks/socks.go:105-108,172-178` · Paho v5 `autopaho/auto.go:84-88`, `packets/packets.go:363-374`

Raw-socket tracking now happens before tunnel negotiation. For a plain `tcp://` broker the final connection is returned directly. SOCKS5 returns a wrapper embedding only `net.Conn`, and an HTTPS CONNECT proxy returns a `*tls.Conn`. Both hide the raw wrapper's `sync.Locker`. Paho locks only when the final writer exposes that interface. Its packet header and body can otherwise be written separately, allowing a concurrent PINGREQ or acknowledgment to interleave with another packet. The parent wrapped the final connection. Keep tracking the raw socket for cancellation and ensure the final writer also serializes whole packets, for example with `packets.NewThreadSafeConn`. Check the returned connection for plain MQTT over SOCKS5 and HTTPS CONNECT. The broker-TLS tests use a separate final wrapper.

### Medium — WebSocket connections can tunnel through the same proxy twice

`mqtt_v5_transport.go:224-229,241-253,265` · Gorilla WebSocket `client.go:156-158,263-281,406-430`, `proxy.go:52-55,67-74`

The copied default WebSocket dialer retains `http.ProxyFromEnvironment`. With `HTTPS_PROXY` and `ALL_PROXY` pointing at the same HTTP proxy and a non-bypassed WSS broker, Gorilla selects that proxy and passes the proxy address to `NetDialContext`. The new callback applies `ALL_PROXY` again, requesting CONNECT to the proxy itself before Gorilla requests CONNECT to the broker. A proxy that disallows tunneling to its own listener rejects the connection. Previously the callback established a direct socket to Gorilla's selected destination.

Resolve proxy selection once against the broker, preserving the scheme-specific proxy and bypass behavior. Track the raw dial to the selected endpoint. Add a WS/WSS case with both variables set and verify exactly one CONNECT targeting the broker.

## Other round-4 checks

| Area | Static assessment |
|---|---|
| Initial failure and group tracking | Initial failure aborts before the worker touches the accumulator. The group lock protects completion counts and rejection state, and the in-progress signal covers completion before tracking ID registration. Unknown IDs return without releasing a credit. No lifecycle or map lock spans the synchronous metric send or error logging (`mqtt_consumer.go:268-289,375-403,439-450,611-616,776-835`). |
| Enqueue and fence | Fixed in the code. Both take `queueMu` and the transfer is nonblocking while the caller owns a slot (`mqtt_consumer.go:211-220,245-266`). I found no reverse lock order. The race test at `mqtt_consumer_test.go:5290-5321` manually removes entries and slots and never starts a worker. It would accept a racing send that landed after the fence. Race the real callback and worker, join both and check the queue and semaphore without test-side cleanup. |
| Stalled HTTP CONNECT | The forward dial now registers the raw socket before CONNECT and the attempt can interrupt it (`mqtt_v5_transport.go:88-95,122-136`, `mqtt_v5.go:579-599,820-825`). The test exercises a stalled second tunnel and subsequent successful subscription and delivery. Its helper reports closure even on a successful byte read, and the attempt count permits more than three attempts (`mqtt_consumer_test.go:4941-4949,4983-5023`). Require EOF or a close error and identify the successful proxy attempt explicitly. |
| Bypass and diagnostics | TCP/TLS per-host bypass and sanitized parse and construction errors are restored (`mqtt_v5_transport.go:109-144`). At `mqtt_consumer_test.go:5043-5052` an inherited uppercase `NO_PROXY` masks the lowercase CIDR case on case-sensitive systems. Clear both before setting each case's intended variable. Windows alone cannot distinguish the two spellings. |
| Scheduling of tracking assertions | The round-4 ownership checks now wait on locked group state (`mqtt_consumer_test.go:720,2629-2632,3522,3620-3624,4005,4438`). Group registration precedes the first accumulator call (`mqtt_consumer.go:345-352,382`). This resolves the prior count-before-registration issue for those assertions. |
| Property mapping and protocol defaults | Allowlisting, last duplicate value, multi-metric mapping, and topic parser precedence agree with the README. Default v3 fallback and explicit 3.1.1 selection remain intact (`mqtt_consumer.go:485-501,935-960,1023-1029`, `mqtt_consumer_test.go:1888-1938,3095-3195`). The shared queue changes v3 runtime behavior as detailed above. |

## Verification limits

This was a static review of the diffs, agent and dependency sources, round-4 review and supplied development report. The developer reports passing short package tests, targeted repetitions, vet, lint, formatting and sample synchronization. Race detection and real-broker integration remain unverified. The failure sequences above are deductions from code inspection.

**No repository files changed. I ran no builds, tests or probes and wrote, generated or compiled no test or probe programs. I made no upstream contact, commit, push or PR.** The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review-round5.md`.
