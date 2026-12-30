# osa-t14 review of Apache Fluss #5935

**Verdict — APPROVE**

Reviewed `f342728..01f04c1d` on `osa/osa-t14`. The change is confined to `fluss-rust/crates/fluss/src/client/write/accumulator.rs`. References below are relative to `fluss-rust/crates/fluss/src/client/`.

## Findings

No blocking findings. The guard fixes the persistent flush mode described in #5935.

**Low, optional test improvement — `write/accumulator.rs:2163-2167`.** After the pending poll and before `drop(flush)`, assert that the counter is 1. This would catch a future refactor that released the guard too early, which would disable immediate sending during an active flush while still passing both post-drop assertions.

## Correctness and scope

- **Cancellation and ordering.** Both `table/append.rs:385-386` and `table/upsert.rs:335-336` delegate to `write/writer_client.rs:290-294`. This is the only production caller of `begin_flush`. An unpolled writer future never increments the counter. Once polled, it increments, wakes the sender and immediately polls `await_flush_completion` without a suspension point between them. The guard at `write/accumulator.rs:1645-1652` therefore covers the same pending interval as the placement suggested in #5935.
- **Exit paths.** The named guard outlives the snapshot and each pending wait. Success, an empty snapshot, an early `?` return, cancellation and panic unwinding after guard construction each run one decrement. The former tail decrement is gone. The counter load, increment and decrement retain `SeqCst` ordering (`write/accumulator.rs:1635-1641,1676-1679`). Cancelling one of two simultaneous flushes leaves the other active. Once the final guard drops, `batch_ready` again applies normal batching criteria (`write/accumulator.rs:847-860`).
- **Batch ownership.** The read lock is released after collecting cloned handles and before waiting (`write/accumulator.rs:1654-1665`). Dropping a wait releases the receiver clone and leaves the original handle and memory permit in the map. Completion and failure still belong to the sender and abort paths (`write/mod.rs:208-231`, `write/broadcast.rs:75-80,114-124`, `write/sender.rs:1051-1058`, `write/accumulator.rs:1311-1333`). Cancellation does not discard pending writes.
- **Boundary of the guarantee.** The split methods still require pairing. A future caller that invokes `begin_flush` and drops the inner completion future before its first poll would skip guard construction. A panic inside the initial sender wakeup would also precede the guard. Neither is a cancellation path in the current writer. No signature or error-handling contract changed.

## Verification and contribution requirements

I read the issue, diff, writer and sender paths, broadcast lifecycle, tests, supplied logs, `AGENTS.md` sections 12-14 and the PR template. The new test keeps the broadcaster alive, polls a borrowed pin once to establish pending state, then drops the owning box. This is deterministic and complements the existing error test (`write/accumulator.rs:2105-2171`). The supplied red log shows the old count remained 1. Both targeted tests passed after the change. The full crate log records 1,214 passes and three failures that the developer reports also reproduced on the base commit. I checked `git diff --check` successfully and ran no Rust tests, builds or probes.

The commit follows the repository's `[rust]` convention. When opening a PR, link #5935, complete the generative AI disclosure and fill in the template's `Generated-by:` line with the actual tool and version. The guidelines place this disclosure in the PR body. This static review makes no claim of human review.
