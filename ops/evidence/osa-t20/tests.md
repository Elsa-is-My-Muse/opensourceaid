# osa-t20 Independent Verification — contiki-ng/contiki-ng issue #3326

Result: **PASS**
Date: 2026-12-31 (local)
Repository: `G:/test/work/upstream/contiki-ng`

## 1. Repository state

- Branch: `osa/osa-t20`
- HEAD: `32df0757ceb0c2fa683c65bb8be141e767651ed1` — matches task commit.
- Parent/base: `3381f7fdfead82847506ecc6c0fe78e01d5e6acd` — matches task base.
- `git status --porcelain`: empty (clean tree).
- `git diff --check`: clean.
- Repo was not modified; all builds ran in temporary WSL copies extracted with `git archive`, which were deleted afterwards.

## 2. Issue #3326 state (`gh api`, 2026-12-31)

- `state`: **open**; `assignees`: `[]`; `comments`: 0; created 2026-11-29T22:38:04Z; not closed.
- Timeline events: none (no cross-references, assignments, or comments).
- Issue body confirms the bug: in `input()` the IPHC branch uses a runtime condition while `uncompress_hdr_iphc()` is compiled only under `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`; proposed fix is a preprocessor guard matching `output()`.
- Competing PRs:
  - `gh search prs --repo contiki-ng/contiki-ng "SICSLOWPAN_COMPRESSION_IPV6 OR uncompress_hdr_iphc OR 3326"` → 0 results.
  - Open PRs matching `sicslowpan` → #1311, #636, #1021, #952 only; all unrelated to compression modes.

## 3. Environment

- WSL2 Ubuntu 22.04: `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `Ubuntu clang version 14.0.0-1ubuntu1.1`, `GNU Make 4.3`.
- Base and HEAD trees extracted to temporary WSL directories via `git archive <commit> | tar -x` (LF content, no `.git`), leaving the branch/worktree untouched.

## 4. Baseline reproduction (base `3381f7fdf`)

Command:
```
cd examples/rpl-udp
make TARGET=native udp-client DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6
```

Result: **FAIL** (expected), exact issue error:
```
../../os/net/ipv6/sicslowpan.c: In function ‘input’:
../../os/net/ipv6/sicslowpan.c:2009:8: error: implicit declaration of function ‘uncompress_hdr_iphc’; did you mean ‘compress_hdr_ipv6’? [-Werror=implicit-function-declaration]
cc1: all warnings being treated as errors
make: *** [../../Makefile.include:565: build/native/obj/sicslowpan.o] Error 1
```

## 5. HEAD builds (`32df0757c`, `examples/rpl-udp`, `TARGET=native udp-client`, `-j4`, clean between variants)

| Variant | DEFINES / flags | rc | Warnings/errors | Link |
|---|---|---|---|---|
| IPV6 (no compression) | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | 0 | 0 | `LD build/native/udp-client.native` |
| Default (IPHC) | none | 0 | 0 | `LD ...udp-client.native` |
| IPHC explicit | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC` | 0 | 0 | `LD ...udp-client.native` |
| 6LORH | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH` | 0 | 0 | `LD ...udp-client.native` |
| IPV6 + sicslowpan driver | `DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,NETSTACK_CONF_NETWORK=sicslowpan_driver` | 0 | 0 | `LD ...udp-client.native` |
| IPV6 with clang | `CC=clang DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | 0 | 0 | `LD ...udp-client.native` |
| hello-world IPV6 | `examples/hello-world`, `TARGET=native hello-world`, IPV6 DEFINES | 0 | 0 | `LD ...hello-world.native` |

## 6. New `tests/01-compile-base` Makefile rule

Command:
```
cd tests/01-compile-base
make "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6" CI=1 WERROR=1
```

Result: **rc=0**; zero warnings/errors; log ends with:
```
  LD        build/native/udp-client.native
  LD        build/native/udp-server.native
```
The new entry `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 \` in `tests/01-compile-base/Makefile` is exercised by this rule and works with the harness's WERROR=1.

## 7. Sicslowpan packet-injection test (IPHC runtime regression)

```
cd tests/20-packet-parsing/packet-injector
make TARGET=native WERROR=1          # rc=0, 0 warnings/errors, LD build/native/packet-injector.native
cd tests/20-packet-parsing
bash ./02-test-sicslowpan.sh         # rc=0
```

Result: **72 SUCCESS, 0 FAILURE, 0 TIMEOUT** (72/72). Native node logs "Failed to open tun device... Running without network." as expected in unprivileged WSL; injection drives `sicslowpan_driver.input()` directly and the IPHC uncompress path is exercised.

## 8. Diff inspection

`git diff HEAD~1 HEAD` — 2 files, +6/-3:

- `os/net/ipv6/sicslowpan.c` (`input()`, ~line 2006): replaces the runtime `if(SICSLOWPAN_COMPRESSION > SICSLOWPAN_COMPRESSION_IPV6 && (<dispatch> & MASK) == IPHC)` with `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` around the IPHC branch, ending with `} else #endif` before the IPV6-dispatch `if`. Matches `output()`'s existing guard and the definition guard for `uncompress_hdr_iphc()`. In IPHC/6LORH modes the control flow is identical (`if(iphc) ... else if(ipv6) ...`); in IPV6 mode the dead call is removed and an IPHC-dispatched packet falls to the existing unknown-dispatch error branch (consistent with IPHC being disabled). No behavioral change for compiled IPHC path confirmed by 72/72 packet test.
- `tests/01-compile-base/Makefile`: adds `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 \` CI compile entry. Correctly mangled and run by `Makefile.compile-test`.

## 9. Cleanup

- Temporary WSL trees/logs (`~/osa20-test`, `/tmp/osa20-*`) removed.
- `git status --porcelain` in repo: empty; HEAD unchanged at `32df0757ceb0c2fa683c65bb8be141e767651ed1`.

## Notes / limits

- Not run: full CI matrix, clang-15/clang-tidy-15 (only clang 14 available), hardware/802.15.4 or Cooja runtime test in `SICSLOWPAN_COMPRESSION_IPV6` mode (compile-only fix; WSL has no tun/radio). These are the same gaps documented in the dev report.
- No push, PR, or comment was made.
