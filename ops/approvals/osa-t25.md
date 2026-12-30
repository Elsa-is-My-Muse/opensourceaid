# Approval checklist — osa-t25

**Status: SUBMITTED — PR https://github.com/FreeRTOS/FreeRTOS-Plus-TCP/pull/1446 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | FreeRTOS/FreeRTOS-Plus-TCP |
| Upstream issue | https://github.com/FreeRTOS/FreeRTOS-Plus-TCP/issues/1440 |
| Task | osa-t25 — accept ACK+FIN in eSYN_RECEIVED instead of resetting |
| Branch / commit | `osa/osa-t25` at `3493375b` (parent `7cf344b8`; base `4765f192`), local clone `G:\test\work\upstream\FreeRTOS-Plus-TCP`; fork branch `Elsa-is-My-Muse:fix/ack-fin-esyn-received` |
| Diff scope | `source/FreeRTOS_TCP_State_Handling.c`, `test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c` (+573/-66) |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (FIN gap accepted due receive sequence overwrite), round 2: **APPROVE** on `3493375b` (`ops/evidence/osa-t25/review-round2.md`) |
| Upstream PR | https://github.com/FreeRTOS/FreeRTOS-Plus-TCP/pull/1446 (OPEN) |
| Test evidence | `ops/evidence/osa-t25/tests.md`, `tests-round2.md`, `dev-report.md` |

## Summary of the patch

- `prvHandleSynReceived()` accepts passive `ACK|FIN` in `eSYN_RECEIVED`, moves to ESTABLISHED, and processes FIN via shared `prvHandleFinReceived()` extracted from established handling; preserves prior receive sequence and only accepts FIN at exact position (gaps rejected with ACK and no FIN).
- 8 new CMock tests including sequence-gap cases and network-order ACK fixtures.

## Verification

- Final commit `3493375b`: State_Handling 65/65, full ctest 60/60, ASan/UBSan 65/65; gap tests fail on baseline/attempt1; all new lines/branches covered; aggregate branch coverage 99.45% (pre-existing environment gap).
- Scope: passive ACK+FIN only; SYN|ACK|FIN in eCONNECT_SYN remains reset; PR #1444 overlap noted for coordination.

## Follow-up

- Track https://github.com/FreeRTOS/FreeRTOS-Plus-TCP/pull/1446; update `data/contributions.json` status when merged/closed.
