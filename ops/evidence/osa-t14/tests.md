# Test evidence — osa-t14 — apache/fluss #5935

- Task: osa-t14 — "[rust] Writes are no longer batched after a cancelled flush"
- Developer: developer-3 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/apache/fluss/issues/5935
- Branch: `osa/osa-t14` commit `01f04c1d` (base `f342728`, upstream main; shallow clone)
- Local clone: `G:\test\work\upstream\fluss` (Rust workspace in `fluss-rust/`)
- Date: 2026-12-30
- Environment: Windows 11, Rust stable 1.101.0 (`x86_64-pc-windows-msvc`), VS 2019 BuildTools;
  shell `CC=gcc` points at 32-bit MinGW so cargo ran through `G:/test/work/scripts-osa-t14/cargo-msvc.bat`
  (clears CC/CXX, calls vcvars64.bat, cd fluss-rust).

## Change summary

`fluss-rust/crates/fluss/src/client/write/accumulator.rs` (+54/-10):
- `RecordAccumulator::await_flush_completion()` now creates a private RAII guard `FlushInProgressGuard`
  at the top of the async fn whose `Drop` does `flushes_in_progress.fetch_sub(1, Ordering::SeqCst)`.
  The decrement therefore also runs when the flush future is dropped/cancelled while pending (e.g. timeout),
  not only on normal completion or error. Existing `begin_flush()` / `await_flush_completion()` signatures kept.
- New unit test `client::write::accumulator::tests::flush_counter_decremented_when_flush_future_is_dropped`:
  registers an incomplete batch, mirrors `WriterClient::flush` (begin_flush then await_flush_completion),
  polls once to confirm `Pending`, drops the boxed future, and asserts `flushes_in_progress == 0`.

## Developer verification (from `dev-report.md` and logs in this directory)

- Red (test against pristine HEAD `f342728`, fix reverted): FAILED at `assertion left == right failed, left: 1, right: 0`
  (`red.log`).
- Green targeted: `cargo test -p fluss-rs flush_counter_decremented` -> **2 passed; 0 failed**
  (`flush_counter_decremented_on_error`, `flush_counter_decremented_when_flush_future_is_dropped`) (`green-targeted.log`).
- Full crate: `cargo test -p fluss-rs` -> **1214 passed; 3 failed**; the 3 failures
  (remote_log Windows path, TLS plaintext reset, admin_gateway timeout) reproduced identically on pristine HEAD.
- `cargo fmt --all -- --check`: clean. Targeted clippy with two pre-existing unrelated lints allowed: clean
  (two pre-existing lints in untouched files fail on newer clippy).

## Independent tester re-run (2026-12-30, same clone at `01f04c1d`)

```
$ cargo test -p fluss-rs flush_counter_decremented
running 2 tests
test client::write::accumulator::tests::flush_counter_decremented_when_flush_future_is_dropped ... ok
test client::write::accumulator::tests::flush_counter_decremented_on_error ... ok
test result: ok. 2 passed; 0 failed; 0 ignored; 1215 filtered out

$ cargo fmt --all -- --check   # exit 0
$ git diff --check HEAD~1..HEAD  # clean
```

Upstream main at verification time: `f342728` (matches base).

## Not verified / notes

- Full workspace tests (`--workspace`), integration tests (Docker/testcontainers), `cargo doc` and full clippy
  workspace were not run; only `-p fluss-rs` and the targeted test.
- Linux CI on the PR will run the full matrix.
- Apache Fluss PR template requires a Generative AI disclosure and a `Generated-by: [Tool Name and Version]`
  line in the PR body (commit message kept clean per AGENTS.md).
