# osa-t27 Developer Report — FujiNetWIFI/fujinet-firmware issue #2952

## Status

Fix implemented, built and tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1) against
MbedTLS 3.6.8 (the reporter's version) and MbedTLS 2.28.8 (the Ubuntu 24.04 CI line), and
committed locally on `osa/osa-t27`. Nothing was pushed, commented, labelled, assigned, or opened
upstream.

- **Repository:** `G:/test/work/upstream/fujinet-firmware` (cloned 2026-12-30 from
  `https://github.com/FujiNetWIFI/fujinet-firmware.git`, default branch `master`).
- **Branch:** `osa/osa-t27`, base `312685c91bf90393478d6e3ad6b341ae2f383b52` (`master`,
  `[media] Read ATX files with ATXMedia (#2963)`).
- **Commit:** **`cd848641ea686e789d066f14d46a3881ffd67bf0`** —
  `[fujinet-pc] Keep the rest of a throttled mbedTLS write`.
  Author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (repo-local `user.name` set to
  match the earlier task; no AI attribution trailer, per `CONTRIBUTING.md`).
- Working tree clean after the commit (`git status --short` empty; `build/` is git-ignored).

## Issue / policy verification

Checked read-only with `gh` on 2026-12-30 ~19:37Z–20:05Z; no upstream actions were taken:

- `gh api repos/FujiNetWIFI/fujinet-firmware/issues/2952` → `state=open`, `assignees=[]`,
  `comments=0`, labels `[]`, created/updated `2026-12-30T10:14:04Z`, author `01mashbookish`,
  title `[ftp] FTPS uploads can lose data in the middle of a file (mongoose mg_tls_send)`.
- `gh api repos/FujiNetWIFI/fujinet-firmware/issues/2952/timeline --paginate --jq length` → `0`.
- `gh pr list --state all --search "2952"` → `[]`; `gh api -X GET search/issues -f
  q='repo:FujiNetWIFI/fujinet-firmware 2952'` returns only the issue itself.
- Keyword PR search `repo:FujiNetWIFI/fujinet-firmware is:pr mg_tls_send OR FTPS OR ftps OR
  mbedtls` → 20 closed historical PRs only (including #2932 `[ftp] Support FTPS`, which added the
  test, and #2596 TLS client); **no open PR fixes #2952**.
- All 20 open PRs listed (`gh pr list --state open --limit 100`): none touches `mongoose.c`,
  `fnTcpClientSecure`, FTPS, or `FtpsClientTests.cpp`.
- `git branch -r` in the clone: only `origin/test-ftp-dir-parse` matches ftp/tls/mongoose; it is an
  unrelated directory-parsing branch. No `osa/osa-t27` existed.
- Repo meta: GPL-3.0, default `master`, not archived, pushed `2026-12-30T18:51:15Z`, 152 open
  issues.
- Policy read: `CONTRIBUTING.md`, `AGENTS.md`, `docs/cpp-style.md`, `components_pc/README.md`,
  `tests/README.md`. AI-assistant-aware; no CLA. Relevant rules followed: host tests live in
  `tests/` (`tests/CMakeLists.txt`); short comments; one concern per PR; imperative commit subject
  with optional `[subsystem]` prefix; no AI tool/vendor named in code, comments, commit message or
  PR text (including `Co-Authored-By:`); `Fixes #2952` belongs on its own line in the PR
  description; vendored-component README states upstream/version/license/local modifications; a
  build must not leave scratch files in the source tree.
- The issue notes that vendored Mongoose 7.22 changed this code (upstream commit `60aad5b343`,
  "handle partial send after throttled", between tags 7.20 and 7.22). Maintainers may still prefer
  upgrading Mongoose; this task keeps the fix minimal in the vendored 7.20 file as scoped.

## Root cause

`mg_tls_send()` in `components_pc/mongoose/mongoose.c` (mbedTLS backend, `#if MG_TLS ==
MG_TLS_MBED`, line 15176 at base) is the mbedTLS branch used by the PC build (`MG_TLS=1`):

```c
n = was_throttled ? mbedtls_ssl_write(&tls->ssl, tls->throttled_buf,
                                      tls->throttled_len) /* flush old data */
                  : mbedtls_ssl_write(&tls->ssl, (unsigned char *) buf,
                                      len);  // encrypt current data
...
if (c->is_tls_throttled) {
  tls->throttled_buf = (unsigned char *)buf;
  tls->throttled_len = len;
  return (long) len;  // already encripted that when throttled
}
```

In MbedTLS (both 2.28 `ssl_write_real()` in `library/ssl_msg.c` and 3.6, verified against the
sources), `mbedtls_ssl_write()` clamps `len` to `mbedtls_ssl_get_max_out_record_payload()`
(16383 for TLS 1.3 on 3.6.x, 16384 on 2.28 TLS 1.2), copies and encrypts **at most one record**
into its output buffer, then flushes it. If the socket returns `WANT_WRITE` (or accepts only part
of the record), it returns `MBEDTLS_ERR_SSL_WANT_WRITE` with `out_left > 0`; only the clamped
record is buffered. Mongoose's code then reported the whole original `len` as sent, so
`write_conn()`/`iolog()` deleted `len` bytes from `c->send` and the bytes past the first record
were lost. That matches the issue's numbers exactly: `len` 17234, record 16383, 851 bytes lost
mid-file, while the FTP control channel still completed with `226`.

The throttled retry branch also returned `MG_IO_WAIT` for any result from `mbedtls_ssl_write()`,
including a hard error, hiding flush failures; that is now `MG_IO_ERR` unless the record is still
throttled or the flush completed (`n > 0`, already counted).

## Changed files

Commit `cd848641ea686e789d066f14d46a3881ffd67bf0` (2 files, +17/−7):

1. `components_pc/mongoose/mongoose.c` — `mg_tls_send()` (mbedTLS backend):
   - non-throttled path clamps `len` to `mbedtls_ssl_get_max_out_record_payload()` (and returns
     `MG_IO_ERR` if it is `<= 0`) before `mbedtls_ssl_write()`, so a `WANT_WRITE` after buffering
     one record only ever reports the bytes that MbedTLS actually holds; the throttled retry
     passes the already-clamped length;
   - throttled retry branch returns `MG_IO_WAIT` when still throttled (`WANT_READ`/`WANT_WRITE`)
     or when the flush completed (`n > 0`; those bytes were counted when first buffered), else
     `MG_IO_ERR` so a hard socket error is not swallowed;
   - comments in the changed lines updated (the old "already encripted that when throttled" claim
     is now true only because of the clamp, and is reworded).
2. `components_pc/README.md` — vendored `mongoose` row now also lists the `mg_tls_send()` local
   modification beside the existing `mg_resolve()` one.

No test file changes: `tests/FtpsClientTests.cpp` with `an upload over TLS to a slow server is
complete` (3,000,000 bytes in 50,000-byte writes, server sleeps 300 ms) already exists at the base
commit (added by PR #2932, commit `d14cf5b41`) and is wired in `tests/CMakeLists.txt`
(`ftps_client_tests`, TIMEOUT 25). Full diff saved at `fix.patch` in this directory.

## Build environment (WSL Ubuntu 22.04, no sudo, no system libmbedtls-dev)

- Built MbedTLS 3.6.8 (official release tarball) and 2.28.8 (tag archive) from source with CMake
  into `~/osa_t27/mbedtls-install` and `~/osa_t27/mbedtls-228-install`; C sources are static
  (`libmbedtls.a`, `libmbedx509.a`, `libmbedcrypto.a`), which is what `fujinet_pc.cmake` requires.
- Configured the repo directly with
  `cmake .. -DFUJINET_TARGET=ATARI -DCMAKE_BUILD_TYPE=Release -DMBEDTLS_ROOT_DIR=<prefix>`
  (equivalent to what `./build.sh -p ATARI` configures).
- Two WSL environment issues worked around: the inherited Windows `PATH` contains
  `/mnt/d/000_soft/mingw/include`, which CMake's `find_path` picked for ZLIB and broke libssh
  builds (fixed with a clean Linux `PATH`); and `/usr/bin/python` is missing while
  `fujinet_pc.cmake` calls `python` (fixed with a `python -> python3` shim directory).

## Commands and results

All commands from `G:/test/work/upstream/fujinet-firmware` (WSL paths `/mnt/g/...`); saved logs are
in `logs/`, reproduction helpers in `repro/`.

1. **Plain Linux run on the unpatched base** — `./ftps_client_tests -tc="an upload over TLS to a
   slow server is complete"` → **passes** (`logs/base-plain.log`). On Linux the loopback socket
   buffers autotune so the whole 3,000,000 bytes fit in the kernel send buffer during the server's
   300 ms sleep, and `epoll`/`poll` only reports writable when at least half of `SO_SNDBUF` is
   free, so a 16 KB record always fits and the backend never sees `WANT_WRITE` without the
   preload. macOS reports writable with less room, which is why the reporter saw it every time.

2. **Reproduction on base** — with `LD_PRELOAD="repro/smallbuf.so repro/sendlog.so"`
   (`smallbuf.c` clamps `SO_SNDBUF` to 2048 and the listener's `SO_RCVBUF` to 2048 to mimic the
   macOS writable/small-buffer behaviour, `sendlog.c` counts `send()` results):
   ```
   === base (unpatched mongoose.c) small-buffer run 1 (mbedTLS 3.6.8) ===
   FtpsClientTests.cpp:444: FATAL ERROR: REQUIRE( server.uploaded.size() == FILE_SIZE ) is NOT correct!
     values: REQUIRE( 982980 == 3000000 )
   SENDLOG ok=100 bytes=987722 eagain=335 short=317 err=0
   ```
   Runs 2 and 3: `982980 == 3000000`, `SENDLOG ok=100 bytes=987706 eagain=342 short=312` and
   `eagain=337 short=314`. 3/3 fail, ~1 MB of 3 MB delivered, matching the reported silent
   truncation (`logs/base-smallbuf-run{1,2,3}.log`). Earlier ad-hoc runs also saw 999363 bytes.

3. **Fixed, same reproduction (mbedTLS 3.6.8)** — 5/5 pass, all 72 assertions:
   ```
   fixed-smallbuf-run1.log: Status: SUCCESS!  SENDLOG ok=280 bytes=3009422 eagain=893 short=992 err=0
   fixed-smallbuf-run2.log: Status: SUCCESS!  SENDLOG ok=280 bytes=3009406 eagain=884 short=1000 err=0
   fixed-smallbuf-run3.log: Status: SUCCESS!  SENDLOG ok=280 bytes=3009406 eagain=880 short=986 err=0
   fixed-smallbuf-run4.log: Status: SUCCESS!  SENDLOG ok=280 bytes=3009422 eagain=873 short=1000 err=0
   fixed-smallbuf-run5.log: Status: SUCCESS!  SENDLOG ok=280 bytes=3009406 eagain=890 short=993 err=0
   ```
   The wire total is 3,000,000 payload bytes + 9,406 bytes of TLS record overhead; hundreds of
   partial writes/`EAGAIN`s occurred and no bytes were lost.

4. **Fixed, full `ftps_client_tests` binary (all 8 cases, default Linux buffers, mbedTLS 3.6.8)**
   — 3/3 pass: `test cases: 8 | 8 passed`, `assertions: 3138/3137/3138 passed`
   (`logs/fixed-plain-run{1,2,3}.log`).

5. **ctest, MbedTLS 3.6.8** — `ctest -R "^(ftp_client_tests|ftps_client_tests|tls_client_tests|
   ftp_stream_tests|mg_http_completion_tests|no_build_ifdefs_in_fujidevice|
   no_system_bus_in_media)$" --output-on-failure` → **7/7 passed** in 26.0 s
   (`logs/ctest-mbedtls-3.6.8.log`). These are the two policy checks plus every test target that
   links `mongoose.c` (`ftp_client_under_test`, `mg_http_completion_probe`).

6. **MbedTLS 2.28.8 build** (separate build dir `~/osa_t27/build228`, out of tree) — same five
   mongoose-linked targets build clean; ctest **5/5 passed** in 23.6 s
   (`logs/ctest-mbedtls-2.28.8.log`); small-buffer reproduction 3/3 pass
   (`logs/fixed-smallbuf-228-run{1,2,3}.log`, `SENDLOG ok=282 bytes=3008220/3008219/3008219
   eagain=888/904/892 short=970/951/950`).

7. **Full host build (`fujinet` target)** — see "Full build" below.

## Full build

The in-repo `build/` on `/mnt/g` stalls in `build_version_pc.py`'s `git diff --name-only` over
the 9p filesystem (still in uninterruptible I/O after 2.5 min), so the full build was run on an
ext4 copy of the committed branch (`~/osa_t27/repo`, same commit `cd848641e`):

- `cmake --build . --target fujinet -j16` with MbedTLS 3.6.8 → **succeeds** (`[100%] Built
  target fujinet`, 6,685,360-byte binary, 0 warnings; `logs/build-fujinet-ext4.log`). This
  compiled `components_pc/mongoose/mongoose.c` with the `fujinet` target's own flags as well
  (`CMakeFiles/fujinet.dir/components_pc/mongoose/mongoose.c.o`). WSL has no `libexpat1-dev`, so
  its headers/`libexpat.so` were extracted from the `apt-get download`ed `.deb` into a prefix and
  passed via `-DCMAKE_CXX_FLAGS`/`-DCMAKE_EXE_LINKER_FLAGS` (`logs/cmake-ext4.log`).
- `cmake --build . -j16` (every target, including all tests) stops at 35% on GCC 11.4 `-Werror`
  `-Werror=stringop-overread` warnings in `tests/Apple2MGTests.cpp` (lines 2/107) and
  `tests/HD20MediaTests.cpp` (lines 109/137) — pre-existing GCC 11 optimizer false positives in
  unrelated tests, matching the scout's GCC 11 vs CI GCC 13 caveat. No error or warning is in
  `mongoose.c` or any file touched by this change (`logs/build-all-ext4-gcc11.log`). Because those
  two test binaries do not build under GCC 11.4, the full ctest suite could not be run here; the
  policy checks and all five mongoose-linked test targets did build and pass (items 5 and 6).

## Gaps / notes for the next step

- No upstream push, PR, comment, label or assignment was made; the commit is local on
  `osa/osa-t27` in `G:/test/work/upstream/fujinet-firmware`.
- PR description for a future human submission should be short, say why the change exists and
  where to look, and carry `Fixes #2952` on its own line; no AI attribution/footer (per
  `CONTRIBUTING.md`).
- The committed test `ftps_client_tests` does not fail on Linux default buffers (pre-fix); the
  `repro/smallbuf.c` preload is only an environment aid to exercise the same `WANT_WRITE` path on
  Linux, not part of the change.
- Only the mbedTLS `mg_tls_send()` variant was changed (as scoped). The built-in TLS (`MG_TLS=3`)
  and OpenSSL backends were not touched.
- `mg_tls_flush()` keeps its `void` signature; a hard flush error in the path where `c->send` is
  already empty still clears the throttled flag without surfacing an error (pre-existing, outside
  this fix). Likewise `mg_tls_send()` still treats `WANT_READ` from `mbedtls_ssl_write()` as
  throttled, as in 7.20.
- The issue notes vendored Mongoose 7.22 rewrote this logic (upstream `60aad5b343`); maintainers
  may prefer an upgrade over this local patch. The local fix is deliberately the clamp suggested
  in the issue plus error propagation, keeping the existing throttling model.
- The full ctest suite (all ~80 test binaries + dist/webui target) was not run end to end here:
  GCC 11.4 rejects two unrelated test files under `-Werror=stringop-overread`, and `dist`/webui
  was not built. The `fujinet` host executable itself builds cleanly with the change.
