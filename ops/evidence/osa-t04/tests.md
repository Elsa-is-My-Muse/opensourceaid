# Test evidence — osa-t04 — open62541/open62541 #1413

- Task: osa-t04 — "Unit tests for OperationLimits (#1413)"
- Developer: developer-1 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/open62541/open62541/issues/1413
- Branch: `osa/osa-t04` commit `c25b0c9` (base `3f45395` = upstream master)
- Date: 2026-12-30
- Environment: Windows 11, MinGW-w64 GCC 16.2.0 (WinLibs UCRT), CMake + Ninja, libcheck built locally
  from source (G:/test/work/local162), Python for code generation.

## Change summary

`tests/server/check_server_ns0_diagnostics.c`:
- `read_operationLimits` now sets every `ServerConfig` OperationLimits field to a distinct non-zero value
  (101…108), reads each corresponding server node and asserts the returned `UInt32` equals the configured
  value (previously it only asserted `GOOD` for the reads and used numeric node ids). It also covers
  `MaxMonitoredItemsQueueSize` (node `UA_NS0ID_SERVER_SERVERCAPABILITIES_MAXMONITOREDITEMSQUEUESIZE`, numeric id 31916)
  reporting `queueSizeLimits.max` under `UA_ENABLE_SUBSCRIPTIONS` and 0 otherwise, then restores the config.

`tests/server/check_server_asyncop.c`:
- `Async_service_call_toomanyoperations`: with `maxNodesPerMethodCall = 1`, a `CallRequest` with 2
  `methodsToCall` returns service result `BadTooManyOperations` and `resultsSize == 0`.
- `Async_service_call_at_limit`: with `maxNodesPerMethodCall = 2`, a `CallRequest` with 2 valid method
  calls succeeds (`GOOD`, two `GOOD` results).
  Both use the existing client + running-server fixture (`tc_manager`) and restore the config.

## Reproduction of the gap (base `3f45395`)

- `maxNodesPerMethodCall` had no enforcement test (only appeared in the JSON config test), and
  `read_operationLimits` did not verify the node values or `MaxMonitoredItemsQueueSize`.
- On base, the new tests cannot be run (they do not exist there); the behaviour under test is the existing
  server code (`Service_Call` -> `checkOperationCount(methodsToCallSize, maxNodesPerMethodCall)`,
  `readOperationLimits` callback).

## Verification (commit `c25b0c9`)

Build (GCC 16.2, `-DUA_BUILD_UNIT_TESTS=ON`, libcheck at `G:/test/work/local162`):

```
cmake -S open62541 -B build162 -G Ninja -DCMAKE_C_COMPILER=gcc \
  -DCMAKE_PREFIX_PATH=G:/test/work/local162 -DUA_BUILD_UNIT_TESTS=ON \
  -DUA_BUILD_EXAMPLES=OFF -DUA_ENABLE_AMALGAMATION=OFF -DCMAKE_BUILD_TYPE=Debug
ninja -C build162 check_server_ns0_diagnostics check_server_asyncop
```

Run (with `local162/bin` and MinGW bin on PATH):

```
check_server_ns0_diagnostics.exe
100%: Checks: 60, Failures: 0, Errors: 0

check_server_asyncop.exe
100%: Checks: 73, Failures: 0, Errors: 0
```

Both binaries include the new tests. Note: `tests/server/check_services_view.c` and other suites were not
rebuilt/run on this host; only the two touched suites were built and run.

## Not verified

- The full open62541 unit-test suite was not built/run on Windows (long build; some suites may need
  platform-specific support). The change touches only two test files; no library code is modified.
- The first local attempt with the older MinGW GCC 6.3 failed on `intrin.h` (POSIX arch header expected a
  Win32/MSVC intrinsic header); GCC 16.2 (MinGW-w64) builds and runs the suites.
- Behavior on Linux CI (the project's primary platform) was not exercised locally.

## Review round 1 (Codex REQUEST_CHANGES) and fix — commit `1d7e16d`

Codex review (ops/evidence/osa-t04/review.md) found: (1) both Call tests changed/restored the live
server config (`maxNodesPerMethodCall`) from the client thread, against the public API contract;
(2) `checkUInt32NodeValue` checked only `out.type`, not scalar shape; (3) optional: share request setup.

Fixes in `1d7e16d`: added a pre-startup config global + `setupLimitedMethodCalls` fixture (limit 2) and
a dedicated `AsyncMethodCallLimit` Check test case; boundary test uses 2 calls, exceeded test uses 3;
`initSyncMethodCalls()` helper; `UA_Variant_hasScalarType()` check. Rebuilt and re-ran both suites:
60 checks / 0 failures (diagnostics), 73 checks / 0 failures (asyncop).
