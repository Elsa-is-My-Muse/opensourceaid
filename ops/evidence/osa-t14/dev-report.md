# osa-t14 dev report — apache/fluss issue #5935

## Issue re-verification (before coding)

- `gh api repos/apache/fluss/issues/5935`: state `open`, assignees `[]`, comments `0`, labels `good first issue`, created 2026-12-30T09:56:27Z.
- `gh api repos/apache/fluss/issues/5935/timeline`: only a `labeled` event (2026-12-30T09:56:32Z); no linked PR / cross-reference.
- `gh api repos/apache/fluss/issues/5935/comments`: `[]`.
- No linked PR, not assigned → proceeded.

## Branch / commit

- Local clone: `G:/test/work/upstream/fluss` (shallow `--depth 1` of `https://github.com/apache/fluss.git`, default branch `main`).
- Branch: `osa/osa-t14`
- Commit: `01f04c1d9af73606e888a1b785578ef0717f6920` (`[rust] Fix write batching after cancelled flush`)
- Author identity used: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` via `git -c user.name=... -c user.email=... commit`.
- No push, no fork, no PR, no GitHub comments.

## Changed files and summary

Only `fluss-rust/crates/fluss/src/client/write/accumulator.rs` (54 insertions, 10 deletions):

1. **Fix**: Extracted the `flushes_in_progress` decrement from the tail of `RecordAccumulator::await_flush_completion()` into a private RAII guard, `FlushInProgressGuard<'a>`, whose `Drop` does `fetch_sub(1, Ordering::SeqCst)`. The guard is created at the top of the async fn and so lives across every `.await`; it now runs on success, on error (`?` early return), and — critically — when the flush future is dropped/cancelled while pending (e.g. a caller timeout). The inner `async { ... }.await` wrapper is no longer needed and was removed.
2. **Regression test**: Added `client::write::accumulator::tests::flush_counter_decremented_when_flush_future_is_dropped`. It registers one incomplete batch (a `BroadcastOnce`/`ResultHandle` kept pending) in `incomplete_batches`, builds an async block that mirrors `WriterClient::flush` (`begin_flush()` then `await_flush_completion().await`), polls it once to confirm it is `Pending`, drops the future (`Box::pin` so the future itself is dropped), and asserts `flushes_in_progress == 0` and `!flush_in_progress()`.

### Design note (placement of the guard)

The issue text suggests "decrease `flushes_in_progress` in a drop guard in `WriterClient::flush`". I placed the guard in `RecordAccumulator::await_flush_completion()` instead. In `WriterClient::flush()` the two calls are:

```rust
self.accumulate.begin_flush();
self.accumulate.await_flush_completion().await?;
```

with no `.await` between `begin_flush()` and the first poll of `await_flush_completion()`, so a guard created inside `await_flush_completion()` is created synchronously right after `begin_flush()` (when the flush future is first polled) and is dropped exactly when the `flush()` future is cancelled — identical behaviour for `WriterClient::flush`, while also:
- keeping `begin_flush()` / `await_flush_completion()` signatures and the existing error-path test unchanged, and
- covering any direct caller/unit test that cancels `await_flush_completion()` itself.

The existing `flush_counter_decremented_on_error` test continues to pass unmodified; it now exercises the guard's drop on the `?` early-return path.

## Reproduction (red) and verification (green)

### Environment note (needed to build at all)

The shell environment sets `CC=gcc`, and `gcc` on `PATH` is `MinGW.org GCC-6.3.0-1`, which is 32-bit only (`sorry, unimplemented: 64-bit mode not compiled in`). The first `cargo test` build failed compiling `zstd-sys` for that reason. The project's `rust-toolchain.toml` (`channel = "stable"`) resolves to `stable-x86_64-pc-windows-msvc` inside `fluss-rust/`; VS 2019 BuildTools (`cl.exe`, `vcvars64.bat`, `link.exe`) is installed. All cargo commands below were therefore run through a batch wrapper `G:/test/work/scripts-osa-t14/cargo-msvc.bat` that clears `CC`/`CXX`, calls `vcvars64.bat`, `cd`s to `fluss-rust`, and runs `cargo %*`. Output logs are stored in this evidence directory.

### Red (before fix, corrected test)

Command (test present, production fix temporarily reverted to HEAD):

```
cmd //c "G:\test\work\scripts-osa-t14\cargo-msvc.bat test -p fluss-rs flush_counter_decremented_when_flush_future_is_dropped"
```

Result: **FAILED** (exit 101), `assertion left == right failed, left: 1, right: 0` at `accumulator.rs:2155`. See `red.log`. (An earlier red run used `std::pin::pin!` and was discarded because `drop(Pin<&mut _>)` does not drop the underlying future; the test now uses `Box::pin`, and the red run above was re-done with the final test against pristine HEAD.)

### Green (after fix)

```
cmd //c "G:\test\work\scripts-osa-t14\cargo-msvc.bat test -p fluss-rs flush_counter_decremented"
```

Result: exit 0 — `2 passed; 0 failed` (`flush_counter_decremented_on_error`, `flush_counter_decremented_when_flush_future_is_dropped`). See `green-targeted.log`.

### Full crate test suite

```
cmd //c "G:\test\work\scripts-osa-t14\cargo-msvc.bat test -p fluss-rs"
```

Result: exit 101 — `1214 passed; 3 failed; 0 ignored`. See `test-fluss-rs.log`.

Failing tests (all in untouched code; reproduced identically on pristine `HEAD` with `accumulator.rs` restored from `git show HEAD:...`, so pre-existing/environmental):

1. `client::table::remote_log::tests::remote_log_directory_is_created_on_download_and_preserves_other_scanners` — Windows path parsed as `:\Users\chenk\AppData\Local\Temp\...` (`os error 123`, invalid filename), an OpenDAL/Windows path bug.
2. `rpc::server_connection::tests::tls::plaintext_server_is_not_retriable` — local TLS/plaintext socket gets `os error 10054` (connection reset) instead of `AuthenticateException`.
3. `client::metadata::tests::admin_gateway::read_only_admin_retry_prefers_responding_tablet_server` — `Elapsed(())` timeout after ~5s.

Each fails deterministically when run alone on the fixed tree and on pristine HEAD.

### Formatting

```
cargo fmt --all -- --check
```

(plain cargo, no compiler needed) Result: exit 0, no diff. `git diff --check` also clean (no trailing whitespace).

### Clippy

CI runs `cargo clippy --all-targets --workspace -- -D warnings`. Installed stable toolchain here is newer (1.101.0) than the project's CI pin, and the targeted run:

```
cmd //c "G:\test\work\scripts-osa-t14\cargo-msvc.bat clippy -p fluss-rs --all-targets -- -D warnings"
```

Result: exit 101 with 2 errors, both pre-existing in files not touched by this change and only triggered by newer clippy lints:

- `crates/fluss/src/client/table/upsert.rs:445` — `clippy::items_after_test_module` (`mod tests` followed by `UpsertResult`/`DeleteResult`).
- `crates/fluss/src/client/write/broadcast.rs:505` — `clippy::unnecessary_box_pin`.

Re-run with only those two pre-existing lints allowed:

```
cmd //c "G:\test\work\scripts-osa-t14\cargo-msvc.bat clippy -p fluss-rs --all-targets -- -D warnings -A clippy::items_after_test_module -A clippy::unnecessary_box_pin"
```

Result: exit 0, `Finished dev profile ...`, zero errors/warnings from the changed code. See `clippy-fluss-rs.log` and `clippy-fluss-rs-allow-pre-existing.log`.

## Commit message / AI disclosure policy

- `AGENTS.md` §12 and `.github/PULL_REQUEST_TEMPLATE.md` require the PR body to include the generative-AI disclosure checkbox and the line:
  `Generated-by: [Tool Name and Version] following [the guidelines](https://github.com/apache/fluss/blob/main/AGENTS.md)` (e.g. `Generated-by: Claude Code ...`).
- `AGENTS.md` does **not** require a `Generated-by:` trailer or any AI trailer in the commit message, so the commit message is clean (no `Generated-by:` / `Co-Authored-By:` AI trailers), per task instructions. The disclosure must be added to the PR body by whoever opens the PR.

## What was NOT verified

- Full CI command `cargo test --all-targets --workspace --exclude fluss_python --exclude fluss-cpp --exclude fluss_nif --features fluss-rs/kv-snapshot` and full-workspace `cargo clippy --all-targets --workspace -- -D warnings` were not run (only `-p fluss-rs`; binding crates need Python/Erlang/C++ toolchains and `kv-snapshot` feature is not enabled).
- Integration tests (`--features integration_tests`, Docker/testcontainers, `fluss-test-cluster` end-to-end) were not run.
- `cargo doc --workspace --no-deps --exclude fluss_python` with `RUSTDOCFLAGS=-D warnings` (CI step) was not run.
- `cargo test` was run with the MSVC host toolchain through `vcvars64.bat` (the environment's `gcc` is 32-bit), not on a Linux CI runner; no Windows-gnu target was tried.
- The pre-existing 3 test failures above were not fixed (out of scope).
- No PR was opened; no remote push.
