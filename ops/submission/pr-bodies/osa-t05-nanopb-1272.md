## Summary

On decode failure, `pb_decode_s()` and `pb_decode_walk_reuse()` release a partially decoded message. When a decode is already active (nested `pb_decode()` from a callback), calling `pb_release_s()` directly allocates a second full walk stack buffer on the C stack (`PB_RELEASE_INITIAL_STACKSIZE`), in addition to the active decode walk state.

Fixes #1272

## Changes

- `src/pb_decode.c`: added `pb_release_on_decode_error(ctx, msgdesc, dest_struct, struct_size)`.
  - If `ctx->walk_state` is an active decode walk state for this context, the release walk reuses it instead of allocating a new state/buffer. The helper saves/restores the whole `pb_field_iter_t` snapshot and state flags, and raises the depth baseline only when the active depth is zero so `pb_walk()` returns at the destination boundary instead of continuing into the parent message.
  - If the active state cannot finish the release (nesting limit or stack budget), it falls back to standalone `pb_release_s()`.
- `pb_decode_s()`: the delimited + `PB_DECODE_NOINIT` open-substream failure path (cfacb28) now calls the helper instead of `pb_release_s()` directly.
- `pb_decode_walk_reuse()`: the failure release block uses the same helper. If setting defaults fails, the destination was never initialized and is not released.
- `tests/mem_release`: added `RepeatedMessage.tail` and tests for:
  - a handled inner delimited NOINIT failure (invalid length prefix) preserving parent fields and the callback iterator (`tail = "B"`, tag before/after), while releasing the destination;
  - cleanup of a nested destination under a limited nesting budget (`max_depth = 1`), no leaks;
  - nested body error after a string allocation at `max_depth = 2`, no leaks;
  - defaults failure at the nesting limit with a sentinel allocation in the destination: the sentinel is not passed to the allocator;
  - a `ctx->field_callback` for an unknown field keeping its synthetic tag/type after handling a failing nested decode.

## Verification

- Windows, MinGW GCC 6.3, SCons (temporary local SConstruct tool selection, not part of the patch): 15 test targets passed (exit 0): `mem_release`, `decode_unittests`, `common_unittests`, `alltypes`, `alltypes_pointer`, `alltypes_callback`, `oneof`, `oneof_callback`, `callbacks`, `extensions`, `fixed_count`, `stackusage`, `io_errors_pointers`, `recursive_proto`, `regression`.
- Compile-only checks with `-Wall -Werror`: `PB_NO_MALLOC=1`, `PB_NO_FUNCTION_POINTERS=1` and default configuration all pass.
- The full `fuzztest` and `codestyle` targets were not run locally.

## Notes

- Developed with AI assistance (Claude Code); I have reviewed and tested the change and will answer review comments.
- PR #1265 adds another `pb_release_s()` failure path (substream close failure); once merged it can call `pb_release_on_decode_error()` as well.
