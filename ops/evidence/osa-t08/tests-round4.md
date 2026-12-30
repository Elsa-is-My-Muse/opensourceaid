# Round 4 independent verification of osa-t08 (influxdata/telegraf issue #11258)

**Verdict — PASS**

Verified commit `0ec2b3ba3e4e8b0c1a8224a4e76949d1d69c4dbb` on branch `osa/osa-t08` (parent `4e2042e20ada939b500c8541b957d1295716c424`, base `d90e59a`) in `G:/test/work/upstream/telegraf`.

## 1. Repository state

- `git status --porcelain` -> empty (working tree clean), both before and after test runs.
- `git rev-parse HEAD` -> `0ec2b3ba3e4e8b0c1a8224a4e76949d1d69c4dbb` (matches commit under verification).
- `git branch --show-current` -> `osa/osa-t08`.
- `git show --stat --oneline HEAD` -> `fix(inputs.mqtt_consumer): bound shutdown drain and proxy recovery`; 3 files changed, all under `plugins/inputs/mqtt_consumer/` (`mqtt_consumer.go`, `mqtt_consumer_test.go`, `mqtt_v5_transport.go`). No tracked files outside the plugin are modified.

## 2. Issue #11258 re-check (gh api, 2026-12-31)

- `gh api repos/influxdata/telegraf/issues/11258` -> `state: open`, `assignees: []`, `comments: 10`, labels `help wanted`, `feature request`, `area/mqtt`, `size/m`, updated `2026-02-05T07:48:14Z` (latest comment "Push :)" by Andreas-strg, discussion only; no claim of ownership).
- `gh api repos/influxdata/telegraf/issues/11258/comments --paginate` -> same 10 discussion comments as previously recorded; no implementation claim, no linked solution. One comment mentions PR #11284 ("Add support for MQTT protocol version 5") for the output plugin; further check: PR #11284 is `closed` (closed 2022-07-27), base `master`, title `feat(outputs.mqtt): Add support for MQTT protocol version 5` — output-side, not competing for the input plugin issue.
- Timeline PR cross-reference/connected/referenced events -> none.
- Competing PR searches:
  - `gh search prs --repo influxdata/telegraf "mqtt consumer user properties"` -> `[]`
  - `gh search prs --repo influxdata/telegraf "user_properties mqtt_consumer"` -> `[]`
  - `gh search prs --repo influxdata/telegraf "mqtt user properties input"` -> `[]`
  - `gh search prs --repo influxdata/telegraf "11258"` -> `[]`
- Issue remains open, unassigned, unclaimed, with no competing PR.

## 3. Commands run

Environment: Windows 11, Git Bash, `GOPROXY=https://goproxy.cn,direct GOFLAGS=-mod=mod`.

| Command | Result |
|---|---|
| `go test -short -count=1 ./plugins/inputs/mqtt_consumer/` | PASS — `ok github.com/influxdata/telegraf/plugins/inputs/mqtt_consumer 14.408s` (exit 0) |
| `go test -short -count=3 ./plugins/inputs/mqtt_consumer/` | PASS — `ok ... 41.446s` (exit 0) |
| `go vet ./plugins/inputs/mqtt_consumer/` | PASS — exit 0, no output |
| `gofmt -l plugins/inputs/mqtt_consumer/` | PASS — no files listed (exit 0) |
| `/g/test/work/tools/bin/golangci-lint.exe run ./plugins/inputs/mqtt_consumer/...` | PASS — `0 issues.` (exit 0) |

All required commands pass on the verified commit.

## 4. Diff inspection (`git diff 4e2042e..HEAD`)

### Source changes

- `mqtt_consumer.go`: per-message metric groups with a bounded in-flight metric window (`metricWindowSize = 64`, `metricWindow` credit channel), credit released on tracked completion; `queueMu` serializes `fence()` (stopped flag + `fenceCh`) with `enqueue()` (stopped check + non-blocking queue transfer), so no entry can be admitted after the worker's final drain; `runSubmitLoop` waits on `waitReadyOrAbort`, drains queued entries after fence until empty or abort; `Stop` branches on `ready` (failed start: immediate `abortSubmissions`, dispose pending entries without touching accumulator; successful start: fence/disconnect, wait for `submitDone` up to `stopDrainTimeout = 1s`, then abort and join); worker is joined before `run.cancel()`; `addError` no longer holds lifecycle lock across accumulator logging; pre-ready `onMessage` uses non-blocking semaphore acquisition with bounded overflow policy (drop excess QoS 0 with debug log; leave excess persistent QoS 1/2 unacked and request `RecoverSession`).
- `mqtt_v5_transport.go`: `v5TrackingDialer` passes tracking raw-socket dialer to `proxy.FromURL` (and direct path), so the proxy connection is tracked before SOCKS5/HTTP CONNECT negotiation and interruptible during a stalled tunnel; `dialProxyOrDirect` reads `all_proxy`/`ALL_PROXY`, honors `NO_PROXY`/`no_proxy` via `proxy.NewPerHost`; proxy parse/creation errors are sanitized to `invalid proxy configuration`; blank import of `plugins/common/proxy` registers HTTP/HTTPS CONNECT dialers; WebSocket default dialer routed through `dialProxyOrDirect` with tracking; TLS handshake cleanup closes tracked raw conn.

### Test coverage of round-4 findings

| Round-4 finding | New/updated test(s) | Assessment |
|---|---|---|
| High: startup rollback hangs on full metric channel | `TestMQTTv5StartupRollbackFullChannel`, `TestDefaultV3StartupRollbackFullChannel` | PASS — 101-metric PUBLISH into capacity-100 undrained channel blocks at the 64-metric window; `Stop` completes in <4s (bounded drain timeout then abort), closing the channel after Stop is safe (no surviving sender), `runMessageCount == 0`, `sem` and `entries` empty. Covers both v5 and default v3. |
| High: normal shutdown discards acknowledged messages | `TestMQTTv5NormalShutdownDrainsUnderBackpressure`, `TestDefaultV3NormalShutdownDrainsUnderBackpressure` | PASS — capacity-1 channel; message A fills it; message B's callback returns and (v5) PUBACK for B is observed; `Stop` is called immediately, then draining A/B delivers both metrics in order and Stop is bounded (<3s). Matches the review's immediate-Stop-after-second-callback sequence. |
| High: stalled HTTP CONNECT tunnel blocks reconnects | `TestMQTTv5HTTPConnectProxyStallRecovery` (plus `startTestHTTPProxy` that reads CONNECT and stalls) | PASS — attempt 2 stalls before HTTP response; proxy observes socket closure (client cancellation), connection manager exits, subsequent attempt connects/subscribes through verified TLS (implicit hostname) and delivers a metric. |
| Medium: proxy bypass ignored and malformed URL leaks credentials | `TestMQTTv5ProxyBypass`, `TestMQTTv5MalformedProxyDiagnostic`; inherited `NO_PROXY`/`no_proxy` cleared in `TestMQTTv5ProxyTLSImplicitHostnameAndStallRecovery` and the HTTP CONNECT test | PASS — subtests cover uppercase `NO_PROXY` exact host bypass, lowercase `no_proxy` CIDR bypass, and proxied default (proxy attempt count asserted); malformed credential URL yields error containing `proxy` but not the user/secret fragments. |
| Medium: pre-SUBACK QoS 0 burst blocks SUBACK | `TestMQTTv5PreSubackQoS0Burst` | PASS — `max_undelivered_messages = 1`, four QoS 0 publishes before withheld SUBACK; Start succeeds after SUBACK release, only the bounded first metric is delivered. |
| Medium: enqueue after worker's final drain | `TestConsumerRunEnqueueFenceSerialization` | PASS — 50 iterations racing `enqueue` against `fence`; asserts either accepted with exactly one entry in queue (drained) or rejected with empty queue, and that a post-fence enqueue is always rejected with empty queue; slot accounting maintained. |
| Medium: scheduling-dependent tracking assertions | `waitForRunMessage` / `runMessageCount` synchronization (`TestMQTTv5CallbackIsolationAcrossRuns`, `TestMQTTv5FailedStartupRetiresRunState`, `TestMQTTv5ForeignCompletionIgnored`, `TestOmitRetained`), added `run1.entries` empty assertion, and updated `TestMQTTv5PreReadyBlockedChannel` to accept each metric to advance the credit window | PASS — tests wait for the locked message-map state before ownership/Stop assertions; the pre-ready success path now drains and accepts all 101 metrics in order. |
| Additional round-3 note: failed-start pre-SUBACK persistent redelivery not replayed | `TestMQTTv5FailedStartupRedelivery` | PASS — persistent QoS 1 message delivered pre-SUBACK on failed first start stays unacked (no PUBACK), second run with `SessionPresent` receives redelivered message and PUBACKs on attempt 2. |

## 5. Notes and limits

- No tracked file was modified; no commit, push, PR, or upstream comment was made. Only this file was written.
- Race detector not run (known local toolchain limitation: 32-bit `cc1.exe` cannot build race runtime); real Mosquitto/Docker integration, live broker TLS/WebSocket/auth, and full-repo tests/markdownlint not run (consistent with prior rounds).
- The implementation addresses the round-4 review findings by design and the new tests exercise each reported failure sequence with bounded timeouts and synchronized assertions. No blocking issues found.
