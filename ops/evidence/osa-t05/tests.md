# Test evidence — osa-t05 — nanopb/nanopb #1272

- Task: osa-t05 — "Rework pb_decode_s() calling pb_release_s() to avoid excess stack usage (#1272)"
- Developer: developer-2 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/nanopb/nanopb/issues/1272
- Branch: `osa/osa-t05` commit `28c8ef1` (base `87bc907`, upstream master `87bc907`)
- Date: 2026-12-30
- Environment: Windows 11, MinGW.org gcc 6.3.0, Python 3.13 venv with `scons`, `protobuf`, `grpcio-tools`
  (nanopb's `generator/protoc` Python drop-in uses grpcio-tools; no binary protoc needed)

## Change summary

`src/pb_decode.c`:
- New static helper `pb_release_on_decode_error(ctx, msgdesc, dest_struct, struct_size)` (under `#if !PB_NO_MALLOC`):
  when `ctx->walk_state` is an active decode walk state for this ctx (`callback == pb_decode_walk_cb`
  and `ctx` matches), it runs the release walk on that existing `pb_walk_state_t` (same state save/restore
  as the previous `pb_decode_walk_reuse()` failure block); otherwise it falls back to `pb_release_s()`.
- `pb_decode_s()`: the delimited + `PB_DECODE_NOINIT` failure path from cfacb28 now calls
  `pb_release_on_decode_error()` instead of `pb_release_s()` directly, so a nested decode from a callback
  no longer allocates a second `PB_RELEASE_INITIAL_STACKSIZE` stack buffer.
- `pb_decode_walk_reuse()`: failure release block now calls the same helper (no behaviour change; shared code).

`tests/mem_release/mem_release.c`:
- New `test_NestedDelimitedNoinitError()` + `nested_delimited_noinit_fail_cb`: a `RepeatedMessage`
  callback field decodes a submessage with `PB_DECODE_CTX_FLAG_DELIMITED | PB_DECODE_CTX_FLAG_NOINIT`
  from a truncated length prefix while the outer decode walk state is active; asserts the inner decode
  fails, the previously allocated `dynamic_str` is released (`NULL`, allocator count 0) and the outer
  decode fails cleanly. This exercises the `ctx->walk_state != NULL` branch of the helper.

## How tests were run on Windows

The repository's SCons tests are Linux-oriented (MSVC default toolset on Windows, valgrind, codestyle tools).
For local verification only, `tests/SConstruct` was temporarily pointed at the `mingw` toolset and SCons was
run with explicit flags; that temporary change was reverted and is **not** part of the commit:

```
PATH="<venv>/Scripts;/mingw/bin;<git>/cmd;/usr/bin;<system32>" \
scons -Q NOVALGRIND=1 NODEFARGS=1 CC=gcc CXX=g++ PYTHON="<venv>/Scripts/python.exe" \
  CFLAGS="-std=gnu11 -O1 -Wno-error=implicit-function-declaration " CXXFLAGS="-std=gnu++11 " \
  build/mem_release build/decode_unittests build/common_unittests build/alltypes \
  build/alltypes_pointer build/alltypes_callback build/oneof build/oneof_callback \
  build/callbacks build/extensions build/fixed_count build/stackusage \
  build/io_errors_pointers build/recursive_proto build/regression
```

Result: exit code 0 — all listed targets built and passed (including `build/mem_release/mem_release.exe`,
which now runs `test_NestedDelimitedNoinitError`). `tests/stackusage` printed
`Stack usage: encode 1272 bytes, decode 1436 bytes`.

After the targeted runs, a strict compile check of `src/pb_decode.c` was made with
`gcc -std=gnu11 -Wall -Wextra -Werror -Wconversion -Wundef -Wshadow -DPB_ENABLE_MALLOC` (and with
`PB_NO_FUNCTION_POINTERS=1`, `PB_NO_MALLOC=1`): the only `-Werror=conversion` diagnostics are pre-existing
lines (`stacksize_for_msg`, `check_all_required_fields_present`, `state->depth += 1/-= 1`); no diagnostics
point at the new code.

## Reproduction / before-after

- Before: in the nested failure case, `pb_decode_s()` called `pb_release_s()`, which declares its own
  `PB_RELEASE_INITIAL_STACKSIZE` stack buffer inside the outer decode's stack frame (extra stack usage in
  precisely the error path this issue describes). Behaviour (allocations released) was already correct;
  the issue is stack usage, which is not asserted by a test (the issue notes it is hard to test).
- After: the existing walk state is reused. The new test passes on both revisions (it is a behavioural /
  branch-coverage test for the nested path); no existing test changed result.

## Not verified

- The complete SCons suite was not run end-to-end on Windows: `fuzztest` (runs 10 000 random iterations and
  several option configurations) was skipped due to run time, and the `codestyle` clang-tidy/cppcheck
  targets require working analyzer installs (the local cppcheck installation is broken). On Linux CI all
  targets are expected to run.
- Stack usage was not measured numerically for the nested error path; the change reuses an existing state
  instead of adding a stack buffer.
- PR #1265 (open) adds a second `pb_release_s()` failure path (`pb_decode_close_substream` failure after a
  successful decode); that path is not in master and is not changed here. Once merged it can call the same
  helper.

## Review round 1 (Codex REQUEST_CHANGES) and fix — commit `a82610c`

Codex review (ops/evidence/osa-t05/review.md) found: (1) at depth zero the reused walk continued
into the parent message and freed unrelated outer fields; (2) with a limited nesting budget
(PB_MESSAGE_NESTING_MAX=1) the reused walk failed and leaked allocations; (3) the test could not
detect these (TEST inside callback, always-fail callback, no parent allocation).

Fixes in `a82610c`: raise depth baseline by one around the reused release walk and restore
`iter.submsg_desc` too; check `pb_walk()` result and fall back to standalone `pb_release_s()` when
the active state cannot finish the release. `RepeatedMessage` gains `optional string tail = 3
[(nanopb).type = FT_POINTER]`; tests now record callback results/tags and assert parent `tail`
survives a handled inner failure, plus a limited-depth test (walk_state max_depth=1) asserting zero
leaks. Re-verified: 15 scons targets exit 0 (93 [ OK ] checks); a `-DPB_MESSAGE_NESTING_MAX=1`
probe leaks 2 allocations on `28c8ef1` and passes (0 allocations) on `a82610c`.

## Review round 2 (Codex REQUEST_CHANGES, static) and fix — commit `cfc6186`

Second review (ops/evidence/osa-t05/review.md) found: (1) standalone fallback could release an
uninitialized destination when defaults fail at a tight nesting limit; (2) unknown-field ctx callbacks
lost synthetic tag/type because only pData/submsg_desc were restored; (3) the helper double-incremented
depth on the reuse path, forcing avoidable fallback at max_depth=2; (4) limited-depth test asserted
inner_result before the callback ran.

Fixes in `cfc6186`: reuse tracks `initialized` and skips release when defaults fail; helper saves/restores
the whole `pb_field_iter_t` snapshot; depth baseline is raised only when depth == 0; tests updated and
extended with `test_NestedDecodeDefaultsFailureNoRelease` (sentinel not released), 
`test_NestedDecodeBodyErrorLimitedDepth` (max_depth=2) and `test_NestedDecodeUnknownFieldCallback`.
Re-verified: 15 scons targets exit 0 (93 [OK] checks); 2 new tests fail on `a82610c`; nesting=1 probe
passes; compile checks PB_NO_MALLOC / PB_NO_FUNCTION_POINTERS / default OK.
