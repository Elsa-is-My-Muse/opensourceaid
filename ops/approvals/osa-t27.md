# Approval checklist — osa-t27

**Status: SUBMITTED — PR https://github.com/FujiNetWIFI/fujinet-firmware/pull/2969 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | FujiNetWIFI/fujinet-firmware |
| Upstream issue | https://github.com/FujiNetWIFI/fujinet-firmware/issues/2952 |
| Task | osa-t27 — FTPS uploads lose data in mg_tls_send |
| Branch / commit | `osa/osa-t27` at `cd848641` (base `312685c91`), local clone `G:\test\work\upstream\fujinet-firmware`; fork branch `Elsa-is-My-Muse:fix/mg-tls-send-partial-write` |
| Diff scope | `components_pc/mongoose/mongoose.c` (+16/-6), `components_pc/README.md` (+1/-1) — 2 files |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t27/review.md`) |
| Upstream PR | https://github.com/FujiNetWIFI/fujinet-firmware/pull/2969 (OPEN) |
| Test evidence | `ops/evidence/osa-t27/tests.md`, `dev-report.md` |

## Summary of the patch

- `mg_tls_send()` clamps mbedTLS writes to `mbedtls_ssl_get_max_out_record_payload()` so accepted bytes match the return count and the remainder is retried; returns `MG_IO_ERR` on hard flush error; README note added.

## Verification

- WSL Ubuntu 22.04 mbedTLS 3.6.8: small-buffer 3,000,000-byte upload baseline 982,980 bytes 3/3 fails; fixed 5/5 exact 3,000,000 bytes; default 8/8; mongoose/policy ctests 7/7; host build clean. Unrelated pre-existing GCC 11 -Werror full-suite failures noted.

## Follow-up

- Track https://github.com/FujiNetWIFI/fujinet-firmware/pull/2969; update `data/contributions.json` status when merged/closed.
