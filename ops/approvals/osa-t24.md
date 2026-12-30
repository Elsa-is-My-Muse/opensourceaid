# Approval checklist — osa-t24

**Status: SUBMITTED — PR https://github.com/wasm-micro-runtime/wasm-micro-runtime/pull/5361 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | wasm-micro-runtime/wasm-micro-runtime |
| Upstream issue | https://github.com/wasm-micro-runtime/wasm-micro-runtime/issues/5358 |
| Task | osa-t24 — quiet signalling NaN in scalar f32/f64 rounding ops |
| Branch / commit | `osa/osa-t24` at `462ef1fb` (base `e2666d71`), local clone `G:\test\work\upstream\wasm-micro-runtime`; fork branch `Elsa-is-My-Muse:fix/interp-snan-rounding` |
| Diff scope | 9 files (2 interpreter C files, unit gtest suite, ba-issues fixture/config) +460/-16 |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t24/review.md`) with coverage-claim caveat |
| Upstream PR | https://github.com/wasm-micro-runtime/wasm-micro-runtime/pull/5361 (OPEN) |
| Test evidence | `ops/evidence/osa-t24/tests.md`, `dev-report.md` |

## Summary of the patch

- Added `DEF_OP_MATH_QUIET` for scalar f32/f64 ceil/floor/trunc/nearest in classic and fast interpreters so NaN inputs return arithmetic quiet NaN; abs/sqrt keep `DEF_OP_MATH`.
- Added `float-rounding-nan` unit gtest suite and `ba-issues` issue-5358 fixture/config classic/fast/AOT.

## Verification

- WSL Ubuntu 22.04 GCC 11.4: baseline sNaN vs fixed quiet NaN for all 8 ops in both modes; unit 10/10 both modes; ba-issues 3/3 classic/fast/AOT with ASAN red/green.
- Caveat: ba-issues classic label runs fast interpreter in default build; separate Release builds provide classic evidence; -O0 unit passes baseline; XIP aot_intrinsic out of scope.

## Follow-up

- Track https://github.com/wasm-micro-runtime/wasm-micro-runtime/pull/5361; update `data/contributions.json` status when merged/closed.
