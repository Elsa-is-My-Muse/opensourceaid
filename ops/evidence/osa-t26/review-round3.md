# NanoMQ #2524 round 3 — REQUEST CHANGES

Static review of osa/osa-t26 at 43305b95 against f933bf29 and base 92777371, including NanoNNG 7f20dcab against its parent.

## Blocking findings

1. **High — delayed CONNACK can resurrect a retired owner.** NanoNNG src/sp/protocol/mqtt/nmq_mqtt.c:913–920 opens before dispatch, but nanomq/apps/broker.c:578–587 opens again on receipt. nanomq/pub_handler.c:214–250 unconditionally replaces the entry, even for the same parameter. An early registration can disappear on the second open. Worse, cache retirement at nmq_mqtt.c:1022–1027 between dispatch and broker handling removes the first owner, then the delayed success creates another. No disconnect event follows and the idempotent fini hook has already consumed the flag. A late publication can now succeed. Make transport admission the sole open source. Test delayed successful CONNACK both after registration and after retirement.
2. **High — hook delivery can reverse admission and retirement.** NanoNNG src/sp/protocol/mqtt/nmq_mqtt.c:119–149,913–920,974–975,1022–1027 releases the broker lock before marking open and releases the pipe lock before notifying. A concurrent close can see a false flag or deliver close before the pending open callback runs. Cached pipes can then retain active ownership. Serialize notification completion with retirement from admission onward, with a documented callback locking contract. Cover a paused open racing cache close independently of the broker duplicate above.
3. **High — teardown bypasses pins.** nanomq/apps/broker.c:1094–1111 skips worker shutdown for bridge tests. The normal path at 1112–1144 stops bridge AIOs without draining broker callbacks or closing the broker socket here. Both reach 1722. nanomq/pub_handler.c:286–314 frees mapped entries regardless of refs and destroys the mutex while hooks remain registered. A paused publisher returning through 187–203 can touch freed memory or a destroyed mutex. Active queues also escape deletion before the key counter resets. Stop admission, drain hooks and workers including deferred reapers, then delete remaining queues before destroying both tables and the mutex. Align test teardown order at nanomq/tests/broker_topic_alias_test.c:530–531.
4. **Medium — startup allocation failure permits concurrent initialization.** nanomq/pub_handler.c:83–105,167,209 ignores initialization failure and retries unsynchronized global writes from multiple workers. Two retries can publish different locks or maps. Initialize once before accepting connections and leave alias access disabled on failure or abort startup cleanly.

## Verified improvements and coverage

nanomq/pub_handler.c:111–158,165–204,257–282,1965–2000 reserves high keys through queue deletion, probes occupied keys on wrap, masks bridge keys into the low half and rejects missing broker owners. Ordinary retirement removes visibility immediately and the final pin reaps the queue. NanoNNG src/supplemental/nanolib/hash_table.c:253–272 duplicates lookup results under its read lock. No lock cycle was evident in ordinary pin and release operations. Owner allocation failure has no pipe-hash fallback. The existing void NanoNNG insertion API at hash_table.c:214–230 does not report internal allocation failure.

nanomq/tests/broker_topic_alias_test.c:109–122,261–266 asserts uncropped lengths and E0 02 82 00. Lines 324–372,417–517 cover paused insertion, retirement and reuse, rejection, late publication and fresh registration. nanomq/tests/CMakeLists.txt:15 wraps insert and deletion. Synthetic CONNACK and direct lifecycle calls bypass real hook ordering, so these cases cannot establish transport lifecycle correctness.

## Submission and evidence

The supplied issue and dev-report.md:95–107 describe persistent reconnect leakage under MQTT-3.3.2-7 and an open unassigned issue at the recorded check. No live upstream recheck. CONTRIBUTING.md:84,130–143 and local history support the FIX/NEW subjects and author sign-offs on all four commits. 647dec2b carries Fixes #2524. Land NanoNNG hooks upstream first and pin a reachable upstream commit before NanoMQ submission. Both local diff whitespace checks passed.

No repository files changed. No builds, tests or probes run, generated or compiled. No upstream contact or writes. Only this report was written.
