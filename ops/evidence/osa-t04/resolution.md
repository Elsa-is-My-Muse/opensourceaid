# osa-t04 — resolution of Codex review findings

Upstream: open62541/open62541 #1413 · branch `osa/osa-t04` · amended commit `1d7e16d` (base `3f45395`)

## Round 1 findings (static review of `c25b0c9`)

### 1. Medium, blocking — Call tests changed live server configuration

Both `Call` tests set and restored `maxNodesPerMethodCall` on a running server (the fixture starts the
server and its iterate thread before each test), which the public API forbids and which races the
server thread.

Fixed: added a global `limitMaxNodesPerMethodCall` applied inside `setup()` **before**
`UA_Server_run_startup()` and a dedicated checked fixture `setupLimitedMethodCalls` that sets the limit
to 2. The two tests run in a new `AsyncMethodCallLimit` test case using that fixture; no live
configuration writes or restores remain. At the limit (2 calls) the request is processed normally
(`GOOD`, 2 `GOOD` results); above it (3 calls) the service returns `BadTooManyOperations` with
`resultsSize == 0`.

### 2. Low — Check scalar shape before dereferencing the variant

Fixed: `checkUInt32NodeValue()` now asserts `UA_Variant_hasScalarType(&out, &UA_TYPES[UA_TYPES_UINT32])`
before reading `out.data` (replaces the type-pointer-only check).

### 3. Low, optional — Share Call request setup

Fixed: `initSyncMethodCalls(calls, count)` fills the `CallMethodRequest` entries in a loop; both tests
use it, and the client lifecycle is identical.

## Verification (commit `1d7e16d`)

```
ninja -C build162 check_server_ns0_diagnostics check_server_asyncop   # rebuilt with changes

check_server_ns0_diagnostics.exe -> 100%: Checks: 60, Failures: 0, Errors: 0
check_server_asyncop.exe        -> 100%: Checks: 73, Failures: 0, Errors: 0
```

Windows, MinGW-w64 GCC 16.2.0, CMake/Ninja, libcheck 0.15.x built locally (`G:/test/work/local162`).
Only the two touched suites were built and run; the full suite was not run on Windows.
