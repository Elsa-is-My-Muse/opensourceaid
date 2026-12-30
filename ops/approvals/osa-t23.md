# Approval checklist — osa-t23

**Status: SUBMITTED — PR https://github.com/eclipse-paho/paho.mqtt.c/pull/1788 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | eclipse-paho/paho.mqtt.c |
| Upstream issue | https://github.com/eclipse-paho/paho.mqtt.c/issues/1776 |
| Task | osa-t23 — MQTTAsync_disconnect completes up to ~3s late due to 3s checkTimeouts throttle |
| Branch / commit | `osa/osa-t23` at `5a6bfd37` (parent `f1d13743`, base `d9771238`), local clone `G:\test\work\upstream\paho.mqtt.c-t23`; fork branch `Elsa-is-My-Muse:fix/async-disconnect-timeout` |
| Diff scope | `src/MQTTAsyncUtils.c` (+90/-...), `test/test_issue1776.c` (new), `test/CMakeLists.txt`, `test/test_issue1541.c` — 4 files |
| Developer | developer-3 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (deadline reference, test bounds, data races), round 2: **APPROVE** on `5a6bfd37` (`ops/evidence/osa-t23/review-round2.md`) |
| Upstream PR | https://github.com/eclipse-paho/paho.mqtt.c/pull/1788 (OPEN) |
| Test evidence | `ops/evidence/osa-t23/tests.md`, `tests-round2.md`, `dev-report.md` |

## Summary of the patch

- `MQTTAsync_checkTimeouts()` returns the send-thread wait; pending disconnects checked every scan, earliest deadline measured from one reference and wait recomputed after scan, timeouts checked between 10-command batches; connect/reconnect schedule unchanged.
- New `test_issue1776` tests cover withheld-PUBACK timeout, PUBACK-at-500ms prompt completion, and two-client staggered deadlines with lower/upper bounds, required PUBACK send, and mutex-protected state.

## Verification

- Final commit `5a6bfd37`: WSL GCC 11.4 shared+static Debug builds warning-free; tests 1–3 pass 10/10 + 6/6 test-3 runs (3501 ms, 501 ms; 1200–1203/300–302 ms); fail on base and round-1 when expected; ctest 122/122 + 24/24.
- Not run: Windows, SSL/WebSocket, full 542-test suite.
- Commit trailers: Signed-off-by matching author/committer + Assisted-by; no AI Co-Authored-By.

## Human prerequisite before merge

- Eclipse ECA signed by human with matching email, GitHub account linked, human verification of AI-assisted change.

## Follow-up

- Track https://github.com/eclipse-paho/paho.mqtt.c/pull/1788; update `data/contributions.json` status when merged/closed.
