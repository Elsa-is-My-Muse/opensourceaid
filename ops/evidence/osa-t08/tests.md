# osa-t08 independent verification — influxdata/telegraf issue #11258 ("MQTT Consumer: Support Reading User-Properties")

Independent verification performed 2026-12-30 by a separate worker (no repo edits, no upstream writes).

## Verdict: PASS

All required checks passed. The commit under verification is present at HEAD on the expected branch, the working tree is clean, the issue is still open/unassigned with no linked or competing PR, all focused tests/vet/gofmt/lint pass, and the diff is scoped, correct for the stated behavior, and does not alter the MQTT 3.1.1 code path. Remaining gaps are noted at the end (race detector, real/Docker broker, full-repo tests).

## 1. Repository / commit verification

Commands:

```
git -C G:/test/work/upstream/telegraf status --short
git -C G:/test/work/upstream/telegraf rev-parse HEAD
git -C G:/test/work/upstream/telegraf branch --show-current
git -C G:/test/work/upstream/telegraf rev-parse d90e59a
git -C G:/test/work/upstream/telegraf log --oneline d90e59a..HEAD
git -C G:/test/work/upstream/telegraf diff --stat d90e59a..HEAD
```

Results:

- `status --short`: no output (clean; 0 lines via `git status --porcelain=v1 | wc -l`).
- `HEAD`: `993e852df562c84a6009eeda996fe738445dd3da` — matches the commit under verification exactly.
- Branch: `osa/osa-t08`.
- Base `d90e59a`: `d90e59ab2b900efaecc496a803a6428366130238`.
- Commits since base: single commit `993e852 feat(inputs.mqtt_consumer): support MQTT 5 user properties`.
- Files changed (5, all under `plugins/inputs/mqtt_consumer/`; `go.mod`/`go.sum` untouched):
  - `README.md` (+36)
  - `mqtt_consumer.go` (+97/-27)
  - `mqtt_consumer_test.go` (+625)
  - `mqtt_v5.go` (+442, new)
  - `sample.conf` (+12)

Working tree was re-checked after all test runs: still clean.

## 2. Issue #11258 re-check (read-only, `gh api` / `gh search`)

Commands and results:

- `gh api repos/influxdata/telegraf/issues/11258 --jq '{state,assignees:[.assignees[].login],title,comments,created_at,updated_at,closed_at,pull_request}'`
  → `{"state":"open","assignees":[],"title":"MQTT Consumer: Support Reading User-Properties","comments":10,"created_at":"2022-06-06T10:49:20Z","updated_at":"2026-02-05T07:48:14Z","closed_at":null,"pull_request":null}`
- `gh api repos/influxdata/telegraf/issues/11258/comments --paginate`
  → 10 comments (reimda, Hipska, serroba, powersj, NorbNorb, Andreas-strg). Discussion only; none claims the issue. One comment links output-side issue #12526 (separate); maintainers scoped this issue to the input plugin.
- `gh api repos/influxdata/telegraf/issues/11258/timeline --paginate --jq '.[] | select(.event=="cross-referenced" or .event=="connected" or .event=="referenced") | ...'`
  → no output: no linked/cross-referenced/connected PR events.
- `gh search prs --repo influxdata/telegraf "mqtt consumer user properties" --json number,title,state` → `[]`
- `gh search prs --repo influxdata/telegraf "mqtt user-properties" --json number,title,state` → `[]`

Conclusion: issue still open and unassigned, no competing or linked PR found at verification time. No upstream modifications were made (no comment, label, PR, push).

## 3. Focused checks

Environment: Windows 11, Git Bash, `go version go1.27.5 windows/amd64`, `golangci-lint 2.15.0` (built with go1.27.5). Module env: `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod`.

1. `go test -short -count=1 ./plugins/inputs/mqtt_consumer/`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 3.138s` (exit 0)

2. `go test -short -count=1 -v ./plugins/inputs/mqtt_consumer/ -run 'TestProtocolValidation|TestV5|TestUserPropertiesAsTags|TestMQTTv5'`
   → exit 0; all matched tests PASS:
   - `TestProtocolValidation` (8 subtests: default_protocol, mqtt_3.1.1, mqtt_5, mqtt_5_with_user_properties_as_tags, unsupported_protocol, user_properties_with_mqtt_3.1.1, user_properties_with_default_protocol, empty_user_property_key)
   - `TestV5Config`
   - `TestV5Message`
   - `TestUserPropertiesAsTags`
   - `TestMQTTv5LocalBroker` (default_session, persistent_session)
   - `TestMQTTv5ConnectErrors` (network_error_is_retriable, server_refusal_is_not_retriable)
   - `TestMQTTv5LocalBrokerReconnect`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 1.568s`

3. `go vet ./plugins/inputs/mqtt_consumer/`
   → exit 0, no output.

4. `gofmt -l plugins/inputs/mqtt_consumer/`
   → no files listed (exit 0).

5. `/g/test/work/tools/bin/golangci-lint.exe run ./plugins/inputs/mqtt_consumer/...`
   → `0 issues.` (exit 0).

6. README / sample.conf consistency check (read-only Python parse of the embedded ` ```toml @sample.conf ` block vs `sample.conf`):
   → block found; equal after stripping trailing whitespace/newline (`README block 5593 chars, sample.conf 5594 chars`, difference is the final newline). Exit 0.

Note: `-short` skips the pre-existing Docker/testcontainers integration tests in the package (`TestIntegration`, `TestStartupErrorBehavior*Integration`, `TestReconnectIntegration`), as in the dev report.

## 4. Diff review (correctness / defects)

Reviewed `git diff d90e59a..HEAD` in full and the new `mqtt_v5.go` against `paho.golang v0.24.0` and `paho.mqtt.golang` behavior in the module cache.

Findings (no blocking defects):

- Scope and backward compatibility: MQTT 3.1.1 path is unchanged when `protocol` is empty or `"3.1.1"`; `Init()` selects `createOpts()`/`createV5Config()` but the v3 struct fields and `createOpts()` body are untouched. `onMessage` changes are additive (only when `user_properties_to_tags` is non-empty and the message implements `messageWithUserProperties`); plain v3 messages do not implement it. Existing unit tests in the package pass unchanged.
- Validation: `protocol` accepts `""`, `"3.1.1"`, `"5"` and rejects others; `user_properties_as_tags` requires `"5"` and rejects empty keys. Covered by `TestProtocolValidation`.
- User-property extraction: `v5Message.UserProperties()` maps `paho.golang` `User` properties to `[]userProperty`; `onMessage` adds only configured keys as tags to every parsed metric; duplicate keys resolve last-value-wins (via `metric.AddTag`, which replaces an existing tag with the same key). Documented in `sample.conf`/README and covered by `TestUserPropertiesAsTags` and `TestV5Message`.
- Ack semantics: verified in `paho.golang/paho/client.go` that `EnableManualAcknowledgment` (set from `PersistentSession`) defers PUBACK until `Client.Ack(packet)` is called by the plugin on delivery, and auto-acks after the handler returns otherwise. `v5Message.Ack` calls `client.Ack`; the local-broker test checks no PUBACK occurs before metric Accept under persistent sessions and that PUBACK arrives after.
- Connect error classification: `autopaho` wraps CONNACK refusals in `*autopaho.ConnackError`; `Connect()` keeps those non-retriable and wraps other errors in `internal.StartupError{Retry: true}` matching the v3 paho `ErrNetworkError` behavior. Tested in `TestMQTTv5ConnectErrors`.
- Reconnect: `OnConnectionUp` re-invokes `m.onConnect` each connection (resubscribe) and `OnConnectionDown` returns true to reconnect; tested in `TestMQTTv5LocalBrokerReconnect`.
- TLS/scheme/config mapping: `createV5Config` mirrors v3 for random client ID, TLS, secret username/password, deprecated `host:port` scheme handling, keepalive range check (16-bit), persistent session (`CleanStartOnInitialConnection = !persistentSession`, `SessionExpiryInterval = 0xFFFFFFFF`, manual ack), reconnect backoff. Checked `autopaho.NewExponentialBackoff(time.Second, maxReconnect, time.Second, 2)` cannot panic because the branch requires `maxReconnect > 1s`; `maxReconnect <= 1s` uses constant backoff; nil falls back to autopaho's 10s default.
- README example: `processors.converter` tags `timestamp` + `timestamp_format = "unix"` matches the converter plugin's documented `[processors.converter.tags]` options.

Minor observations / gaps (non-blocking):

- `ping_timeout` is not used in MQTT v5 mode; documented in `sample.conf`/README ("only used with protocol 3.1.1").
- `onConnect` calls `SubscribeMultiple` synchronously from `autopaho`'s `OnConnectionUp` callback, which blocks the connection manager loop until SUBACK arrives; the initial connection is bounded by `connection_timeout`, but a stalled SUBACK on a later reconnect could delay reconnection handling. Same general pattern as the v3 `OnConnect` callback; not exercised under adverse broker behavior.
- If a configured user-property key collides with another tag name (e.g. `topic` / `topic_tag` or a parser tag), `AddTag` overwrites the existing tag value. This is inherent to tag mapping and not documented separately.
- `content_encoding = "auto"` remains rejected with the pre-existing "MQTT v3 messages" wording; unrelated to this change.

## 5. Gaps / not verified

- Race detector not run (dev report notes local gcc cannot build the race runtime; not re-attempted here).
- Docker/testcontainers integration tests and real Mosquitto MQTT v5 interoperability not run: `-short` skips them and no Docker/mosquitto is available; v5 coverage relies on the in-process fake broker tests using `paho.golang/packets`.
- MQTT v5 over TLS/WebSocket and username/password auth against a live broker not integration-tested.
- Full-repo `go test ./...`, `make lint`, and markdownlint not run; lint was scoped to `./plugins/inputs/mqtt_consumer/...` as requested.

## 6. File modification statement

No tracked files in `G:/test/work/upstream/telegraf` were edited, created, deleted, committed, or otherwise modified by this verification; `git status --short` was empty before and after all checks. No upstream GitHub state was modified. The only file written by this verification is `G:/test/opensourceaid/ops/evidence/osa-t08/tests.md`.
