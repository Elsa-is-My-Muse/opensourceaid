# Approval checklist — osa-t05

**Status: SUBMITTED — PR https://github.com/nanopb/nanopb/pull/1278 opened 2026-12-30 (owner approved all operations).

| Field | Value |
| --- | --- |
| Upstream repo | nanopb/nanopb |
| Upstream issue | https://github.com/nanopb/nanopb/issues/1272 |
| Task | osa-t05 — reuse active walk state when releasing allocations on decode error (avoid excess stack usage) |
| Branch / commit | `osa/osa-t05` at `cfc6186` (base `87bc907`), local clone `G:\test\work\upstream\nanopb`; fork branch `Elsa-is-My-Muse:fix/decode-error-release-reuse-walk-state` |
| Diff scope | `src/pb_decode.c`, `tests/mem_release/mem_release.c`, `tests/mem_release/mem_release.proto` — 3 files, 335 insertions / 12 deletions |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: rounds 1–2 REQUEST_CHANGES (all fixed), round 3: **APPROVE** (`ops/evidence/osa-t05/review.md`) |
| Upstream PR | https://github.com/nanopb/nanopb/pull/1278 (OPEN, mergeable) |
| Test evidence | `ops/evidence/osa-t05/tests.md`, `ops/evidence/osa-t05/resolution.md` |

## Summary of the patch

- `pb_release_on_decode_error()`: when `ctx->walk_state` is an active decode state for the same context, the
  release walk reuses it (saving/restoring the full `pb_field_iter_t` snapshot and flags, raising the depth
  baseline only when depth is 0 so `pb_walk()` returns at the destination boundary). If the active state
  cannot finish (nesting/stack budget), falls back to standalone `pb_release_s()`.
- `pb_decode_s()` delimited + `PB_DECODE_NOINIT` open-substream failure path and `pb_decode_walk_reuse()`'s
  failure block use the helper; if setting defaults fails in reuse, the uninitialized destination is not
  released.
- Tests cover parent-field/tag preservation, limited nesting cleanup, nested body error at depth limit,
  defaults-failure sentinel not released, and unknown-field callback iterator preservation.

## Verification

- 15 SCons targets passed on Windows/MinGW GCC 6.3 (exit 0, 93 `[ OK ]` checks); `-DPB_MESSAGE_NESTING_MAX=1`
  probe passes on the patch (leaked 2 allocations on the previous revision); compile checks with
  `-Wall -Werror` for `PB_NO_MALLOC=1`, `PB_NO_FUNCTION_POINTERS=1` and default.
- Full fuzztest/codestyle targets not run locally.

## Follow-up

- Track https://github.com/nanopb/nanopb/pull/1278 for maintainer feedback; update
  `data/contributions.json` status when merged/closed.
- Optional reviewer note: a test allocator could explicitly distinguish reuse vs standalone cleanup.
- PR #1265 (open) adds another release path that can reuse the same helper once merged.
