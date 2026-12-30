# Approval checklist — osa-t04

**Status: SUBMITTED — PR https://github.com/open62541/open62541/pull/8912 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | open62541/open62541 |
| Upstream issue | https://github.com/open62541/open62541/issues/1413 |
| Task | osa-t04 — unit tests for OperationLimits and maxNodesPerMethodCall |
| Branch / commit | `osa/osa-t04` at `1d7e16d` (base `3f45395`), clone `G:\test\work\upstream\open62541`; fork branch `Elsa-is-My-Muse:fix/operation-limits-tests` |
| Diff scope | `tests/server/check_server_ns0_diagnostics.c`, `tests/server/check_server_asyncop.c` — 2 test files, 125 insertions / 36 deletions (no library code) |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST_CHANGES (all fixed), round 2: **APPROVE** (`ops/evidence/osa-t04/review.md`) |
| Upstream PR | https://github.com/open62541/open62541/pull/8912 (OPEN, mergeable) |
| Test evidence | `ops/evidence/osa-t04/tests.md`, `ops/evidence/osa-t04/resolution.md` |

## Summary of the patch

- `read_operationLimits` sets distinct non-zero values on all eight `ServerConfig` OperationLimits fields,
  reads each server node and asserts the returned `UInt32` equals the configured value (using
  `UA_Variant_hasScalarType` and symbolic node ids); covers `MaxMonitoredItemsQueueSize` too.
- New `AsyncMethodCallLimit` Check test case with a fixture that sets `maxNodesPerMethodCall = 2` before
  server startup: 2 calls at the limit succeed, 3 calls return `BadTooManyOperations` with no results.

## Verification

- Built with MinGW-w64 GCC 16.2.0 + CMake/Ninja + locally built libcheck on Windows:
  `check_server_ns0_diagnostics.exe` 60 checks / 0 failures; `check_server_asyncop.exe` 73 checks / 0 failures.
- Full suite not run on Windows; Linux CI in the PR will run the complete matrix.

## Follow-up

- Track https://github.com/open62541/open62541/pull/8912 for maintainer feedback; update
  `data/contributions.json` status when merged/closed.
