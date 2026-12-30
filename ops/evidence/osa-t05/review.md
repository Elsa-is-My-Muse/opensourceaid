# osa-t05 | nanopb #1272 | third review

**Verdict — APPROVE**

Reviewed `87bc907..cfc6186` on `osa/osa-t05`. The amendment resolves the four findings from the second review. I found no blocking regression in the changed paths.

## Findings

**Low, nonblocking — The tests verify cleanup outcomes but cannot detect unnecessary standalone release.** At `tests/mem_release/mem_release.c:430-440,476-481,509-513`, unconditional use of `pb_release_s()` could produce the same tags, parent contents and allocation counts. In particular, the body-error test would still pass if a second depth increment forced fallback again. The current implementation reuses the active walk in that case by inspection. An optional test allocator could record which callback is active during the free to detect a future regression without depending on platform-specific stack sizes.

## Findings resolved

- **Defaults failure.** `src/pb_decode.c:2190-2220,2239-2250` clears `initialized` on a failed defaults walk, skips the decode body and bypasses release. The common exit still restores the saved data pointer, flags and depth. Failed body decodes and NOINIT retain cleanup. The sentinel test checks callback execution, failure, pointer identity and the outstanding allocation before freeing it at `tests/mem_release/mem_release.c:517-553`.
- **Unknown-field callback.** The delimited NOINIT prefix-error path at `src/pb_decode.c:2269-2281` reaches the helper before a nested decode walk begins. Saving and restoring the whole iterator at `src/pb_decode.c:2091,2113-2117` preserves the synthetic tag and type even when the walker reloads the end-of-message index. The guarded test verifies field 4, its type and cleanup at `tests/mem_release/mem_release.c:556-624`.
- **Depth and parent ownership.** `src/pb_decode.c:2096-2119,2197,2242-2250` raises only a zero baseline. At limit 2, the existing reuse baseline of 1 leaves room to enter the destination. At the root, the positive baseline stops the walk before it visits the parent again under `src/pb_common.c:616-621,727-733`. The handled-error test checks that the earlier-decoded tail and callback tag survive. The body-error fixture exercises a truncated repeated string after a valid string at `tests/mem_release/mem_release.c:485-514`.
- **Limited-depth fallback and assertion order.** The helper restores the iterator, callback, flags and any temporary depth adjustment before falling back at `src/pb_decode.c:2113-2125`. At limit 1 the active walk cannot enter the destination. The standalone walk starts at depth zero, sufficient for the fixture's child. The test now checks the callback tag and inner result after the outer decode, then verifies that the child count, pointer and both allocations are cleared at `tests/mem_release/mem_release.c:461-481`.

## Verification

I read the complete three-file diff, checked the test data against `tests/mem_release/mem_release.proto:4-9,38-43`, and traced both error paths through the walker. The checked-out files matched `cfc6186`. `git diff --check 87bc907..cfc6186` passed. This was a static review. I read the verification results in `resolution.md` and did not run builds, tests, probes or stack measurements.
