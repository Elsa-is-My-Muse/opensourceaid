# osa-t05 — resolution of Codex review findings

Upstream: nanopb/nanopb #1272 · branch `osa/osa-t05` · amended commit `a82610c` (base `87bc907`)

## Round 1 findings (first review)

### 1. High — nested release freed unrelated fields of the outer message at depth zero

Fixed. `pb_release_on_decode_error()` now raises the walk depth baseline by one before running the
release walk (`state->depth += 1`, then `-= 1` after), mirroring `pb_decode_walk_reuse()`. With a
positive baseline, `pb_walk()` returns at the destination boundary instead of continuing into the
parent message's fields. The helper also saves and restores `state->iter.pdata` (the
`iter.submsg_desc`) in addition to `iter.pData` and `state->flags`, so the parent iterator is intact
after a nested, handled failure.

Regression: `test_NestedDelimitedNoinitError()` in `tests/mem_release/mem_release.c` (with
`optional string tail = 3 [(nanopb).type = FT_POINTER]` added to `RepeatedMessage`): outer message
`08 01 1A 01 42 12 01 10` populates `tail = "B"` before the callback field; the callback runs a
delimited + `PB_DECODE_NOINIT` decode that fails on the length prefix and returns `true` (handled).
Asserts: outer decode succeeds, `tail == "B"`, `subs` field tag is unchanged before/after the inner
call, the destination's earlier `dynamic_str` was released, only the outer `tail` allocation remains,
and releasing the outer message brings the allocator count to zero. Failed on `28c8ef1` at the
`tag_after` check (and `tail` was lost).

### 2. High — limited nesting budget prevented cleanup and leaked allocations

Fixed. The helper checks the boolean result of `pb_walk()`. If the active walk state could not finish
the release (e.g. `max_depth` reached at the raised baseline, or insufficient stack budget), it falls
back to standalone `pb_release_s(ctx, msgdesc, dest_struct, struct_size)`, which releases the
destination with its own independent depth/stack budget. Partially released fields are NULL (release
walk frees and nulls pointer fields), so the fallback completes the remaining cleanup.

Regression: `test_NestedDelimitedNoinitLimitedDepth()` decodes a delimited `SubMessage` with
`dynamic_submsg[0].dynamic_str = "A"` (2 allocations), then runs the same nested-failure callback with
the outer walk state's `max_depth` temporarily limited to 1 (emulating `PB_MESSAGE_NESTING_MAX=1`).
Asserts inner decode fails, outer decode fails, `dest.dynamic_submsg == NULL`/count 0 and allocator
count 0. Additional local probe compiled with `-DPB_MESSAGE_NESTING_MAX=1`: before (`28c8ef1`)
`allocs=2, dest_count=1` (leak, exit 1); after (`a82610c`) `allocs=0, dest_count=0` (exit 0).

### 3. Medium — test could not detect a return to standalone release; TEST inside callback

Fixed. The callback no longer uses `TEST`; it records `inner_result`, `tag_before`, `tag_after` and
its return value in a context struct and the outer test asserts on them. The tests check parent state
(`tail` preserved) and allocate later in the parent, so a release walk that enters the parent is
detected. The limited-depth test covers the standalone fallback path (reuse cannot complete).

## Verification (commit `a82610c`)

```
# Windows/MinGW GCC 6.3, temporary local SConstruct tool tweak (reverted, not in commit)
scons ... build/mem_release build/decode_unittests build/common_unittests build/alltypes \
  build/alltypes_pointer build/alltypes_callback build/oneof build/oneof_callback build/callbacks \
  build/extensions build/fixed_count build/stackusage build/io_errors_pointers \
  build/recursive_proto build/regression
# exit 0, 93 [ OK ] checks

# PB_MESSAGE_NESTING_MAX=1 probe (tests/../mem_release.pb.c + src/*.c, gcc -DPB_MESSAGE_NESTING_MAX=1)
old 28c8ef1: inner=0 outer_ok=0 dest_count=1 allocs=2   (FAIL)
new a82610c: inner=0 outer_ok=0 dest_count=0 allocs=0   (PASS)
```

Full fuzztest/codestyle targets were not run (runtime / analyzer availability on this host).
