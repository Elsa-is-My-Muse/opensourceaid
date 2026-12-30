# osa-t08 dev report — influxdata/telegraf issue #11258 "MQTT consumer: read MQTT 5 user-properties"

## Status: implemented and committed locally (not pushed, no upstream writes)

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
