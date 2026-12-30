# osa-t27 Independent Verification — FujiNetWIFI/fujinet-firmware issue #2952

Date: 2026-12-31. Verifier did not modify the repository (no tracked edits, commits, pushes, PRs,
comments, labels, or assignments). All build/run work was done in a temporary ext4 directory in
WSL Ubuntu 22.04 and removed afterwards.

## Verdict: PASS

## 1. Repository state and issue check

- Repo: `G:/test/work/upstream/fujinet-firmware`, branch `osa/osa-t27`.
- `git rev-parse HEAD` = `cd848641ea686e789d066f14d46a3881ffd67bf0` (matches the task commit);
  parent `312685c91bf90393478d6e3ad6b341ae2f383b52`.
- `git status --porcelain` empty (clean tree) before and after verification.
- Issue #2952 via `gh api repos/FujiNetWIFI/fujinet-firmware/issues/2952`:
  `state=open`, `assignees=[]`, `comments=0`, `labels=[]`, author `01mashbookish`, title
  `[ftp] FTPS uploads can lose data in the middle of a file (mongoose mg_tls_send)`,
  created/updated `2026-12-30T10:14:04Z`.
- `timeline` count = 0.
- `gh pr list --state all --search "2952"` = `[]`. Open PRs (20 listed) are all unrelated
  (sio/atx, smb, nfs, libssh, display, afp, pico, media, adam, webui/rom, drivewire, rs232,
  network READ); none touches mongoose/FTPS/`mg_tls_send`. No competing PR.

## 2. Diff inspection

`git show --stat HEAD`: 2 files, +17/-7.

- `components_pc/mongoose/mongoose.c` (`mg_tls_send`, mbedTLS backend, `#if MG_TLS == MG_TLS_MBED`):
  - Non-throttled path now clamps `len` to `mbedtls_ssl_get_max_out_record_payload(&tls->ssl)`
    (returns `MG_IO_ERR` if `max <= 0`) before calling `mbedtls_ssl_write()`, so the
    `is_tls_throttled` path only reports as sent the single record MbedTLS actually buffered.
  - Throttled retry branch flushes `throttled_buf`/`throttled_len`, clears `is_tls_throttled` when
    the error is not WANT_READ/WANT_WRITE, and returns `MG_IO_WAIT` only while still throttled or
    when `n > 0` (those bytes were already counted), otherwise `MG_IO_ERR`.
- `components_pc/README.md`: vendored `mongoose` row documents the new local `mg_tls_send()`
  modification alongside the existing `mg_resolve()` note.

Code review: the clamp matches the MbedTLS contract (one record per `mbedtls_ssl_write`, returns
WANT_WRITE once the record is buffered), and the return-value logic is consistent with Mongoose's
`write_conn()`/throttled accounting. No unrelated changes. Note (as in dev report): vendored
Mongoose 7.22 upstream rewrote this logic (`60aad5b343`), so maintainers may prefer an upgrade;
this is a minimal local fix.

## 3. Build and test (independent, fresh ext4 clones of the repo)

Environment: WSL Ubuntu 22.04, GCC 11.4.0, CMake 3.22.1, MbedTLS 3.6.8 static libs built from
the official tarball at `~/osa_t27/mbedtls-install` (`MBEDTLS_VERSION=3.6.8`). Configured fresh
clones of commit `cd848641e` (fixed) and its parent `312685c91` (base) out-of-tree with
`cmake .. -DFUJINET_TARGET=ATARI -DCMAKE_BUILD_TYPE=Release -DMBEDTLS_ROOT_DIR=...`, with a
Linux-only `PATH` and the `python -> python3` shim (same environment workarounds as the dev
report). `smallbuf.so` and `sendlog.so` were rebuilt from the repro sources in
`repro/` (clamp `SO_SNDBUF`/`SO_RCVBUF` to 2048 so loopback exercises `WANT_WRITE`; count
`send()` results).

### 3a. Baseline (parent commit) under small-buffer reproduction — loses bytes, 3/3 fail

Command: `LD_PRELOAD="smallbuf.so sendlog.so" ./ftps_client_tests -tc="an upload over TLS to a
slow server is complete"`.

| Run | Result | Uploaded | SENDLOG |
|---|---|---|---|
| 1 | FAIL `REQUIRE( 982980 == 3000000 )` | 982,980 / 3,000,000 | ok=100 bytes=987722 eagain=377 short=325 err=0 |
| 2 | FAIL `REQUIRE( 982980 == 3000000 )` | 982,980 / 3,000,000 | ok=100 bytes=987706 eagain=374 short=328 err=0 |
| 3 | FAIL `REQUIRE( 982980 == 3000000 )` | 982,980 / 3,000,000 | ok=100 bytes=987722 eagain=366 short=322 err=0 |

Silent truncation reproduced: the server receives only ~1 MB of the 3 MB file while the test's
FTP control channel completes, matching the issue.

### 3b. Fixed commit under the same small-buffer reproduction — 5/5 pass

| Run | Result | Assertions | SENDLOG |
|---|---|---|---|
| 1 | SUCCESS | 72/72 | ok=280 bytes=3009422 eagain=898 short=914 err=0 |
| 2 | SUCCESS | 72/72 | ok=280 bytes=3009422 eagain=905 short=959 err=0 |
| 3 | SUCCESS | 72/72 | ok=280 bytes=3009406 eagain=882 short=999 err=0 |
| 4 | SUCCESS | 72/72 | ok=280 bytes=3009406 eagain=892 short=945 err=0 |
| 5 | SUCCESS | 72/72 | ok=280 bytes=3009406 eagain=902 short=917 err=0 |

All 3,000,000 payload bytes delivered (wire total 3,009,406–3,009,422 bytes = payload + TLS
record overhead) under hundreds of partial writes/EAGAINs; zero send errors.

### 3c. Fixed commit, default Linux buffers, full `ftps_client_tests` — 3/3 pass

`./ftps_client_tests` (all 8 cases): `test cases: 8 | 8 passed`, `assertions: 3138 | 3138 passed`
on all 3 runs.

### 3d. Mongoose-linked and policy ctests (fixed, MbedTLS 3.6.8)

Built targets: `ftps_client_tests`, `ftp_client_tests`, `tls_client_tests`,
`ftp_stream_tests`, `mg_http_completion_probe`.

`ctest -R "^(ftp_client_tests|ftps_client_tests|tls_client_tests|ftp_stream_tests|mg_http_completion_tests|no_build_ifdefs_in_fujidevice|no_system_bus_in_media)$" --output-on-failure`:
**7/7 passed** in 23.22 s (policy checks `no_build_ifdefs_in_fujidevice`,
`no_system_bus_in_media`, and `mg_http_completion_tests`, `tls_client_tests`, `ftp_client_tests`,
`ftps_client_tests`, `ftp_stream_tests`).

### 3e. Fujinet host build

Separate build dir configured with MbedTLS 3.6.8 and the extracted expat prefix:
`cmake --build . --target fujinet -j8` → **succeeds** (`[100%] Built target fujinet`,
6,685,360-byte binary, 0 warnings/0 errors in the log; `mongoose.c.o` compiled into the fujinet
target).

### 3f. Pre-existing GCC 11 `-Werror` failures (unrelated)

`cmake --build . --target apple2mg_tests` fails with
`-Werror=stringop-overread` in `tests/Apple2MGTests.cpp` (inlined `two_mg` at line 107, GCC 11
optimizer false positive), consistent with the dev report; `HD20MediaTests.cpp` is likewise
unrelated. The failures are in unrelated test files under GCC 11.4 and do not involve
`mongoose.c` or any changed file.

## 4. Cleanup

Temporary `~/osa_t27/verify` (clones, builds, preload libs, logs) removed from WSL. Repository
working tree still clean at `cd848641e` with no tracked modifications or untracked files.

## Summary

- Issue #2952 open, unassigned, 0 comments, no competing PR.
- Baseline reproduces silent byte loss under small buffers (982,980 of 3,000,000 bytes, 3/3 fail).
- Fixed commit passes 5/5 small-buffer runs (3,000,000 bytes each, 72/72 assertions), 8/8 default
  `ftps_client_tests` (3138 assertions) 3/3, 7/7 mongoose/policy ctests, and the `fujinet` host
  build.
- Diff is minimal and matches the root cause; only the mbedTLS `mg_tls_send()` path is changed.
- **PASS.**
