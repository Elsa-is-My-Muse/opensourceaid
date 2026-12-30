# osa-t05 — resolution of Codex review findings

Upstream: nanopb/nanopb #1272 · branch `osa/osa-t05` · amended commit `cfc6186` (base `87bc907`)

## Round 1 findings (first review, on `28c8ef1`)

1. **High — nested release freed unrelated fields of the outer message at depth zero.** Fixed:
   `pb_release_on_decode_error()` raises a positive depth baseline before `pb_walk()` (so the walk returns at
   the destination boundary instead of continuing into the parent). Regression:
   `test_NestedDelimitedNoinitError()` (`RepeatedMessage.tail = "B"` populated before the callback field; a
   handled inner failure must keep `tail`, the field tag and the allocator state intact).
2. **High — limited nesting budget prevented cleanup and leaked allocations.** Fixed: the helper checks
   `pb_walk()`'s boolean result and falls back to standalone `pb_release_s()` when the active state cannot
   finish the release. Regression: `test_NestedDelimitedNoinitLimitedDepth()` (walk `max_depth = 1`,
   destination preloaded with 2 allocations -> zero leaks); plus a local `-DPB_MESSAGE_NESTING_MAX=1` probe
   (`28c8ef1`: 2 allocations left; fixed: 0).
3. **Medium — tests could not detect those regressions.** Fixed: callback records results/tags; parent state
   and allocator counts are asserted.

## Round 2 findings (second review, static, on `a82610c`)

### 1. High — standalone fallback could release an uninitialized destination

When `PB_DECODE_CTX_FLAG_NOINIT` is not set and the defaults walk fails (e.g. nesting limit reached before
entering the destination), no field has been initialized and the decode body is skipped. The fallback
`pb_release_s()` could then hand an untouched pointer to the allocator. The top-level path already skips
release in that situation.

Fixed: `pb_decode_walk_reuse()` tracks `initialized` (under `#if !PB_NO_MALLOC`); when the defaults walk
fails it clears `initialized` and skips `pb_release_on_decode_error()`, restoring the caller's state as
before. Release still runs after a failed decode body and for NOINIT.

Regression: `test_NestedDecodeDefaultsFailureNoRelease()` — ordinary nested decode with `max_depth = 1`
(defaults fail), destination holds a sentinel heap allocation; asserts the inner decode fails, the callback
ran, the sentinel is still allocated and unchanged, then frees it. Fails on `a82610c`
(`get_alloc_count() == 1`).

### 2. Medium — unknown-field callback lost its synthetic tag/type

A `ctx->field_callback` handling an unknown field uses a synthetic iterator (tag/type set, `index ==
field_count`). The frame-restore path reloaded that index as end-of-message, clearing tag/type, and the
helper only restored `pData`/`submsg_desc`.

Fixed: the helper saves and restores the whole `pb_field_iter_t` snapshot (`pb_field_iter_t orig_iter =
state->iter; ... state->iter = orig_iter;`).

Regression: `test_NestedDecodeUnknownFieldCallback()` — outer message `08 01 22 02 10 0A` has unknown field
4 handled by `ctx->field_callback`; the callback runs a failing nested delimited NOINIT decode and asserts
`tag` (4) and `type` are unchanged before/after while the destination is released.
(Gated by `#if !PB_NO_CONTEXT_FIELD_CALLBACK`.)

### 3. Medium — double depth increment forced avoidable fallback

`pb_decode_walk_reuse()` already raised the starting depth; the helper added another level, so at
`max_depth = 2` a reuse-path release could not enter the destination and fell back to the separate stack
buffer.

Fixed: the helper raises the depth baseline only when `state->depth == 0` (restoring it to 0 afterwards).
On the reuse path (`depth >= 1`) the baseline is left unchanged, matching the decode walk's budget; on the
`pb_decode_s()` delimited-failure path from a root callback (depth 0) the boundary baseline is still set.

Regression: `test_NestedDecodeBodyErrorLimitedDepth()` — nested body error after a string allocation at
`max_depth = 2`; destination released, zero allocations.

### 4. Low — limited-depth test assertion order; callback-executed check

Fixed: `test_NestedDelimitedNoinitLimitedDepth()` checks `inner_result` after the outer decode and asserts
`tag_before`/callback execution. (A test allocator that distinguishes reuse from standalone by callback
identity was not added; the reuse path is covered by the depth-zero/tag/tail assertions, the fallback path
by the limited-depth allocation assertions.)

## Verification (commit `cfc6186`)

```
# 15 scons targets on Windows/MinGW GCC 6.3 (temporary local SConstruct tool tweak, reverted, not committed):
# mem_release decode_unittests common_unittests alltypes alltypes_pointer alltypes_callback
# oneof oneof_callback callbacks extensions fixed_count stackusage io_errors_pointers
# recursive_proto regression
exit 0, 93 [ OK ] checks

# -DPB_MESSAGE_NESTING_MAX=1 probe (gcc, src/*.c + generated mem_release.pb.c)
old 28c8ef1: inner=0 outer_ok=0 dest_count=1 allocs=2   FAIL
new cfc6186: inner=0 outer_ok=0 dest_count=0 allocs=0   PASS

# compile-only checks with -Wall -Werror
PB_NO_MALLOC=1: OK    PB_NO_FUNCTION_POINTERS=1: OK    default: OK
```

Full fuzztest/codestyle targets were not run (runtime/analyzer availability on this host).
