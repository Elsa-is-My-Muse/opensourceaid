# Round 2 independent review of osa-t08

**Verdict — REQUEST CHANGES**

Reviewed `993e852df562c84a6009eeda996fe738445dd3da..a3eee3547c098cbbbf25f93083385ab1f5c80953` and the full change from `d90e59ab2b900efaecc496a803a6428366130238` on `osa/osa-t08`. All five changed files are under `plugins/inputs/mqtt_consumer/`. Plugin line numbers refer to the reviewed commit. Dependency references use the locally cached Paho versions pinned in `go.mod:88-89`.

The property mapping and normal QoS 1/2 redelivery paths look sound. The remaining blockers concern shutdown, stale recovery requests and retry decisions. The supplied passing checks do not exercise the sequences below.

## Findings in severity order

### High — A callback can publish into a stopped or restarted input

`mqtt_consumer.go:189-206,216-230,355-383,426-429` · `mqtt_v5.go:537-548,678-709` · `mqtt_consumer_test.go:2705-2739`

Pause a parser after it acquires a slot, then call Stop. The last cancellation check precedes decoding and parsing. Disconnect can give up after one second, and the plugin wait group covers only the delivery listener. When parsing resumes, the callback still calls `m.acc.AddTrackingMetricGroup` and writes to `m.messages`. A later Start replaces the accumulator, context and semaphore. An old callback can then submit against the new run without having acquired one of its slots, or release the new semaphore on an error path. This can corrupt tracking or block the new delivery listener.

Isolate callback state by run, fence submissions during shutdown and ensure in-flight callbacks finish before shared state is reused. Exercise a parser held past the disconnect deadline, then release it and check that no metric or slot crosses runs. The current test observes the broker socket closing. Paho closes that socket **before** waiting for workers (`paho/client.go:656-673`). Assert manager and callback completion explicitly. Use a bounded wait around Stop itself and a QoS 0 second publish to saturate the callback without exceeding the advertised Receive Maximum of one.

### High — A stalled transport write can defeat connection and shutdown deadlines

`mqtt_v5.go:413-439,516-546,654,691-706,823-837` · `mqtt_consumer.go:230,306-309`

AutoPaho runs `OnConnectionUp` synchronously before its cancellation select and documents that the callback must not block (`autopaho/auto.go:90,324-349`). The callback waits for Subscribe. Paho writes SUBSCRIBE before starting its SUBACK timeout (`paho/client.go:770-789`). If the broker accepts CONNECT and stops reading during a sufficiently large subscription, the write can stall. When the outer deadline expires, `closeAttempt` waits a second and then waits indefinitely for manager completion or the parent context. On initial startup the parent is canceled only after the attempt returns (`mqtt_v5.go:382-386`). With keepalive disabled there is no pinger timeout to break this cycle.

The same transport problem can block Stop. Paho holds the acknowledgment tracker lock while flushing PUBACK/PUBREC writes (`paho/acks_tracker.go:47-49,61-81`, `paho/session/state/state.go:568-611`). A second delivery already inside Ack can wait on that lock. AutoPaho's disconnect writes DISCONNECT before closing the connection (`paho/client.go:1075-1096`). Expiring the manager wait does not interrupt those writes, and `m.wg.Wait()` has no deadline.

Keep the connection-up callback short, perform subscription under the attempt's control, and ensure cancellation can interrupt blocked writes by setting a transport deadline or closing that attempt's connection. Join the old workers before session reuse. Cover a stalled write with keepalive zero as well as a withheld SUBACK on a writable socket.

### Medium — A recovery request from one generation can disconnect the next

`mqtt_v5.go:257,441-449,560-575,595-615,719-732` · `mqtt_consumer_test.go:3185-3202`

The active check happens when the rejection is produced. The shared buffered channel carries only `struct{}`. For example, a resumed session can deliver a queued publish during resubscription. If that group is rejected while the reconnect loop is waiting for SUBACK, then SUBACK times out, the attempt closes with its recovery signal still queued. After the following attempt succeeds, the loop consumes that signal and disconnects the healthy connection. Two closely spaced rejections can also enqueue a second signal between receipt of the first and deactivation.

Give each generation its own recovery signal or validate the originating generation on consumption without losing a current request behind a stale one. Exercise rejection during a failed resubscription and verify the next successful connection stays up. The current unit test checks only a generation already inactive at enqueue time.

### Medium — A previous broker refusal masks a later timeout

`mqtt_v5.go:204-240,413-418,451-461,516-528` · `mqtt_consumer_test.go:3005-3029`

Let broker A return bad credentials and broker B accept TCP but withhold CONNACK. With a short connection timeout, the shared deadline expires before B reports an error. The callback discards errors after expiry, and the timeout branch returns A's joined refusal before checking for the deadline. Startup therefore returns a plain error and Telegraf skips configured retries (`models/running_input.go:160-175`). The same masking can happen if B connects and stalls during SUBACK.

Include the deadline in the classified failures when the wait actually expires. Preserve the separate early cancellation for a completed set of refusals. Add a silent second broker alongside the existing closed-port case, where both errors arrive promptly.

### Medium — Subscription permanence depends on whether a SUBACK exists

`mqtt_v5.go:208-213,600-607,654-667` · `mqtt_consumer_test.go:2741-2909`

Every negative SUBACK parks the reconnect loop until shutdown, including a potentially temporary quota failure (0x97). Conversely, when CONNACK explicitly disallows wildcard subscriptions, Paho rejects a configured wildcard locally with `ErrInvalidArguments` and no SUBACK (`paho/client.go:742-759`). This is treated as transient and retried indefinitely. Also, Paho accepts an empty or short list of successful reasons (`packets/suback.go:53-67`, `paho/client.go:802-822`), so the adapter can report readiness without a grant for every filter.

Classify permanent configuration and authorization failures separately from recoverable broker conditions. Validate one grant per requested filter and retain filter and reason details in the reported error. Cover unsupported wildcards, temporary quota exhaustion and a partial response to two filters.

### Medium — Failed startup can retain entire old message groups across retries

`mqtt_consumer.go:169,189-207,290-299,426-429` · `mqtt_v5.go:429-439,466-470,814-819`

The publish worker can run before SUBACK (`paho/client.go:387-400`). A resumed broker can deliver messages, then fail to send SUBACK. If groups are outstanding when startup fails, Stop ends the delivery listener. Telegraf retries Start on the same plugin (`models/running_input.go:252-265`). Start creates a fresh semaphore and tracking setup, but the message map is created only in Init. Undelivered entries keep payloads and acknowledgment closures referencing previous Paho clients. Repeated failures can retain another window of messages each time.

Retire the old tracking map with its run after fencing callbacks. A completion must own a slot in that run before releasing it. Cover repeated startup failures with pre-SUBACK messages and delayed completions, then verify the next successful run has only its own outstanding entries.

### Low — Ordinary connection loss leaves an attempt context attached

`mqtt_v5.go:404-410,441-449,567-571`

Each successful attempt creates a child of the long-lived client context. On natural loss, the manager cancels its own child (`autopaho/auto.go:277,291-298`), while the adapter clears the connection without calling the attempt's cancel function. The client context retains a child per loss until Stop. Cancel the attempt on the natural-down path too, including a drop before the loop reads the connection.

### Low — The cause of asynchronous acknowledgment failures is lost

`mqtt_v5.go:441-445,463-477,823-839` · `mqtt_consumer_test.go:3159-3183`

Immediate tracking failures now reach the accumulator. Actual session acknowledgment writes occur later, and Paho sends their errors through `OnClientError` (`paho/client.go:419-424,442-459,680-683`, `autopaho/error.go:49-53`). The adapter leaves that callback unset and emits a generic connection-loss message. Preserve the original cause for diagnostics and avoid double reporting. The current test exercises only a missing tracker entry.

## Round 1 disposition and compatibility

- **Rejection recovery — partial.** Tracking unlocks before Ack or recovery. Persistent connections request Clean Start false and maximum expiry and share session state. The tests at `mqtt_consumer_test.go:2621-2703` cover rejection, late acceptance, simulated duplicate redelivery, ordered PUBACK and the QoS 2 exchange. Queued recovery still needs generation isolation.
- **Saturation — partial.** Slot acquisition observes both cancellation channels, Stop cancels first, and CONNECT carries a clamped Receive Maximum. The full-queue and disconnect tests at `mqtt_consumer_test.go:2705-2739,3204-3266` cover the blocked slot. They leave the later callback and transport waits above untested.
- **Subscription and startup classification — partial.** Denied filters and missing SUBACK now propagate to Start. Reconnect handles those two cases as documented in the developer report. Busy, unavailable, authentication refusal, immediate mixed failures and an unsupported scheme have coverage. The timeout and classification cases above remain.
- **Resumed filtering — addressed.** Routes are installed before Connect, current filters are resubscribed regardless of Session Present, obsolete QoS packets enter the manual acknowledgment path, and the wildcard tests cover shared filters and the leading dollar rule (`mqtt_consumer_test.go:2597-2619,2911-2966`). The sample and README describe the same policy.
- **Keepalive and v3 selection — addressed.** V5 checks the duration before conversion, supports zero and rejects negative, fractional and oversized values. Explicit 3.1.1 sets level 4, and omission retains Paho's fallback. V3 keeps its factory, subscription error reporting and manual acknowledgment policy. The shared shutdown path now cancels earlier and can skip queued work. V3 automatic acknowledgment still follows callback return (`paho.mqtt.golang@v1.5.2/router.go:228-234`).
- **Additional notes — addressed.** The allowlist, last duplicate value, multi-metric application and topic-tag precedence agree with the tests and documentation. The README explains converter timestamp units. The four previously unbounded channel reads now use the timeout helper. No dependency changes were introduced.

## Evidence and limits

Static review only. `dev-report.md` and `tests-round2.md` report passing focused short tests, formatting, vet, package lint and sample synchronization. The race detector, real broker, live TLS/WebSocket/authentication and full repository checks remain unverified. The failure sequences above are derived from source inspection.

**No repository files were changed. No builds, tests or probes were run. No test or probe programs were written, generated or compiled. No upstream contact or action occurred.** The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review-round2.md`.
