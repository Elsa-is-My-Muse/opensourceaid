# osa-t04 | open62541 #1413 | second static review

**Verdict — APPROVE**

Reviewed `3f45395..1d7e16d` on `osa/osa-t04`. The amendment resolves all three previous findings. No blocking issues remain.

## Review findings

- **Server configuration and isolation.** At `tests/server/check_server_asyncop.c:257-263,326-346,2764-2771`, the dedicated checked fixture copies the limit of two into a fresh server before startup and thread creation. The subsequent reset changes only the test variable. The server thread never reads that variable. Teardown joins the thread and deletes the server, and ordinary tests keep the default configuration.
- **Call boundaries and request setup.** The shared helper at `tests/server/check_server_asyncop.c:1195-1202` initializes every entry for the synchronous, zero-argument method registered at lines 269-277. The tests at lines 1205-1250 check three calls for `BadTooManyOperations` and zero results, and two calls for service success and two successful results. These assertions match `src/server/ua_server_async.c:850-855,1068-1086`. Both tests clear the response and release the client.
- **Scalar validation and node mappings.** At `tests/server/check_server_ns0_diagnostics.c:243-251`, the helper checks read success and `UA_Variant_hasScalarType` before dereferencing the value. The eight distinct values and both queue-size branches at lines 254-302 match `src/server/ua_server_ns0.c:622-658`. The diagnostics fixture runs without starting the server, and the test restores the changed fields.

## Scope and verification

The patch addresses #1413 by checking the published OperationLimits values and adding the missing Call enforcement cases. Existing tests cover Read and Write in `check_server_asyncop.c`, Browse, Register, Unregister and Translate in `check_services_view.c`, node management in `check_services_nodemanagement.c`, and subscription and monitored-item limits in `check_services_subscriptions.c`. The Call cases run in configurations with `UA_MULTITHREADING >= 100` under `tests/CMakeLists.txt:461-484`.

I read the complete two-file diff and traced the fixtures and assertions against the implementation. The checked-out files matched `1d7e16d`, and `git diff --check 3f45395..osa/osa-t04` passed. The developer's `resolution.md` reports 60 diagnostics checks and 73 async checks passing on Windows. I did not run builds, tests or probes during this review. The full suite was not reported as run.
