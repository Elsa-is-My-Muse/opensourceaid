# Independent review of osa-t08 — Telegraf MQTT consumer, issue #11258

**Verdict — REQUEST CHANGES**

Reviewed `d90e59ab2b900efaecc496a803a6428366130238..993e852df562c84a6009eeda996fe738445dd3da` on `osa/osa-t08`. All five changed files are under `plugins/inputs/mqtt_consumer/`. Line references below use the reviewed commit and that directory unless otherwise indicated. Dependency references use the locally cached versions pinned in `go.mod`.

The selected properties reach the parsed metrics as intended. Two failure paths can stop message flow or leave MQTT workers alive. Both need fixes before submission.

## Findings in severity order

### High — One rejected delivery blocks subsequent acknowledgments

`mqtt_v5.go:245–252,381–389,424–428` and `mqtt_consumer.go:280–297`

With a persistent session, reject the first QoS 1 metric group and accept the second. Telegraf releases the first slot and deletes its tracking entry without acknowledging the packet. Paho v0.24.0 queues manual acknowledgments in receive order and stops flushing at the first unacknowledged entry (`paho/client.go:106–115`, `paho/acks_tracker.go:61–82`). The second PUBACK and all later acknowledgments stay queued. The broker can exhaust its in-flight window while the connection remains healthy. Telegraf no longer has a tracking entry that can resolve the first rejection.

Provide an explicit recovery path for rejected persistent QoS 1/2 groups, such as a controlled reconnect that preserves the session for redelivery. Keep recovery outside the tracking lock, guard against late completions from an old connection, and surface acknowledgment errors. Paho resets its tracker on disconnect and warns about late Ack calls (`paho/client.go:439–449,656–671`). Extend `mqtt_consumer_test.go:2027–2046` with rejection followed by acceptance, redelivery and resumed acknowledgment progress. The current test only accepts one message.

### High — A saturated consumer can strand workers during shutdown

`mqtt_v5.go:343–359,373–390` and `mqtt_consumer.go:216–227,307`

Set `max_undelivered_messages = 1`, leave the first group pending, then send a second publish and stop the plugin. The synchronous Paho callback blocks sending to the full semaphore. Paho waits for that worker before closing (`paho/client.go:464–497,649–673`). The adapter discards the disconnect timeout after one second and Telegraf stops its delivery listener. Neither cancellation wakes the blocked send. Stop can return with the old client, queued payloads and callback still live.

Make slot acquisition interruptible by shutdown, signal cancellation before waiting for disconnect, and ensure old callbacks finish before reuse. Verify a full queue with no subsequent delivery, bounded Stop and completed client shutdown. Also consider setting CONNECT Receive Maximum for QoS 1/2 in line with the configured bound. Paho otherwise allocates a queue for 65,535 publishes before the plugin semaphore (`paho/client.go:261–265`).

### Medium — Failed subscriptions still report successful startup

`mqtt_v5.go:216–222,283–288,331–332` and `mqtt_consumer.go:262–273`

Paho returns an error for denied SUBACK reasons and for an expired SUBACK wait (`paho/client.go:780–822`). The shared callback records the error on the accumulator, returns no result, then the adapter signals readiness unconditionally. A broker can accept CONNECT and deny the only filter, leaving Start successful and the plugin idle indefinitely. The same loss of subscription can persist after reconnect. The library normally bounds its SUBACK wait to ten seconds after the write, so this is a readiness and recovery defect.

Propagate the initial subscription result to Start, classify denials and timeouts appropriately, and provide a recovery policy for failures after reconnect. Cover a rejected filter and a missing SUBACK on a live connection. Preserve the existing v3 behavior.

### Medium — Resumed sessions can ingest topics removed from configuration

`mqtt_v5.go:216–222,307–339,373–390`, `sample.conf:70–76`, `README.md:138–144`

The adapter ignores CONNACK Session Present and every filter passed to AddRoute. It dispatches every publish to one callback. Restarting a persistent client with the same ID after changing its topic from A to B retains the broker's A subscription and subscribes to B. Queued or new A messages are still parsed, even though A is no longer configured. The v3 router matches filters before dispatch. The sample also says new topics will never be subscribed with the same ID, which conflicts with the unconditional SUBSCRIBE.

Define the resumed-session behavior, enforce configured filters including wildcards for incoming messages, and handle obsolete QoS deliveries without blocking the acknowledgment queue. Align the sample and embedded documentation. Exercise Session Present with an old queued topic and a changed configuration. The reconnect test at `mqtt_consumer_test.go:2139–2254` uses a nonpersistent client.

### Medium — Startup retry decisions ignore the reason and broker mix

`mqtt_v5.go:125–129,174–182,231–243,269–299`

Any ConnackError in the joined errors disables retries, including server unavailable (0x88), server busy (0x89), or one refusal alongside another broker's network failure. Conversely an unsupported URL scheme passes URL parsing and becomes a retriable startup error (`autopaho/net.go:64–78`). Telegraf's retry mode depends on this distinction (`models/running_input.go:160–175`). Classify individual outcomes, retain a retry opportunity for transient candidates, and reject unsupported schemes during initialization. Add busy, mixed-broker and invalid-scheme cases alongside the existing network and bad-password tests at `mqtt_consumer_test.go:2065–2137`.

### Low — Keepalive conversion can silently disable pings

`mqtt_v5.go:95–99`, `sample.conf:50–56`, `README.md:118–124`

Division before validation converts both 500 ms and −500 ms to zero, disabling Paho's pinger (`paho/pinger.go:70–75`). Other fractions truncate silently. Validate the original duration and whole-second precision, and decide whether explicit zero is supported. Document that choice consistently. The v5 limitation on `ping_timeout` is correctly called out. Qualify the adjacent sum-of-timeouts description as v3 only.

### Low — Explicit 3.1.1 still permits fallback to 3.1

`mqtt_consumer.go:156–168,397–399`, `sample.conf:17–19`

The omitted protocol keeps the existing client defaults. Explicit `"3.1.1"` also leaves the version unset, so Paho v1.5.2 can retry at 3.1 after a rejected handshake (`client.go:170–177,463–470`). Set protocol level 4 only for the explicit selection or document fallback. Keep the default unchanged.

## Other checks

- **Scope and compatibility.** The existing v3 options, factory and default path remain intact. No module changes were made. The v5 backend uses the existing Paho dependency. Persistent sessions require an ID and request Clean Start false with expiry 0xFFFFFFFF. Default sessions request initial Clean Start and zero expiry. Reconnect backoff is wired. The adapter uses the shared TLS configuration and resolves username and password via the secret API. The transport scheme determines TLS use. These mappings were inspected statically.
- **Properties and documentation.** Validation rejects unsupported protocols, v3 property lists and empty keys. The allowlist applies per parsed metric and later duplicate values replace earlier ones. A property can replace an existing payload or topic tag, and topic parsing runs last (`mqtt_consumer.go:341–367`). Document collision precedence and add a multi-metric case. The embedded sample matches the standalone changes. The converter example at `README.md:265–279` uses valid options for Unix seconds. State the units and mention `unix_ns` for 19-digit values like those in `mqtt_consumer_test.go:1940`.
- **Test quality.** The local broker exercises real packet encoding, CONNECT flags, subscription QoS, selected tags, automatic and delayed PUBACK, connection errors and reconnect. The fake broker only demonstrates successful QoS 1 delivery. Additional coverage should include the failure paths above and the QoS 2 handshake. The bare channel reads at `mqtt_consumer_test.go:2008,2018,2239,2253` would benefit from bounded waits.
- **Project conventions and AI policy.** The single commit uses the conventional `feat(inputs.mqtt_consumer)` scope, includes tests and documentation, and stays within the input plugin. `CONTRIBUTING.md:43–48,62–70` permits AI-generated contributions subject to InfluxData's policy and requires submitters to understand, test and explain their changes. The supplied reports document focused checks and limitations. They cannot establish human understanding or full compliance with the external policy. The contributor should verify and explain the fixes and outstanding coverage before submission. No upstream policy or issue was contacted during this review.

## Evidence and limits

The supplied `dev-report.md` and `tests.md` report passing short package tests and clean package-scoped gofmt, vet and golangci-lint checks. The race detector did not run because the local compiler could not build the race runtime. Docker, real-broker integration, live TLS/WebSocket and authentication, and full-repository testing remain unverified. Findings above are based on static inspection.

**No repository files were changed. No builds, tests or probes were run, generated or compiled during this review.** No upstream action was taken. The only file written was `G:/test/opensourceaid/ops/evidence/osa-t08/review.md`.
