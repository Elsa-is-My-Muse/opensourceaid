# osa-t04 | open62541 #1413 | static review

**Verdict — REQUEST_CHANGES**

Reviewed `3f45395..c25b0c9` on `osa/osa-t04`. The patch addresses the missing Call boundary tests and improves the OperationLimits node checks. The Call tests need a fixture that configures the server before startup.

## Findings

### 1. Medium, blocking — Both Call tests change live server configuration

`tests/server/check_server_asyncop.c:1190-1192,1213,1224-1226,1248,2801-2802` · `include/open62541/server.h:93-96,2577-2583`

The checked fixture starts the server and launches its iterate thread before each test (`check_server_asyncop.c:238-241,323-324,2766-2767`). Both tests then change and restore `maxNodesPerMethodCall` from the client thread. The public API explicitly forbids adjusting configuration while the server runs. The server thread reads this field in `src/server/ua_server_async.c:1073-1075`. The writes have no server-side synchronization. The neighboring Read and Write tests use the same pattern, but a passing run does not establish that the pattern is supported.

Set the limit before startup in a dedicated fixture. For example, configure a limit of two and issue two valid calls at the boundary and three above it. Each checked fixture deletes its own server, so no live restoration is necessary. Another option is the non-threaded setup and direct `Service_Call` pattern in `tests/server/check_services_call.c:52-55,130-148` with a synchronous method. Preserve the assertions on service status, result count and both successful operation statuses.

### 2. Low — Check scalar shape before dereferencing the variant

`tests/server/check_server_ns0_diagnostics.c:243-251` · `src/ua_types.c:1405-1413`

The type pointer alone also matches a UInt32 array. A one-element array containing the expected value would pass, and an empty typed array can have a null or sentinel data pointer. Use `ck_assert(UA_Variant_hasScalarType(&out, &UA_TYPES[UA_TYPES_UINT32]))` before accessing the value, following the nearby checks at lines 191 and 200.

### 3. Low, optional — Share the Call request setup

`tests/server/check_server_asyncop.c:1185-1252` · `CONTRIBUTING.md:133-149`

The two cases repeat the client lifecycle and request construction. A small shared helper or a Check loop test could initialize the method entries in a loop and leave the two sets of expected results explicit. The commit title, test naming, symbolic node IDs and cleanup otherwise follow local conventions.

## Issue coverage and verification

- I read issue #1413 and checked the scope of PRs #1373 and #1340. The eight distinct values match the current OperationLimits fields in `include/open62541/server.h:2840-2848` and their callbacks in `src/server/ua_server_ns0.c:615-662,1536-1546`. The extra queue-size capability correctly follows the subscriptions build flag. The diagnostics test uses a server that has not started (`tests/server/check_server_ns0_diagnostics.c:39-46,1432-1439`) and restores all changed fields.
- The fixture registers the synchronous, zero-argument method under Objects at `tests/server/check_server_asyncop.c:266-274`. The two-call requests exercise the strict greater-than comparison and early return before result allocation at `src/server/ua_server_async.c:851-855,1068-1086`. The request borrows stack entries and literal identifiers. Both tests clear the owned response and dispose of the client.
- Existing tests cover Read and Write (`tests/server/check_server_asyncop.c:1150-1183,1274-1312`), Browse, Register, Unregister and Translate (`tests/server/check_services_view.c:930-964,1046-1174`), node management (`tests/server/check_services_nodemanagement.c:3672-3772`), and subscription and monitored-item limits (`tests/server/check_services_subscriptions.c:1583-1614,2518-2549,2621-2749,2792-2829`). The new Call coverage fills a genuine gap. The current async suite runs only with `UA_MULTITHREADING >= 100` (`tests/CMakeLists.txt:461-484`).
- I read the two-file diff and surrounding source. `git diff --check 3f45395..osa/osa-t04` passed. The developer's `tests.md` records 60 diagnostics checks and 73 async checks passing on Windows. I did not build, run tests or compile probes during this static review.
