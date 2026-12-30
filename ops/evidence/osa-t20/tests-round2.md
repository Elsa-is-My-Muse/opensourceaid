# osa-t20 round-2 independent testing / verification — contiki-ng issue #3326

Result: **PASS**

- Date: 2026-12-30 (UTC ~16:40–16:50Z)
- Repository: `G:/test/work/upstream/contiki-ng`
- Branch: `osa/osa-t20`; HEAD: `9dd104234b3815e79726250b97aedefbb4df5fef` (matches task)
- Base: `3381f7fdfead82847506ecc6c0fe78e01d5e6acd`
- Changes vs base: 2 files, +9/-3 (`os/net/ipv6/sicslowpan.c`, `tests/01-compile-base/Makefile`); commits `32df0757c` + `9dd104234`.

## 1. Tree / issue pre-checks

- `git status --porcelain` → empty (clean tree); `git diff --check` → clean; HEAD and branch match the task.
- `gh api repos/contiki-ng/contiki-ng/issues/3326`:
  `state=open`, `title="SICSLOWPAN_COMPRESSION_IPV6 (no compression) fails to compile: implicit declaration of uncompress_hdr_iphc"`, `assignees=[]`, `labels=[]`, `comments=0`, `created_at=2026-11-29T22:38:04Z`, `updated_at=2026-11-29T22:38:04Z`.
- `gh api .../issues/3326/comments` → `0`; `.../timeline` events → `[]` (no events).
- No tracked files edited; nothing committed, pushed, or commented.

## 2. Environment

- WSL2 Ubuntu 22.04.5 LTS, `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, GNU Make 4.3, `Ubuntu clang version 14.0.0-1ubuntu1.1`.
- Builds were run in a throwaway WSL ext4 copy of the working tree (`rsync -a --exclude .git --exclude build` to `~/osa20-r2-src`) so the repository working tree was never written to. The checkout on `/mnt/g` carries CRLF line endings; `Makefile`/`Makefile.*`/`*.mk`/`*.sh` were LF-normalised **only in the throwaway copy** (as the dev report also did). Source `.c`/`.h` files were not modified.
- Default native flags include `-Wall -Werror`.

## 3. Targeted native builds (`examples/`, `TARGET=native`, `-j4`, after `make TARGET=native clean`)

All rows: `rc=0`, 0 `warning:`/`error:` lines, link line `LD build/native/...` present, `sicslowpan.c` compiled.

| Variant | Directory / target | `DEFINES=` (+ extras) | Result |
|---|---|---|---|
| No compression, no fragmentation | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | PASS (rc=0, 0 warn/err) |
| No compression, default frag | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | PASS |
| IPHC, no fragmentation | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC,SICSLOWPAN_CONF_FRAG=0` | PASS |
| IPHC default | `examples/rpl-udp` udp-client | (none) | PASS |
| IPHC explicit | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC` | PASS |
| 6LORH, no fragmentation | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH,SICSLOWPAN_CONF_FRAG=0` | PASS |
| 6LORH, default frag | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH` | PASS |
| No compression + sicslowpan driver, no frag | `examples/rpl-udp` udp-client | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0,NETSTACK_CONF_NETWORK=sicslowpan_driver` | PASS |
| hello-world, no compression, no frag | `examples/hello-world` hello-world | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | PASS |
| Clang 14, no compression, no frag | `examples/rpl-udp` udp-client `CC=clang` | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | PASS; `strings build/native/obj/sicslowpan.o` → `Ubuntu clang version 14.0.0-1ubuntu1.1` |

## 4. CI harness rules (`tests/01-compile-base`)

```
cd tests/01-compile-base
make "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6" \
     "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG_@-@_0" \
     CI=1 WERROR=1
```

- Result: **rc=0**, no `summary` failure file. Log lines:
  - `Building: rpl-udp/ DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 for target native` → `LD build/native/udp-client.native`, `LD build/native/udp-server.native`
  - `Building: rpl-udp/ DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0 for target native` → `LD build/native/udp-client.native`, `LD build/native/udp-server.native`

Both the original and the combined `FRAG=0` entries pass.

## 5. sicslowpan packet regression test (`tests/20-packet-parsing`)

```
make -C packet-injector TARGET=native WERROR=1   # rc=0, 0 warn/err
bash ./02-test-sicslowpan.sh                     # rc=0
```

- **72 SUCCESS lines, 0 FAILURE, 0 TIMEOUT** (72/72). Default IPHC mode; packet injection drives `sicslowpan_driver.input()` directly; the native node's "without tun" message is expected in unprivileged WSL.

## 6. Red / base checks (in throwaway copies; read-only `git show` from repo)

- Base `3381f7fdf` `sicslowpan.c`, `rpl-udp/native` with `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` (default frag): rc=2, `../../os/net/ipv6/sicslowpan.c:2009:8: error: implicit declaration of function ‘uncompress_hdr_iphc’ ... [-Werror=implicit-function-declaration]` — matches issue #3326.
- Base with `...,SICSLOWPAN_CONF_FRAG=0`: same rc=2 implicit-declaration error.
- Commit 1 `32df0757c` `sicslowpan.c`, IPV6 + `SICSLOWPAN_CONF_FRAG=0`: rc=2, `../../os/net/ipv6/sicslowpan.c:1884:12: error: unused variable ‘frag_size’ [-Werror=unused-variable]` — confirms the review P1 was real; the same file with IPV6 default frag builds rc=0. Commit 2 `9dd104234` fixes it (see matrix above).

## 7. Diff inspection (brief)

- `sicslowpan.c`:
  - `frag_size` declaration now guarded by `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`; all uses (lines 1938/1965/1981 inside `#if SICSLOWPAN_CONF_FRAG`, 2011 inside `>= IPHC`, 2088/2097/2112 inside `#if SICSLOWPAN_CONF_FRAG`) are covered by that condition. `frag_offset` remains unguarded and is still used outside frag guards — correct.
  - `input()` dispatch: IPHC branch wrapped in `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC ... } else #endif`, followed by the `SICSLOWPAN_DISPATCH_IPV6` branch and the existing `else` error branch. In IPHC/6LORH configs control flow is unchanged; in IPV6 config an IPHC dispatch falls into the "unknown dispatch ... or IPHC disabled" error path. Guard matches the `uncompress_hdr_iphc()` definition block and `output()`'s guard.
- `tests/01-compile-base/Makefile`: two `rpl-udp/native:DEFINES=...` entries (IPV6; IPV6 + FRAG=0), consistent with the harness `=`/`,` delimiting.
- No unrelated changes; total diff +9/-3.

## 8. Cleanup / repo state after verification

- Throwaway WSL copies (`~/osa20-r2-src`, `~/osa20-r2-red`) and `/tmp` logs removed.
- `git status --porcelain` in the repo → empty; `git diff --check` → clean; HEAD unchanged at `9dd104234b3815e79726250b97aedefbb4df5fef`.

## 9. Notes / caveats

- Verification was compile-only for `SICSLOWPAN_COMPRESSION_IPV6` (with/without frag) plus runtime packet-injection in default IPHC mode; no live 802.15.4/no-compression send/receive was run (no tun/radio in WSL).
- Clang available is 14 (CI uses clang-15); full CI (all compile-base targets, ARM ports, Cooja, macOS) was not run.
- Process note: one mid-run WSL helper invocation was mis-quoted by the Windows→WSL boundary and briefly ran `rsync -a / /` as `elsa` before being killed (~5 min). It was source==destination so no file content was created/changed; post-incident checks found no leftover temp files in `/home` or `/tmp`, no stray files in the repo, repo `git status`/`git diff` clean, and disk usage unchanged (99–100G of 1007G). No tracked file in the repo was modified.
