# osa-t20 Developer Report — contiki-ng/contiki-ng issue #3326 (SICSLOWPAN_COMPRESSION_IPV6 build failure)

## Issue / policy verification (pre-flight, re-checked 2026-12-31 ~00:25 local / 2026-12-30 ~16:25Z)

- `gh api repos/contiki-ng/contiki-ng/issues/3326`:
  `{"state":"open","assignees":[],"comments":0,"labels":[],"updated_at":"2026-11-29T22:38:04Z"}` (created 2026-11-29T22:38:04Z). Unassigned, unlabelled, 0 comments.
- `gh api repos/contiki-ng/contiki-ng/issues/3326/comments` → `0`.
- `gh api repos/contiki-ng/contiki-ng/issues/3326/timeline --jq '.[] | .event'` → **no events** (no cross-reference, assignment, or comment).
- Competing-PR checks:
  - `gh search prs --repo contiki-ng/contiki-ng "uncompress_hdr_iphc OR SICSLOWPAN_CONF_COMPRESSION OR SICSLOWPAN_COMPRESSION_IPV6 OR 3326" --json number,title,state --jq 'length'` → **0**.
  - `gh pr list --repo contiki-ng/contiki-ng --state open --limit 200 --search "sicslowpan OR compression OR 3326"` → only unrelated open PRs (#636, #1311, #1021, #3292, #952); none touches `sicslowpan.c` compression modes.
  - `gh search prs "sicslowpan"` → no open PR for this issue; recent merged sicslowpan PRs (#3135, #2766, #2274, #2509, #2794, #2594, #2765, #3307) predate the issue.
  - Open PR count at check time: 119 (was 118 at dispatch; the new PR is unrelated).
- Issue body confirmed: building with `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` fails at `os/net/ipv6/sicslowpan.c:2009` with `error: implicit declaration of function 'uncompress_hdr_iphc' [-Werror=implicit-function-declaration]`; `uncompress_hdr_iphc()` is only defined under `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`; proposed fix is a preprocessor guard around the IPHC branch in `input()`, matching `output()`.
- `doc/project/Contributing.md` (read from clone):
  - Contributions via GitHub PR; one single focus per PR; rebase on latest target branch; bug fixes go to `release-X.Y` if any, else `develop` (no release branch in this clone; `develop` is default and tip of the issue's repro commit lineage).
  - "For new features, GitHub Action tests are mandatory. For bug fixes, they are strongly encouraged." Passing all CI tests is a strict requirement before merging.
  - ISO C11/GCC 4.7 subset, valid copyright/licence headers, code style, Doxygen encouraged.
  - **No AI-assistance clause or disclosure requirement found.** No assignment/claim gate. Nothing in policy blocks this work.
  - Per task instruction ("no AI attribution unless repo requires"), the commit carries no AI/Co-Authored-By trailer.
- No upstream comments, pushes, forks, or PRs were made. Only this report was written in the hub.

## Repository / branch / commit

- Clone: `G:/test/work/upstream/contiki-ng` from `https://github.com/contiki-ng/contiki-ng.git` (was absent).
- Default branch: `develop`. Base: `origin/develop` = `3381f7fdfead82847506ecc6c0fe78e01d5e6acd` ("Merge pull request #3343 ...", 2026-12-27). (`master` is not the default; PR target per Contributing.md is `develop` unless a release branch exists.)
- Branch: `osa/osa-t20` (created from `develop`).
- Commit: `32df0757ceb0c2fa683c65bb8be141e767651ed1` — `sicslowpan: fix build with SICSLOWPAN_COMPRESSION_IPV6`
  - Author/committer: `elsa <chenkanghao001@outlook.com>` (environment git identity).
  - 2 files changed, 6 insertions(+), 3 deletions(-). Working tree clean after build-artifact cleanup.
- Not pushed.

## Changed files (commit `32df0757`)

1. `os/net/ipv6/sicslowpan.c` (`input()`, around line 2006)
   - Replaced the runtime condition `if(SICSLOWPAN_COMPRESSION > SICSLOWPAN_COMPRESSION_IPV6 && (<dispatch> & MASK) == IPHC)` with `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` around the IPHC branch, closing the guard with `} else #endif` before the `SICSLOWPAN_DISPATCH_IPV6` branch.
   - Effect: in `SICSLOWPAN_COMPRESSION_IPV6` (0, "no compression") mode the dead call to `uncompress_hdr_iphc()` and the unreachable IPHC test are not compiled; a received IPHC-dispatched packet now falls into the existing "unknown dispatch ... or IPHC disabled" error branch. In IPHC (1) and 6LORH (2) modes the generated control flow is identical to before (`if (iphc) ... else if (ipv6) ... else ...`).
   - Guard matches the definition block (`#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`, line 531 / `uncompress_hdr_iphc` at line 1102) and `output()`'s existing `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` call to `compress_hdr_iphc()` (line 1713). `compress_hdr_ipv6()` and its call in `output()` were already `#if SICSLOWPAN_COMPRESSION == SICSLOWPAN_COMPRESSION_IPV6`.
2. `tests/01-compile-base/Makefile`
   - Added CI compile entry `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 \` to `EXAMPLES`. This runs the issue's exact example/target with the "no compression" mode in the `compile-base` GitHub Actions job (part of the PR CI matrix in `.github/workflows/build.yml`) with the harness's `WERROR=1` and Clang-warning pass on Linux. Previously no CI test built this configuration.

### Related config correctness check (no further code change made)

- `SICSLOWPAN_COMPRESSION` is derived from `SICSLOWPAN_CONF_COMPRESSION` in `os/net/ipv6/uipopt.h:456-460` (default `SICSLOWPAN_COMPRESSION_IPHC`), and `os/contiki-default-conf.h:221-223` defaults `SICSLOWPAN_CONF_COMPRESSION` to IPHC; the `DEFINES=` override works as documented.
- In IPV6 mode `output()` calls `compress_hdr_ipv6()` (adds 1-byte IPv6 dispatch + 40-byte header; `uncomp_hdr_len` initialised to `UIP_IPH_LEN`), and `input()`'s IPv6-dispatch branch strips the 1-byte dispatch, copies the 40-byte header and advances `uncomp_hdr_len`/`packetbuf_hdr_len` symmetrically — consistent, no further guard needed.
- Pre-existing observations, deliberately **not** changed to keep the fix minimal: `sicslowpan_init()`'s address-context initialisation is guarded with `#if SICSLOWPAN_COMPRESSION == SICSLOWPAN_COMPRESSION_IPHC` (line 2161) rather than `>=`, so 6LORH mode does not initialise `addr_contexts[0]` (unrelated to the IPV6 build failure; 6LoRH itself is unimplemented — `add_6lorh_hdr()`/`digest_6lorh_hdr()` are empty); two docs (`doc/programming/IPv6-over-BLE.md`, `examples/platform-specific/cc26x0-cc13x0/ble-ipv6/README.md`) reference a non-existent `SICSLOWPAN_COMPRESSION_HC06` macro (documentation-only nit).

## Exact commands and results

### Environment

- Windows 11 host; builds executed in WSL2 **Ubuntu 22.04.5 LTS** (`gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, GNU Make 4.3, `Ubuntu clang version 14.0.0-1ubuntu1.1`, Python 3.10.12). Source tree accessed via `/mnt/g/test/work/upstream/contiki-ng` (no submodules needed for the native target; `arch/platform/native` is in-tree).
- Note: global `core.autocrlf=true` causes CRLF in the Windows worktree; git indexes/commits LF normally (verified: committed patch contains 0 CR bytes; `git diff --check` clean). Shell test scripts were run from a temporary LF-normalised copy under `~/osa20-pkt` inside WSL.

### Reproduction on baseline (before fix)

```
cd examples/rpl-udp
make TARGET=native udp-client DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6
```
Result: **FAIL**, exactly matching the issue:
```
../../os/net/ipv6/sicslowpan.c: In function ‘input’:
../../os/net/ipv6/sicslowpan.c:2009:8: error: implicit declaration of function ‘uncompress_hdr_iphc’; did you mean ‘compress_hdr_ipv6’? [-Werror=implicit-function-declaration]
cc1: all warnings being treated as errors
make: *** [../../Makefile.include:565: build/native/obj/sicslowpan.o] Error 1
```

### Builds after fix (WSL, `TARGET=native`, `examples/rpl-udp`, `udp-client`, `-j4`, `-Werror` on by default)

| Variant | Command (DEFINES) | Result |
|---|---|---|
| No compression (issue repro) | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | rc=0, no warnings/errors, `LD build/native/udp-client.native` |
| Default (IPHC) | (none) | rc=0, no warnings/errors |
| IPHC explicit | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC` | rc=0, no warnings/errors |
| 6LORH | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH` | rc=0, no warnings/errors |
| No compression + sicslowpan driver | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,NETSTACK_CONF_NETWORK=sicslowpan_driver` | rc=0, no warnings/errors |
| `examples/hello-world` native, no compression | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | rc=0; log shows `CC ../../os/net/ipv6/sicslowpan.c`, `LD build/native/hello-world.native` |

### Clang build (no-compression mode)

```
cd examples/rpl-udp
make -j4 TARGET=native udp-client CC=clang DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6
```
Result: **rc=0**, no warnings/errors (clang 14.0.0; CI uses clang-15 + clang-tidy-15, not available here).

### New CI compile test executed through the actual harness rule

```
cd tests/01-compile-base
make "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6" CI=1 WERROR=1
```
(the mangled rule name for `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` in `Makefile.compile-test`).
Result: **rc=0**; cleaned and built `examples/rpl-udp` with `TARGET=native`, `DEFINES=...`, ending in `LD build/native/udp-client.native` and `LD build/native/udp-server.native`; no `summary` failure entry was produced. (Before the fix, the equivalent build of `udp-client` failed as shown above.)

### Runtime regression test of the touched `input()` path (default IPHC mode)

```
cd tests/20-packet-parsing
make -C packet-injector TARGET=native WERROR=1
bash ./02-test-sicslowpan.sh   # run from LF-normalised copy in WSL; binary from the build above
```
Result: build **rc=0**; test **rc=0**: **72/72 injected 6LoWPAN packets SUCCESS**, 0 FAILURE, 0 TIMEOUT. (The native node logs `Failed to open tun device (you may be lacking permission). Running without network.` — expected in unprivileged WSL; packet injection drives `sicslowpan_driver.input()` directly.)

### Cleanup / state

- Build artifacts removed (`make TARGET=native clean` in `examples/rpl-udp`, `examples/hello-world`, `tests/20-packet-parsing/packet-injector`; temporary `summary`/`sizes.log` removed; `~/osa20-pkt` removed).
- `git status --short` → clean; `git diff --check` → clean.

## Known gaps / unverified items

1. **No runtime packet test in `SICSLOWPAN_COMPRESSION_IPV6` mode.** The fix is compile-only and was verified by compilation (GCC 11.4, clang 14) plus the IPHC-mode packet-injection regression test. A live no-compression send/receive over a real 802.15.4 link or Cooja was not run; WSL has no tun/802.15.4 device permission.
2. **Full CI not run.** Only the new `compile-base` rule, the six targeted native builds, the clang build, and `02-test-sicslowpan.sh` were executed. The whole `tests/01-compile-base`, `compile-arm-ports`, simulation (Cooja), macOS runner, and the CI Clang pass with `clang-15`/`clang-tidy-15` were not run (those tool versions are absent in WSL; clang 14 was used).
3. **6LORH mode** was compile-tested only (no runtime test; 6LoRH dispatch handling is a pre-existing stub).
4. **CI entry scope:** the added regression is a native `rpl-udp` build in the `compile-base` job; it covers the `sicslowpan.c` IPV6-mode compile regression but does not build for an actual 6LoWPAN hardware target (sicslowpan.c is compiled by the native target because `MAKE_NET_IPV6` includes the whole `os/net/ipv6` module, as the issue notes).
5. **Maintainer acceptance / upstream submission:** nothing pushed or submitted; the human owner must decide whether to open a PR (target branch `develop`; no `release-*` branch present at base `3381f7fdf`) and whether a `Co-Authored-By`/AI disclosure trailer is desired, since the repo policy neither requires nor forbids it and the hub task instruction was to omit AI attribution.
6. **Pre-existing 6LORH `sicslowpan_init()` guard** (`== IPHC` instead of `>= IPHC`) and stale docs mentioning `SICSLOWPAN_COMPRESSION_HC06` were observed but left untouched as out of scope for this minimal fix.
