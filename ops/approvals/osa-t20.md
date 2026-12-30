# Approval checklist — osa-t20

**Status: SUBMITTED — PR https://github.com/contiki-ng/contiki-ng/pull/3388 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | contiki-ng/contiki-ng |
| Upstream issue | https://github.com/contiki-ng/contiki-ng/issues/3326 |
| Task | osa-t20 — Fix build with SICSLOWPAN_COMPRESSION_IPV6 (no compression) |
| Branch / commit | `osa/osa-t20` at `9dd10423` (parent `32df0757`; base `3381f7fdf`), local clone `G:\test\work\upstream\contiki-ng`; fork branch `Elsa-is-My-Muse:sicslowpan-ipv6-compression-build` |
| Diff scope | `os/net/ipv6/sicslowpan.c` (+7/-3), `tests/01-compile-base/Makefile` (+2) — 2 files, 9 insertions / 3 deletions |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (unused `frag_size` with IPV6+FRAG=0), round 2: **APPROVE** on `9dd10423` (`ops/evidence/osa-t20/review-round2.md`) |
| Upstream PR | https://github.com/contiki-ng/contiki-ng/pull/3388 (OPEN) |
| Test evidence | `ops/evidence/osa-t20/tests.md`, `tests-round2.md`, `dev-report.md` |

## Summary of the patch

- Guards the IPHC decode branch in `sicslowpan.c input()` with `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` matching decoder definition/output; guards `frag_size` declaration with `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`.
- Adds compile-base CI entries for `rpl-udp/native` with `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` (default frag and `SICSLOWPAN_CONF_FRAG=0`).

## Verification

- WSL Ubuntu 22.04 GCC 11.4 + Clang 14: 9 native build variants pass with 0 warnings; both compile-base rules pass; sicslowpan packet test 72/72; base/commit-1 red checks reproduce both failures.
- Issue #3326 open/unassigned/0 comments/no competing PR; no AI policy clause; full CI/ARM/Cooja/runtime link test not run locally.

## Follow-up

- Track https://github.com/contiki-ng/contiki-ng/pull/3388 for maintainer feedback; update `data/contributions.json` status when merged/closed.
