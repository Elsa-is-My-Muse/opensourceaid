# osa-t05 | nanopb #1272

**Verdict — REQUEST_CHANGES**  
Reviewed `87bc907..28c8ef1` on `osa/osa-t05`.

## Findings

### 1. High — Nested release frees unrelated fields of the outer message

`src/pb_decode.c:2098-2108,2253` and `src/pb_common.c:727-733,788`

The prefix-error path calls the helper directly at depth zero for a root callback. The existing reuse path increments depth at `src/pb_decode.c:2177` and balances it at line 2225. This matters because the walker only stops on return to its starting stack position when depth is positive. At depth zero it invokes the release callback again on the parent field and continues through the parent. Restoring `pData`, flags and the decode callback afterwards cannot undo those frees or restore the iterator position.

I reproduced silent data loss with default settings. In a temporary copy of the test proto I added `optional string tail = 3 [(nanopb).type = FT_POINTER];` to `RepeatedMessage`. Decode `08 01 1A 01 42 12 01 10` so that field 3 is populated before the callback for field 2. Have the callback attempt the delimited NOINIT decode, restore the flags and return true after consuming the invalid prefix. Both versions return outer success. The base preserves `tail = "B"` and field tag 2. The patch returns a null tail and the callback observes tag 1. Tracing also showed the release callback processing the parent at depth zero even when the field callback propagated failure.

Ensure the reused walk stops at the callback boundary on every entry path. Add a regression that checks the parent field and allocation survive a handled inner failure. Account for the existing depth adjustment in the ordinary reuse path.

### 2. High — A limited nesting budget can prevent cleanup and leak allocations

`src/pb_decode.c:2101-2105,2253`, `src/pb_common.c:593-598` and `include/nanopb/pb_decode.h:198-200`

The helper spends an extra nesting level entering the destination and ignores a failed `pb_walk()`. A destination previously decoded within the configured depth limit can therefore exceed that limit during cleanup. This violates the documented automatic release on decode failure.

I reproduced this using the unchanged test schema with `-DPB_MESSAGE_NESTING_MAX=1`. First decode the delimited `SubMessage` bytes `05 1A 03 0A 01 41` to allocate a repeated child and its string. Then decode `RepeatedMessage` bytes `08 01 12 01 10` with the patch's callback behavior, including returning false. Both inner and outer decodes fail as expected. The base clears `dynamic_submsg` and leaves zero allocations. The patch leaves the pointer live and two allocations outstanding even after releasing the outer message. A separate release of the inner destination frees both.

Preserve the destination's independent release budget or use standalone cleanup when reuse cannot complete safely. Cover the limited-depth case as well as the default case. Raising the starting depth alone would make this limit easier to hit.

### 3. Medium — The added test cannot detect a return to standalone release

`tests/mem_release/mem_release.c:10-13,364-376,403-407`

I ran the amended test against both decoders and both passed. The test verifies final cleanup, but always propagates failure, has no later parent allocation and never checks which walk performed the release. Also, `TEST` returns false on failure inside a callback whose expected result is already false. Record the inner result and parent state for assertions in the outer test. A targeted allocator or walk trace can verify reuse without relying on a platform-specific stack byte count.

## Scope and verification

- Read issue #1272 and the full two-file diff. The patch addresses the available open-substream path. The additional close-substream release mentioned in #1265 is absent from this base. Instrumentation confirmed that nested cleanup uses the active state on the patch and a separate state on the base. The helper preserves the decode flags, clears them during release and uses the existing callback/context checks. The ordinary reuse path restores the decode callback after defaults. The depth and ownership problems above block approval.
- Built a temporary Git archive using MinGW GCC 6.3 and SCons with the MinGW tool selection confined to the copy. `mem_release`, `decode_unittests`, `common_unittests` and `stackusage` passed. The general stack test reported 1,272 bytes for encode and 1,436 for decode. It does not measure the nested failure path. A separate `PB_NO_DEFAULT_ALLOCATOR=1` run of `mem_release` passed.
- Compiled `src/pb_decode.c` separately with `PB_NO_MALLOC=1` and `PB_NO_FUNCTION_POINTERS=1` using `-Wall -Werror`. These were compile-only checks. I did not run the full suite, fuzzing or style analyzers. The targeted comparisons used the same generated fixtures and compiler options for both revisions.
- `git diff --check` passed. The changes follow local conventions. `CONTRIBUTING.md` welcomes pull requests and requests purpose and reproduction details where needed. I found no assignment prerequisite or AI-specific rule in the repository guidance. The upstream working tree remained clean.
