# NanoMQ #2524 round 2 — REQUEST CHANGES

Reviewed 647dec2b..f933bf29 and 92777371..f933bf29 on osa/osa-t26.

## Blocking findings

1. **High — Persistent retirement leaves stale state that a reused address can expose.** NanoNNG suppresses disconnect events on cache/resume (nng/src/sp/protocol/mqtt/nmq_mqtt.c:792–794,924–968). The only broker cleanup at nanomq/apps/broker.c:625–626 therefore misses retired connections. Each distinct address can retain another queue even for the same client ID. Address reuse has no guaranteed deadline. Destroying the NanoNNG table also leaves the separate khash and mutex allocated (nanomq/pub_handler.c:59–74). More importantly, receive can restart before CONNACK callback delivery (nmq_mqtt.c:1142–1162,1404–1417). If a new connection gets a retired address, an early PUBLISH can obtain its stale key at pub_handler.c:87–92,166,1819–1827 before broker.c:584–586 rotates it. The report's claim that this always uses a fresh key is unsupported. Establish ownership before dispatch, reject alias access without a current owner, and release state on every retirement including suppressed events.
2. **High — Close can orphan a queue permanently.** At nanomq/pub_handler.c:165–168,1819–1825 a publisher releases the map mutex after selecting K. Close can then remove the entry and delete K (135–151) before the publisher inserts into K. That queue now has no map entry, so even address reuse cannot reclaim it. A worker arriving after close can also create a new entry through lines 87–101. Serialize queue operations with retirement or pin ownership through each operation and defer cleanup until the last user exits. The message reference protects the parameter during use. I found no direct pointer dereference after free.
3. **Medium — Key uniqueness is conditional.** nanomq/pub_handler.c:77–84 skips zero on uint32 wrap without checking occupied keys. A long-lived connection can share its table with a later connection after wrap. Lines 155–168,1819–1820 also fall back to the shared pipe hash on allocation failure in the same numeric namespace. Reserve unused keys through final cleanup and fail closed if ownership cannot be allocated.

## Round-one fixes and coverage

Distinct live parameters with unique keys isolate delayed A writes and late A disconnects from B. Accepted CONNACK rotates the key and rejection skips rotation. Subscription cleanup and QoS handling are unchanged. The unknown alias path returns PROTOCOL_ERROR before fanout.

nanomq/tests/pub_handler_test.c:290–382 uses separate parameters without manually deleting the queue. nanomq/tests/broker_topic_alias_test.c:185–209,258–345 drives real server_cb calls for acceptance, rejection, delayed publish, stale reuse, CLOSE, fresh registration and late disconnect. The original manual-reset objection is resolved. All four parameters remain allocated together, so lazy creation would let this sequence pass even with the open hook removed. Add deterministic lifecycle coverage for reused ownership and retirement during publication. At lines 69–82,309–320 the wrapper truncates header length and checks only the reason byte. Assert exact header and body lengths and the final zero property byte. Receive rearm alone cannot prove transport closure.

## Evidence

Supplied round-two probe and takeover logs independently show e0028200, closure and no delivery after the pre-existing early PUBACK. Focused results were 11/11 and NanoMQ 40/42 with HTTP server and rule engine timeouts. The revised report corrects the prior 13 NanoMQ plus 2 NanoNNG pass count and alias-zero sanitization. Its lifecycle caveats understate the retention and early lookup risks above. Both FIX subjects and author sign-offs match repository guidance. Commit 647dec2b carries Fixes #2524. The full diff passed git diff --check.

Static review only. No repository files changed. No builds, tests or probes were run, generated or compiled. No upstream contact or writes. Only this report was written.
