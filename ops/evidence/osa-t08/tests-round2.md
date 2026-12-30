# osa-t08 independent round-2 verification — influxdata/telegraf issue #11258

Independent verification performed 2026-12-30 by a separate worker (no repo edits, no upstream writes).

## Verdict: PASS

Commit `a3eee3547c098cbbbf25f93083385ab1f5c80953` is at HEAD on branch `osa/osa-t08` with a clean working tree. The issue is still open and unassigned with no linked or competing PR. All required test/vet/gofmt/lint commands pass, and the review-fix commit adds tests covering the requested recovery/shutdown/subscription/filters/retry/keepalive/3.1.1 paths while preserving MQTT 3.1.1 behavior.

## 1. Repository / commit verification

Commands:

```
git -C G:/test/work/upstream/telegraf status --porcelain=v1 | wc -l
git -C G:/test/work/upstream/telegraf rev-parse HEAD
git -C G:/test/work/upstream/telegraf branch --show-current
git -C G:/test/work/upstream/telegraf log --oneline d90e59a..HEAD
git -C G:/test/work/upstream/telegraf diff --stat 993e852..HEAD
git -C G:/test/work/upstream/telegraf diff --stat d90e59a..HEAD
git -C G:/test/work/upstream/telegraf diff --stat 993e852..HEAD -- go.mod go.sum
```

Results:

- Working tree: clean (0 lines from `status --porcelain=v1`), re-checked after all test runs: still clean.
- `HEAD`: `a3eee3547c098cbbbf25f93083385ab1f5c80953` — matches the commit under verification.
- Branch: `osa/osa-t08`.
- Commits since base `d90e59a`: `993e852 feat(inputs.mqtt_consumer): support MQTT 5 user properties`, `a3eee35 fix(inputs.mqtt_consumer): harden MQTT 5 session recovery and shutdown`.
- `993e852..HEAD` (review fixes): 5 files, all under `plugins/inputs/mqtt_consumer/` (README.md +55/-, mqtt_consumer.go +85/-, mqtt_consumer_test.go +1007/-, mqtt_v5.go +717/-, sample.conf +37/-); `go.mod`/`go.sum` untouched.
- Total `d90e59a..HEAD`: same 5 files, all under `plugins/inputs/mqtt_consumer/`; `go.mod`/`go.sum` untouched.

## 2. Issue #11258 re-check (read-only)

Commands and results:

- `gh api repos/influxdata/telegraf/issues/11258 --jq '{state,assignees:[.assignees[].login],title,comments,created_at,updated_at,closed_at,pull_request}'`
  → `{"assignees":[],"closed_at":null,"comments":10,"created_at":"2022-06-06T10:49:20Z","pull_request":null,"state":"open","title":"MQTT Consumer: Support Reading User-Properties","updated_at":"2026-02-05T07:48:14Z"}`
- `gh api repos/influxdata/telegraf/issues/11258/timeline --paginate --jq '.[] | select(.event=="cross-referenced" or .event=="connected" or .event=="referenced") | {event,source}'`
  → no output: no linked/cross-referenced/connected PR events.
- `gh api repos/influxdata/telegraf/issues/11258/comments --paginate`
  → 10 comments from reimda, Hipska, serroba, powersj, NorbNorb, Andreas-strg; discussion only, none claims the issue; references output-side issue #12526 (separate).
- `gh search prs --repo influxdata/telegraf "mqtt consumer user properties" --json number,title,state` → `[]`
- `gh search prs --repo influxdata/telegraf "user_properties" --json number,title,state` → `[{"number":12678,"state":"merged","title":"feat(outputs.mqtt): add support for MQTT 5 publish properties"}]` (output plugin, unrelated input-side task)
- `gh search prs --repo influxdata/telegraf "MQTT 5" --json number,title,state` → PR #20089 (open, outputs.mqtt last will, unrelated), PR #12678 (merged, output plugin)

Conclusion: issue still open, unassigned, no linked or competing input-side PR. No upstream state modified.

## 3. Focused checks

Environment: Windows 11, Git Bash, Go 1.27.5, golangci-lint 2.15.0 at `G:/test/work/tools/bin/golangci-lint.exe`; module env `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod`.

1. `go test -short -count=1 ./plugins/inputs/mqtt_consumer/`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 3.648s` (exit 0)

2. `go test -short -count=3 ./plugins/inputs/mqtt_consumer/`
   → `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 7.759s` (exit 0)

3. `go test -short -count=1 -v ./plugins/inputs/mqtt_consumer/ -run 'TestTopicMatching|TestMQTTv5RejectedDeliveryRecovery|TestMQTTv5Saturated|TestMQTTv5SubscriptionErrors|TestMQTTv5SessionPresentFilters|TestMQTTv5ConnectErrorClassification|TestProtocolVersionSelection|TestUserPropertiesAsTagsMultiMetricAndPrecedence|TestMQTTv5AckErrorAndLateCompletion|TestMQTTv5RecoverSessionIgnoresStaleConnection|TestV5Config|TestProtocolValidation'`
   → exit 0; all matched tests PASS:
   - `TestProtocolValidation` (8 subtests)
   - `TestV5Config`
   - `TestTopicMatching`
   - `TestMQTTv5RejectedDeliveryRecovery` (`qos1`, `qos2`)
   - `TestMQTTv5SaturatedShutdown`
   - `TestMQTTv5SubscriptionErrors` (denied initial, missing SUBACK initial, transient after reconnect retried, denied after reconnect not retried)
   - `TestMQTTv5SessionPresentFilters`
   - `TestMQTTv5ConnectErrorClassification` (server_unavailable retriable, server_busy retriable, bad_username_or_password non-retriable, not_authorized non-retriable, mixed refusal+network retriable)
   - `TestProtocolVersionSelection` (default leaves library default, explicit 3.1.1 disables fallback to 3.1)
   - `TestUserPropertiesAsTagsMultiMetricAndPrecedence` (all metrics, topic tag overridden by property, topic_parsing overrides property)
   - `TestMQTTv5AckErrorAndLateCompletion`
   - `TestMQTTv5RecoverSessionIgnoresStaleConnection`
   - `TestMQTTv5SaturatedConnectionLoss`

4. `go vet ./plugins/inputs/mqtt_consumer/` → exit 0, no output.

5. `gofmt -l plugins/inputs/mqtt_consumer/` → no output (exit 0).

6. `/g/test/work/tools/bin/golangci-lint.exe run ./plugins/inputs/mqtt_consumer/...` → `0 issues.` (exit 0).

7. README / sample.conf sync (read-only Python check of embedded ` ```toml @sample.conf ` block vs `sample.conf`) → `sample block matches: True`.

Note: `-short` skips the pre-existing Docker/testcontainers integration tests in the package, as in round 1.

## 4. Diff review of `993e852..HEAD` (brief)

Confirmed the review-fix commit addresses each round-1 finding and the added tests exercise the corresponding paths:

- Recovery: `TestMQTTv5RejectedDeliveryRecovery` (QoS 1 and QoS 2 rejection, redelivery/recovery path), `TestMQTTv5AckErrorAndLateCompletion`, `TestMQTTv5RecoverSessionIgnoresStaleConnection`. `onDelivered` now releases `messagesMutex` before handling delivery and triggers `RecoverSession` only for rejected persistent-session QoS>0 messages; non-persistent/3.1.1 behavior unchanged.
- Shutdown / saturation: `TestMQTTv5SaturatedShutdown`, `TestMQTTv5SaturatedConnectionLoss`. `Stop` cancels before disconnecting; `onMessage` slot acquisition selects on plugin context and v5 message `Done()`; `mqtt_v5.go` adds per-connection generations, a generation pinger, bounded attempt close, and controlled reconnect loop.
- Subscription failures: `TestMQTTv5SubscriptionErrors` (denied initial non-retriable, missing SUBACK initial retriable, transient retry after reconnect, denied after reconnect not retried). v3 `onConnect` still records the same accumulator error and does not fail startup.
- Resumed sessions / filters: `TestTopicMatching` (wildcards, `$share`, `$` rule), `TestMQTTv5SessionPresentFilters` (Session Present true, old queued topic ignored/acked, new wildcard topic delivered/acked). Adapter stores routes from `AddRoute`/`SubscribeMultiple`; unmatched v5 messages are ignored and acked in persistent/manual-ack mode.
- Retry classification / schemes / keepalive: `TestMQTTv5ConnectErrorClassification`, plus config tests asserting negative/fractional/out-of-range keepalive rejection, zero keepalive accepted, and `http` scheme rejected at `Init`; Receive Maximum test asserts `ReceiveMaximum == max_undelivered_messages` (uint16(1) case at test line ~2719).
- Explicit 3.1.1: `TestProtocolVersionSelection` asserts `SetProtocolVersion(4)` only when `protocol = "3.1.1"` is explicitly set; `createOpts` change is additive, leaving default behavior unchanged. Full package tests (including existing v3 unit tests) pass.

Docs updated in README.md/sample.conf (3.1.1 fallback note, user-property precedence/multi-metric, keepalive v5 semantics, Receive Maximum, persistent-session re-subscription/ignored topics, converter `unix_ns` note) and remain in sync.

## 5. Gaps / not verified

- Race detector not run (local gcc cannot build the race runtime on this machine, per dev report).
- Docker/testcontainers integration tests and real Mosquitto MQTT v5 interoperability not run (no Docker/mosquitto; `-short` skips them). v5 recovery/reconnect/shutdown/filter behavior validated against the in-process scripted broker only.
- Full-repo `go test ./...`, `make lint`, and markdownlint not run; lint scoped to `./plugins/inputs/mqtt_consumer/...` as requested.

## 6. File modification statement

No tracked files in `G:/test/work/upstream/telegraf` were modified; `git status --porcelain=v1` was empty before and after all checks. No upstream GitHub state was modified. The only file written is `G:/test/opensourceaid/ops/evidence/osa-t08/tests-round2.md`.
