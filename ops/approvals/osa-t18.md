# Approval checklist — osa-t18

**Status: SUBMITTED — PR https://github.com/eclipse-paho/paho.mqtt.c/pull/1786 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | eclipse-paho/paho.mqtt.c |
| Upstream issue | https://github.com/eclipse-paho/paho.mqtt.c/issues/1677 |
| Task | osa-t18 — Reject wildcard characters (+/#) in PUBLISH topic names (MQTT-3.3.2-2) |
| Branch / commit | `osa/osa-t18` at `dd2a8893` (base `d9771238`), local clone `G:\test\work\upstream\paho.mqtt.c`; fork branch `Elsa-is-My-Muse:fix/reject-publish-wildcards` |
| Diff scope | 12 files under `src/` and `test/` (+1547/-18) |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: rounds 1–2 REQUEST CHANGES (fixed), round 3: **APPROVE** (`ops/evidence/osa-t18/review-round3.md`) |
| Upstream PR | https://github.com/eclipse-paho/paho.mqtt.c/pull/1786 (OPEN) |
| Test evidence | `ops/evidence/osa-t18/tests.md`, `dev-report.md` |

## Summary of the patch

- Parser/serializer/API validation rejects `+`/`#` in PUBLISH topic names per MQTT-3.3.2-2 / MQTT-4.7.1-1; zero-length MQTT 5 alias topics remain accepted.
- Restored persisted offline QoS1/2 wildcard commands are discarded before protocol exchange and unpersisted by their original stored key (including cross-version `c-`/`c5-` keys), freeing once and calling failure callbacks without disconnecting.
- Tests cover malformed packets, unit serializer/API/alias cases, broker round trips, persisted wildcard recovery same/cross-version, and CONNACK `sessionPresent` resumption.

## Verification

- Final commit `dd2a8893`: 31/31 focused, 14/14 issue1677 (parallel ctest -j6), 32/32 persistence+issue1746, 70/70 test4/45/10/11, 44/44 test1/2+conformance, HIGH_PERFORMANCE checks; new cross-version test fails on prior commit.
- Not run locally: full suite, native Windows, TLS.
- Commit trailers: `Signed-off-by: Elsa-is-My-Muse <chenkanghao001@outlook.com>`, `Assisted-by: Claude Code (deepseek-flash[1m])`, no AI Co-Authored-By.

## Human prerequisite before merge

- Eclipse ECA must be signed by the human contributor with matching email and GitHub account linked; human review/verification of code and disclosure. PR body and template note this.

## Follow-up

- Track https://github.com/eclipse-paho/paho.mqtt.c/pull/1786 for maintainer/ECA feedback; update `data/contributions.json` status when merged/closed.
