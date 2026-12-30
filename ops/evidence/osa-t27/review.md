# osa-t27 independent review — APPROVE

Reviewed osa/osa-t27 commit cd848641ea686e789d066f14d46a3881ffd67bf0 against its verified parent 312685c91bf90393478d6e3ad6b341ae2f383b52. No blocking findings for the FTPS truncation described in the supplied #2952 report.

## Write accounting

- components_pc/mongoose/mongoose.c:15189-15203 checks the signed payload limit before conversion, rejects nonpositive limits and caps even large size_t requests before writing. Positive short writes return the actual count. For the reported socket WANT_WRITE after record encryption, only the capped count is credited. A 17,234-byte request with a 16,383-byte limit leaves 851 bytes queued because write_conn and iolog remove only the credited prefix (9820-9828, 9589).
- Lines 15181-15187 retry the saved capped request once per call. Repeated WANT results retain the flag. Positive completion clears it and returns MG_IO_WAIT without charging the current queue again. A hard failure or zero returns MG_IO_ERR. No internal spin loop. Normal writable selection requires queued bytes after handshake (9977). A direct fresh zero-length call still passes zero through and treats a zero result as an error.
- Nonblocking limitations at 15195-15210 and 10238-10239 remain. Early credit assumes the record is already buffered, which the socket reproduction supports for WANT_WRITE. It does not establish that assumption for WANT_READ before payload consumption, when the saved queue pointer could refer to changed data. The separate empty-queue mg_tls_flush still clears throttling silently on hard failure. Neither behavior was introduced here.

## Evidence and policy

No tests changed. tests/FtpsClientTests.cpp:425-448 checks length and every byte of a 3 MB slow upload in 50 KB writes. tests/CMakeLists.txt:2955-2958 registers the host test with a 25-second timeout. Default Linux buffers passed even on base. Supplied small-buffer logs show 982,980 bytes received in all three base failures and success in all five fixed 3.6.8 and three fixed 2.28.8 runs with the reported 2 KiB socket settings. The developer reports targeted suites passing 7/7 and 5/5 respectively. Unrelated GCC 11 warnings blocked the full suite. No direct hard-error test was reported.

components_pc/README.md:16 documents the local modification. The focused two-file diff and imperative subsystem subject fit CONTRIBUTING.md:7-8,327-339,345-365. The rules cover assistants and prohibit tool/vendor attribution, including trailers. The commit complies. Repeat Fixes #2952 on its own line in any PR description.

Static review only. I changed no repository files, created no probes or tests, ran no builds, tests or probes, and made no upstream contact. Issue status and environment details come from the supplied evidence.
