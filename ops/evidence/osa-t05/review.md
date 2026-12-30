# osa-t05 | nanopb #1272 | second review

**Verdict — REQUEST_CHANGES**

Reviewed `87bc907..a82610c` on `osa/osa-t05`.

## Findings

### 1. High — Standalone fallback can release a destination before initialization

`src/pb_decode.c:2190-2208,2226-2231,2119` · `src/pb_common.c:593-598` · `include/nanopb/pb_decode.h:180-184`

With `max_depth = 1`, a root callback calling ordinary `pb_decode()` without NOINIT raises depth to 1 at line 2188. The defaults walk then fails before entering the destination. No fields have been initialized and the decode body is skipped. The helper retries release at depth 2, fails the same check and now calls `pb_release_s()` with a fresh walk. That walk can pass an untouched pointer such as `SubMessage.dynamic_str` to the allocator. The caller is only required to initialize callback fields. The base revision's release attempt stopped at the same depth check as initialization.

Skip release when setting defaults fails, as the top-level path already does at lines 2138-2141. Restore the caller's state on that exit. Keep cleanup for a failed decode after initialization and for NOINIT. Add a limited-depth test with a known sentinel in the destination and verify that the allocator never receives it.

### 2. Medium — Reuse changes the field seen by an unknown-field callback

`src/pb_decode.c:1863-1876,2091-2111,2264` · `src/pb_common.c:130-145,671-680`

An unknown field handled through `ctx->field_callback` has a synthetic tag and type with `index == field_count`. When a nested delimited NOINIT prefix fails, the new release walk pops its frame and reloads that index as the end of the message. This clears the callback's tag and type. The helper restores only `pData` and `submsg_desc` from the iterator, so the callback observes tag 0 after the nested call. The prior standalone release left its field intact. The new tag assertions exercise a regular descriptor-backed field that the walker can reconstruct.

Preserve the synthetic iterator across cleanup or handle that case separately. Verify that a context callback still sees its unknown tag and type after handling the failed inner decode.

### 3. Medium — Ordinary nested decode errors consume an extra level and force avoidable fallback

`src/pb_decode.c:2098,2119,2188,2219-2236` · `src/pb_common.c:593-598,727-733`

`pb_decode_walk_reuse()` already raised the starting depth. With a root callback and `max_depth = 2`, a flat destination can enter the decode walk at depth 1 and return there on a body error. Release would fit at that same depth. The second increment makes the helper start at 2, so it falls back to the separate stack buffer even when the active stack has ample space. This regresses the ordinary reuse path for the stack-usage issue under review.

Apply the boundary adjustment once. For example, restore the caller's depth before invoking the helper, or raise it only when the starting depth is zero. Exercise a nested body error after an allocation at this limit.

### 4. Low — The limited-depth assertion runs before the callback

`tests/mem_release/mem_release.c:388,452,468-477`

Line 473 checks the zero initializer. The callback runs on line 474 and returns a hard-coded false regardless of the inner result. Move the inner-result check after the outer decode and check callback execution, for example with the recorded tags. The pointer and allocation checks still detect the earlier leak. Neither new test distinguishes successful reuse from unconditional standalone release. A test allocator could record the active walk callback during a free to verify which path ran.

## Verification

- Read the upstream issue, commit stat, complete diff, walker entry and unwind logic, decode and release callbacks, and both new test fixtures. Compared the ordinary failure path with the base revision. `git diff --check 87bc907..a82610c` passed. This was a static review. No programs were compiled or tests run.
- The earlier depth-zero case is fixed for the declared callback field. The positive baseline makes the walk return before visiting the parent. The handled-error test checks both callback tags, the preserved tail string and the live allocation count at `tests/mem_release/mem_release.c:428-438`.
- The earlier NOINIT leak is fixed for the depth-one example. A failed entry triggers standalone release starting at depth zero, sufficient for the destination and its one child. The test checks the count, pointer and both allocations at `tests/mem_release/mem_release.c:460-477`. It limits the active walk only. The standalone walk uses the build's configured maximum.
