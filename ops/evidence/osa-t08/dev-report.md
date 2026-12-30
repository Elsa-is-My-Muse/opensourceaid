# osa-t08 dev report — influxdata/telegraf issue #11258 "MQTT consumer: read MQTT 5 user-properties"

## Status: implemented and committed locally (not pushed, no upstream writes)

## Review round 1 — fixes for Codex REQUEST CHANGES

Review: `G:/test/opensourceaid/ops/evidence/osa-t08/review.md`; independent tests: `G:/test/opensourceaid/ops/evidence/osa-t08/tests.md`.

- New commit (not amended, not pushed): `a3eee3547c098cbbbf25f93083385ab1f5c80953` — `fix(inputs.mqtt_consumer): harden MQTT 5 session recovery and shutdown` on branch `osa/osa-t08` (parent `993e852df562c84a6009eeda996fe738445dd3da`, base `d90e59a`).
- Changed files (same 5 files, all under `plugins/inputs/mqtt_consumer/`; `go.mod`/`go.sum` untouched):
  - `mqtt_v5.go`: reworked the MQTT v5 backend around per-connection generations and a connection-manager/reconnect loop:
    - HIGH #1 (rejected persistent QoS 1/2): plugin `onDelivered` now releases the tracking lock before handling deliveries; accepted messages are acked, rejected persistent QoS 1/2 messages call `RecoverSession`, which triggers a controlled reconnect preserving the paho session state (`state.NewInMemory()` shared across managers, Clean Start false + session expiry 0xFFFFFFFF). Late `Ack`/recovery completions from an inactive generation are ignored; live-generation acknowledgement errors are surfaced via the plugin error callback (`acc.AddError`). Added QoS 1 and QoS 2 tests covering rejection, late completion from the old connection, redelivery on the new connection and resumed PUBACK/PUBREC/PUBREL/PUBCOMP progress.
    - HIGH #2 (saturated shutdown): incoming message slot acquisition in `onMessage` selects on plugin shutdown and (for v5 messages) the connection generation's `Done` channel; `Stop` cancels before waiting for disconnect; a generation pinger deactivates the generation when the paho client context ends, releasing handlers blocked on a full queue before paho waits for workers; `Disconnect` signals cancellation first and bounds wait via a single deadline (`v5CloseTimeout = 1s` plus quiesce); controlled reconnect waits for the old connection manager to stop before reusing the shared session. CONNECT now sets MQTT 5 `ReceiveMaximum` from `max_undelivered_messages` (clamped to uint16). Tests: full queue + bounded Stop + client shutdown, receive maximum value, and connection loss while saturated with reconnect.
    - MEDIUM #3 (subscription failures): `onConnect`/`subscribe` now return the subscription error; v5 `Connect` waits for the initial subscription result and propagates it to `Start` (rejected SUBACK = non-retriable plain error; missing SUBACK/timeout = retriable `StartupError{Retry: true}`). After reconnect, denied subscriptions are reported once and not retried, transient failures are reported and retried with backoff. v3 behavior is preserved (`onConnect` records the same accumulator error and startup still succeeds). Tests: denied initial filter, missing SUBACK initial, transient missing SUBACK after reconnect -> attempt 3 succeeds, denied after reconnect -> no attempt 3.
    - MEDIUM #4 (resumed sessions / filters): adapter stores routes from `AddRoute`/`SubscribeMultiple` and matches incoming routes with MQTT wildcard semantics (`+`, `#`, `$share/group/...`, `$` wildcard rule). Unmatched messages (e.g. queued on a resumed session for removed topics) are ignored and acknowledged immediately in persistent/manual-ack mode so they do not block the ordered ack queue; matching messages are dispatched once. CONNACK `SessionPresent` is logged; topics are (re)subscribed on every connection. Tests: wildcard matching table and Session Present true + old queued topic ignored/acked + new configured wildcard topic delivered/acked after accept.
    - MEDIUM #5 (retry classification/schemes): `classifyConnectError` inspects individual joined errors; transient CONNACK codes (0x88 server unavailable, 0x89 server busy, 0x9C, 0x9D, 0x9F) and network/timeout errors yield `StartupError{Retry: true}`; non-transient refusals (e.g. bad username/password 0x86, not authorized 0x87) stay plain non-retriable errors; a mix of refusal + network failure retains retry. Unsupported server URL schemes are rejected in `createV5Config` during `Init` (allowed: tcp, mqtt, ssl, tls, mqtts, mqtt+ssl, tcps, ws, wss). Tests: 0x88/0x89 retriable, 0x86/0x87 non-retriable, mixed refusal+closed-port retriable, http scheme rejected at Init.
    - LOW #6 (keepalive): validates the original duration before conversion: negative rejected, fractional seconds rejected (`keepalive 500ms must be a whole number of seconds for MQTT v5`), range checked against 65535s, explicit zero supported and documented as disabling keep-alive. `ping_timeout` remains v3-only.
    - LOW #7 (explicit 3.1.1): `createOpts` calls `opts.SetProtocolVersion(4)` only when `protocol = "3.1.1"` is explicitly configured, preventing fallback to MQTT 3.1; omitted protocol leaves the library default unchanged. Tests assert options ProtocolVersion 4 vs 0.
  - `mqtt_consumer.go`: shutdown ordering, subscribe result propagation, lock-free rejection recovery trigger (optional `RecoverSession(mqtt.Message)` interface), interruptible slot acquisition (shutdown/connection-done channels, also applied to v3 shutdown via plugin context), explicit v3 protocol level.
  - `mqtt_consumer_test.go`: added scripted in-process MQTT v5 broker helper (CONNECT/CONNACK, SUBSCRIBE/SUBACK or withheld, PUBLISH, PUBACK/PUBREC/PUBREL/PUBCOMP, PINGREQ/PINGRESP, DISCONNECT, per-attempt events) and bounded channel helpers; replaced bare channel reads in prior tests with bounded waits; added tests listed above plus multi-metric/collision-precedence user-property tests, ack-error/stale-completion unit tests, keepalive/scheme/receive-maximum config tests.
  - `sample.conf` / `README.md`: documented explicit 3.1.1 fallback behavior, user-property precedence (topic tag < user property < topic_parsing) and multi-metric application, keepalive v5 whole-seconds/zero semantics + v3-only sum-of-timeouts and ping_timeout, Receive Maximum use, persistent-session re-subscription/ignored unconfigured topics, Session Present/filter behavior, and converter `unix_ns`/units note. Embedded `@sample.conf` block verified equal to `sample.conf`.
- Additional review notes addressed: tag collision precedence documented and tested (multi-metric); converter units/unix_ns documented; bounded channel waits in tests; QoS 2 coverage (recovery test exercises PUBREC/PUBREL/PUBCOMP).
- Commands/results after review fixes (environment: Windows 11, Git Bash, Go 1.27.5, `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod`, golangci-lint 2.15.0 at `G:/test/work/tools/bin/golangci-lint.exe`):
  - `gofmt -l plugins/inputs/mqtt_consumer/` -> no output.
  - `go vet ./plugins/inputs/mqtt_consumer/` -> exit 0, no output.
  - `golangci-lint run ./plugins/inputs/mqtt_consumer/...` -> `0 issues` (after fixing revive import-shadowing, modernize errorsastype/slicescontains).
  - `go test -short -count=1 ./plugins/inputs/mqtt_consumer/` -> `ok ... 4.455s`; `-v` summary: all unit tests PASS, existing Docker integration tests SKIP in `-short`.
  - `go test -short -count=5 ./plugins/inputs/mqtt_consumer/` -> `ok ... 12.179s`.
  - `go test -short -count=10 -run 'Test(TopicMatching|MQTTv5RejectedDeliveryRecovery|MQTTv5Saturated|MQTTv5SubscriptionErrors|MQTTv5SessionPresentFilters|MQTTv5ConnectErrorClassification|MQTTv5AckErrorAndLateCompletion|MQTTv5RecoverSessionIgnoresStaleConnection|ProtocolVersionSelection|UserPropertiesAsTagsMultiMetricAndPrecedence)' ./plugins/inputs/mqtt_consumer/` -> `ok ... 20.016s` (stress).
  - README/sample sync check -> `sample block matches: True`.
- Remaining unverified / gaps (unchanged, plus): race detector still cannot build (`gcc` 32-bit `cc1.exe: sorry, unimplemented: 64-bit mode not compiled in`); real Mosquitto/real-broker integration, TLS/WebSocket/auth live tests, and full repo tests/markdownlint not run (no Docker/mosquitto; Windows no `make` tooling). Real-broker behavior of controlled reconnect + paho shared session state and QoS 2 redelivery is validated only against the in-process scripted broker. Resumed-session redelivery is simulated by the test broker (which re-sends unacked messages on the new connection) rather than a real broker session store. No upstream writes; commit remains local. Contract note: when a controlled reconnect happens for a rejected persistent message, other accepted-but-unacknowledged messages from the old connection can be redelivered and parsed again (inherent to preserving the session and skipping stale acks); not deduplicated across connections.



## 1. Issue / policy verification (2026-12-30)

Command:

```
gh api repos/influxdata/telegraf/issues/11258
```

Result:
- `state`: `open`, `closed_at: null`, not locked, `assignees: []`
- `labels`: `help wanted`, `feature request`, `area/mqtt`, `size/m`
- reporter: `Jayclifford345`, created `2022-06-06T10:49:20Z`, updated `2026-02-05T07:48:14Z`, `comments: 10`
- URL: https://github.com/influxdata/telegraf/issues/11258
- Body asks for the MQTT consumer plugin to read MQTT 5 user properties ("Similar to how we parse topics"), with the motivating use case of a `time` user property carrying the sensor timestamp so Telegraf can use it as the InfluxDB insert timestamp.

Timeline (`gh api repos/influxdata/telegraf/issues/11258/timeline --paginate`):
- `labeled` (feature request / area/mqtt / help wanted / size/m), `commented` by reimda, Hipska, serroba, powersj, NorbNorb, Andreas-strg, plus `mentioned`/`subscribed` events.
- No `cross-referenced`, `connected`, or `referenced` PR events; no linked PR.
- Comments are discussion only; one comment links output-plugin issue #12526 (separate, output-side) and maintainers explicitly kept this issue scoped to the input plugin. Issue is unclaimed and has no assignee.

Competing PR search:
- `gh search prs --repo influxdata/telegraf "mqtt consumer user properties"` → `[]`
- `gh search prs --repo influxdata/telegraf "user_properties"` → only PR #12678 (`merged`, output plugin publish properties)
- `gh search issues --repo influxdata/telegraf "mqtt_consumer user_properties"` → `[]`
- `gh search prs --repo influxdata/telegraf "MQTT 5"` → PR #20089 (open, outputs.mqtt last will, unrelated), PR #12678 (merged, output plugin)

Policy check:
- `CONTRIBUTING.md` has an "AI Generated Code" section: "We accept AI generated code that follows the InfluxData Policy on AI-Generated Code Contributions. You must understand and test every change you submit, and be ready to explain how you checked it." No prohibition on this task; implementation and tests follow that requirement.
- PR title/commit must use conventional commit format; branch/commit message below follow it.
- No comment, label, assignment, push, or PR was made upstream. No secrets or private data included.

## 2. Branch and commit

- Repository: `G:/test/work/upstream/telegraf` (existing clone on `master`)
- Base: `d90e59a` `chore(deps): Bump cloud.google.com/go/auth from 0.24.5 to 0.24.6 (#20442)`
- Branch: `osa/osa-t08`
- Commit: `993e852df562c84a6009eeda996fe738445dd3da`
- Message: `feat(inputs.mqtt_consumer): support MQTT 5 user properties`
- Author/committer: `elsa <chenkanghao001@outlook.com>` (no AI attribution trailers)
- Working tree clean after commit; not pushed.

Note: the clone is a `blob:none` partial clone with sparse checkout. Locally I ran `git sparse-checkout add internal config logger selfstat plugins/common/tls plugins/inputs testutil metric models plugins/parsers/influx filter persister migrations plugins/processors plugins/aggregators plugins/serializers plugins/secretstores plugins/parsers/csv plugins/serializers/influx` so the package and its dependencies could compile/test; no tracked files outside the plugin were changed.

## 3. Changed files

| File | Change |
|------|--------|
| `plugins/inputs/mqtt_consumer/mqtt_v5.go` (new, 442 lines) | MQTT v5 client backend using the existing `github.com/eclipse/paho.golang v0.24.0` dependency (already in `go.mod`, used by `outputs.mqtt`): `autopaho` connection manager for reconnect/keepalive/TLS/USER/PASS/session settings, manual acknowledgment for `persistent_session`, subscription handling, `v5Message` wrapper adapting received v5 publishes (topic, QoS, retained, payload, packet ID, user properties) to the plugin's internal message interface, connect error classification (server CONNACK refusal = non-retriable; network errors wrapped as `internal.StartupError{Retry: true}` matching v3 behavior). |
| `plugins/inputs/mqtt_consumer/mqtt_consumer.go` | Added `protocol` (`""`/`"3.1.1"` default, `"5"`) and `user_properties_as_tags` options with validation (`user_properties_as_tags` requires `protocol = "5"`, rejects empty keys); v5 config construction (`createV5Config`) mirroring v3 options (random `Telegraf-Consumer-` client ID, TLS, secret username/password, deprecated host:port warning/scheme, keepalive range check, reconnect backoff, max undelivered messages/tracking etc. remain plugin-level); client selection in `connect()`; on message, matching MQTT v5 user properties are added as tags to every parsed metric (last value wins for duplicate keys). MQTT 3.1.1 path is unchanged. |
| `plugins/inputs/mqtt_consumer/mqtt_consumer_test.go` | Added `userProperties` to the test message fake; new tests: `TestProtocolValidation`, `TestV5Config`, `TestV5Message`, `TestUserPropertiesAsTags`, `TestMQTTv5LocalBroker` (in-process fake MQTT v5 broker using `paho.golang/packets`: connect/subscribe/QoS1 publish with user properties + tag extraction + auto ack; persistent-session variant checks CleanStart=false, SessionExpiryInterval=0xFFFFFFFF and that PUBACK only happens after metric Accept/delivery), `TestMQTTv5ConnectErrors` (network error retriable `StartupError`, CONNACK refusal non-retriable), `TestMQTTv5LocalBrokerReconnect` (forced connection drop, `connection lost` error, reconnect resubscribe, message delivery). |
| `plugins/inputs/mqtt_consumer/sample.conf` | Documented `protocol` and `user_properties_as_tags`; noted `ping_timeout` is only used with protocol `"3.1.1"` (the v5 library's pinger is driven by keepalive). |
| `plugins/inputs/mqtt_consumer/README.md` | Regenerated embedded `@sample.conf` block to match `sample.conf` (verified byte-equal ignoring line endings); added "MQTT v5 User Properties" section with example using `user_properties_as_tags = ["time"]` plus `processors.converter` tag-to-timestamp (addresses the issue's timestamp use case without extra processor code). |

Design scope note: the minimal, Telegraf-consistent behavior is reading selected MQTT 5 user properties as metric tags (analogous to `inputs.kafka_consumer`'s `msg_headers_as_tags`), while adding `protocol = "5"` to actually receive MQTT 5 packets via `paho.golang` (the existing `paho.mqtt.golang v1.5.2` message API has no MQTT 5 properties). Existing `processors.converter` can then set the metric timestamp from the `time` tag, as documented in the README.

## 4. Commands and results

Environment: Windows 11, Git Bash, Go `go1.27.5 windows/amd64`. `proxy.golang.org` is unreachable from this machine, so module commands used `GOPROXY=https://goproxy.cn,direct`. `go.mod`/`go.sum` were not modified.

Pre-flight commands:

1. `gh api repos/influxdata/telegraf/issues/11258` → open, unassigned, no linked PR (details in section 1).
2. `gh api repos/influxdata/telegraf/issues/11258/comments --paginate` → 10 comments, none claiming the issue.
3. `gh api repos/influxdata/telegraf/issues/11258/timeline --paginate` → no PR cross-reference.
4. `gh search prs ...` (three queries in section 1) → no competing PR.
5. `cat CONTRIBUTING.md` + fetched AI policy link → AI code accepted subject to policy, must test/understand.

Baseline before changes:

6. `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod go test -short ./plugins/inputs/mqtt_consumer/`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 2.693s` (existing integration tests skipped by `-short`).

After changes:

7. `gofmt -w plugins/inputs/mqtt_consumer/mqtt_consumer.go plugins/inputs/mqtt_consumer/mqtt_v5.go plugins/inputs/mqtt_consumer/mqtt_consumer_test.go` and `gofmt -l plugins/inputs/mqtt_consumer/` → no files listed.
8. `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod go test -short -count=1 -v ./plugins/inputs/mqtt_consumer/`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 10.821s`; all new tests PASS (`TestProtocolValidation` 8 subtests, `TestV5Config`, `TestV5Message`, `TestUserPropertiesAsTags`, `TestMQTTv5LocalBroker` 2 subtests, `TestMQTTv5ConnectErrors` 2 subtests, `TestMQTTv5LocalBrokerReconnect`); existing Docker integration tests `TestIntegration`, `TestStartupErrorBehavior*Integration`, `TestReconnectIntegration` SKIP in `-short` mode.
9. `... go test -short -count=3 ./plugins/inputs/mqtt_consumer/` → `ok ... 3.510s`.
10. `... go test -short -count=5 ./plugins/inputs/mqtt_consumer/` → `ok ... 4.866s`.
11. `... go test -short -count=10 -run 'TestMQTTv5|TestV5|TestUserPropertiesAsTags|TestProtocolValidation' ./plugins/inputs/mqtt_consumer/` → `ok ... 12.504s` (stress check for the local-broker tests).
12. `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod go vet ./plugins/inputs/mqtt_consumer/` → exit 0, no output.
13. `go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.15.0` (to `G:/test/work/tools/bin`) then `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod /g/test/work/tools/bin/golangci-lint.exe run ./plugins/inputs/mqtt_consumer/...`
    → `0 issues` with repo `.golangci.yml` (v2 config; lint findings from the first run were fixed: exported-method comments on private receiver types, `connect` naming conflict renamed to `establishConnection`, `errors.AsType`, `max`, testifylint/perfsprint test fixes).
14. README sample sync check (Python): embedded ```toml @sample.conf``` block equals `sample.conf` → `True`.

Failures / gaps observed:

15. `go test -short -race ... ./plugins/inputs/mqtt_consumer/`
    → `# runtime/cgo` `cc1.exe: sorry, unimplemented: 64-bit mode not compiled in` (FAIL build failed). The local C compiler cannot build the race runtime on this machine; race detector not run.
16. Docker integration tests not run: `docker version` → `docker: command not found`; `which mosquitto` → not found. The existing `testcontainers`-based integration tests in the package were skipped via `-short` and were not exercised against a real broker.
17. Full `make lint` / `markdownlint` / full-repo `go test ./...` were not run: `golangci-lint` was run only on `./plugins/inputs/mqtt_consumer/...`; markdownlint is not installed; the repo checkout is partial (`blob:none` sparse clone) and Windows lacks `make` targets' optional tooling.

## 5. Not verified / notes

- Real-broker MQTT v5 interoperability against Mosquitto was not tested (no Docker/mosquitto locally); instead, in-process fake MQTT v5 broker tests using `github.com/eclipse/paho.golang/packets` cover CONNECT (protocol 5, clean start/session expiry), SUBSCRIBE, QoS 1 PUBLISH with user properties, tag extraction, PUBACK (auto ack and deferred manual ack for persistent sessions), connect error classification, and reconnect/resubscribe after connection drop. Existing v3 integration tests remain unchanged and skipped.
- MQTT v5 over TLS/WebSocket and username/password auth were not integration-tested (config mapping mirrors the existing output plugin's `autopaho` usage and v3 plugin options; TLS config creation is shared `tls.ClientConfig` code).
- MQTT v5 `ping_timeout` cannot be mapped to a distinct paho.golang option (its pinger uses the keepalive interval); documented in `sample.conf`. Keepalive, reconnect backoff, connection timeout, client ID, TLS, credentials, persistent session (clean start + session expiry + manual ack), max undelivered messages, omit retained, content encoding, and topic parsing are wired for protocol 5.
- `user_properties_as_tags` maps listed properties to tags on all metrics parsed from a message; duplicate property keys use the last value; properties not listed are ignored. Fields/measurement mapping and wildcard support were intentionally not added to keep the change narrow.
- No upstream writes of any kind; commit exists only in the local clone on branch `osa/osa-t08`.
