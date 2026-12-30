# osa-t20 Developer Report — contiki-ng/contiki-ng issue #3326 (SICSLOWPAN_COMPRESSION_IPV6 build failure)

> Follow-up: Codex review returned REQUEST CHANGES (P1: unused `frag_size` with IPv6 dispatch and fragmentation disabled). A second commit `9dd104234b3815e79726250b97aedefbb4df5fef` fixes it; see "Follow-up after review" below. The base commit `32df0757ceb0c2fa683c65bb8be141e767651ed1` remains in history (not amended).

## Issue / policy verification (pre-flight, re-checked 2026-12-30 ~16:25Z and again 2026-12-30 ~16:37Z)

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
  - Contributions via GitHub PR; one single focus per PR; rebase on latest target branch; bug fixes go to `release-X.Y` if any, else `develop`.
  - "For new features, GitHub Action tests are mandatory. For bug fixes, they are strongly encouraged." Passing all CI tests is a strict requirement before merging.
  - ISO C11/GCC 4.7 subset, valid copyright/licence headers, code style, Doxygen encouraged.
  - **No AI-assistance clause or disclosure requirement found.** No assignment/claim gate. Nothing in policy blocks this work.
  - Per task instruction ("no AI attribution unless repo requires"), the commits carry no AI/Co-Authored-By trailer.
- Target branch (corrected per review): the local ref `origin/release-5.2` **does exist** at `5a2f8fb14b4e2457283981fe3d0c1006b7caa657` (earlier version of this report wrongly said no release branch existed). Verified `git ls-remote --heads https://github.com/contiki-ng/contiki-ng.git 'refs/heads/release-*' 'refs/heads/master' 'refs/heads/develop'`: remote heads are `develop` = `3381f7fdf`, `master` = `4ccd1a3b9`, `release-5.2` = `5a2f8fb14`; no other `release-*` branch exists. `git merge-base --is-ancestor origin/release-5.2 origin/master` and `... origin/develop` both succeed, and tag `release/v5.2` points at `5a2f8fb14`. Under `doc/project/Development-cycle.md` (release branch merged into `master` and back into `develop`, release tagged and branch normally deleted), `release-5.2` appears to be a completed release with no active release freeze, so `develop` remains the likely PR target.
- No upstream comments, pushes, forks, or PRs were made. Only this report was written in the hub.

## Repository / branch / commits

- Clone: `G:/test/work/upstream/contiki-ng` from `https://github.com/contiki-ng/contiki-ng.git`.
- Default branch: `develop`. Base: `origin/develop` = `3381f7fdfead82847506ecc6c0fe78e01d5e6acd` ("Merge pull request #3343 ...", 2026-12-27).
- Branch: `osa/osa-t20` (created from `develop`).
- Commit 1: `32df0757ceb0c2fa683c65bb8be141e767651ed1` — `sicslowpan: fix build with SICSLOWPAN_COMPRESSION_IPV6` (initial fix; reviewed by Codex, REQUEST CHANGES).
- Commit 2 (HEAD): `9dd104234b3815e79726250b97aedefbb4df5fef` — `sicslowpan: fix unused frag_size with IPv6 dispatch and no fragmentation` (addresses review P1; new commit, not an amend).
  - Author/committer for both: `elsa <chenkanghao001@outlook.com>` (environment git identity).
  - `32df0757` changed 2 files (+6/-3); `9dd10423` changed 2 files (+3/-0); total vs base: 2 files, +9/-3. Working tree clean after build-artifact cleanup; patches contain no CR bytes.
- Not pushed.

## Changed files (commits `32df0757` + `9dd10423`)

1. `os/net/ipv6/sicslowpan.c`
   - **`input()` dispatch (commit 1, around line 2006):** replaced the runtime condition `if(SICSLOWPAN_COMPRESSION > SICSLOWPAN_COMPRESSION_IPV6 && (<dispatch> & MASK) == IPHC)` with `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` around the IPHC branch, closing the guard with `} else #endif` before the `SICSLOWPAN_DISPATCH_IPV6` branch. In `SICSLOWPAN_COMPRESSION_IPV6` (0) mode the dead call to `uncompress_hdr_iphc()` and the unreachable IPHC test are not compiled; a received IPHC-dispatched packet falls into the existing "unknown dispatch ... or IPHC disabled" error branch and returns. In IPHC (1) and 6LORH (2) modes the generated control flow is identical to before (`if (iphc) ... else if (ipv6) ... else ...`). Guard matches the definition block (`#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`, line 531 / `uncompress_hdr_iphc` at line ~1102) and `output()`'s existing guard around `compress_hdr_iphc()` (line 1713); `compress_hdr_ipv6()`/its call were already `#if SICSLOWPAN_COMPRESSION == SICSLOWPAN_COMPRESSION_IPV6`.
   - **`input()` local declaration (commit 2, around lines 1883–1886):** wrapped the `frag_size` declaration and its comment in `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` / `#endif /* SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC */`, keeping the `= 0` initializer. With `SICSLOWPAN_COMPRESSION_IPV6` and `SICSLOWPAN_CONF_FRAG=0`, `frag_size` is neither assigned nor read, so the native `-Wall -Werror` build previously failed with `unused variable 'frag_size'`; when fragmentation is enabled, or IPHC/6LORH uncompression is compiled in (it passes `frag_size` to `uncompress_hdr_iphc()` even with `FRAG=0`), the declaration is retained. `frag_offset` is still used outside the `FRAG` guards (line ~2056) and is not guarded.
2. `tests/01-compile-base/Makefile`
   - Commit 1 added `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 \` to `EXAMPLES` (the issue's exact example/target in "no compression" mode; runs in the `compile-base` GitHub Actions job with `WERROR=1` and the Linux Clang-warning pass).
   - Commit 2 added `rpl-udp/native:DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0 \`, retaining the original entry. The harness decodes every `=` (`tests/Makefile.compile-test`: `subst =,$(DELIMIT2)`) and passes the whole `DEFINES=...` assignment to that example's clean/build commands.

### Related config correctness check (no further code change made)

- `SICSLOWPAN_COMPRESSION` is derived from `SICSLOWPAN_CONF_COMPRESSION` in `os/net/ipv6/uipopt.h:456-460` (default `SICSLOWPAN_COMPRESSION_IPHC`), and `os/contiki-default-conf.h:221-223` defaults `SICSLOWPAN_CONF_COMPRESSION` to IPHC; `SICSLOWPAN_CONF_FRAG` defaults to 1 (`os/contiki-default-conf.h:213-217`). The `DEFINES=` overrides behave as documented.
- In IPV6 mode `output()` calls `compress_hdr_ipv6()` (adds 1-byte IPv6 dispatch + 40-byte header; `uncomp_hdr_len` initialised to `UIP_IPH_LEN`), and `input()`'s IPv6-dispatch branch strips the 1-byte dispatch, copies the 40-byte header and advances `uncomp_hdr_len`/`packetbuf_hdr_len` symmetrically — consistent, no further guard needed.
- Pre-existing observations, deliberately **not** changed to keep the fix minimal: `sicslowpan_init()`'s address-context initialisation is guarded with `#if SICSLOWPAN_COMPRESSION == SICSLOWPAN_COMPRESSION_IPHC` (line 2161) rather than `>=`, so 6LORH mode does not initialise `addr_contexts[0]` (unrelated to the IPV6 build failure; 6LoRH itself is unimplemented — `add_6lorh_hdr()`/`digest_6lorh_hdr()` are empty); two docs (`doc/programming/IPv6-over-BLE.md`, `examples/platform-specific/cc26x0-cc13x0/ble-ipv6/README.md`) reference a non-existent `SICSLOWPAN_COMPRESSION_HC06` macro (documentation-only nit).

## Follow-up after review — commit `9dd10423`

Codex review (`review.md`, REQUEST CHANGES, P1): with `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` and `SICSLOWPAN_CONF_FRAG=0`, the new guard removes the only non-fragmented use of `frag_size` but its declaration survived, producing an unused-variable error under native `-Wall -Werror`. Fix applied exactly as recommended: guard the declaration/comment with `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`, keep the zero initializer, add the combined `SICSLOWPAN_CONF_FRAG=0` compile-base entry, and correct the release-branch statement in this report.

### Red — reproduction on commit `32df0757` (before commit 2)

```
cd examples/rpl-udp
make -j4 TARGET=native udp-client DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0
```
Result: **FAIL**:
```
../../os/net/ipv6/sicslowpan.c:1884:12: error: unused variable ‘frag_size’ [-Werror=unused-variable]
cc1: all warnings being treated as errors
make: *** [../../Makefile.include:565: build/native/obj/sicslowpan.o] Error 1
```

### Green — builds on commit `9dd10423`

Environment: WSL2 Ubuntu 22.04.5 LTS, `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, GNU Make 4.3, `Ubuntu clang version 14.0.0-1ubuntu1.1`. The red reproduction above ran directly in the repo working tree on `/mnt/g`; the post-fix matrix below ran in a WSL ext4 copy synced with `rsync -a --exclude .git /mnt/g/test/work/upstream/contiki-ng/ ~/osa20-src/` (working tree identical to commit `9dd10423`; faster than `/mnt/g`). Default flags include `-Wall -Werror` (`arch/cpu/native/Makefile.native:20-24`, `Makefile.include:24-26`). All rows are `examples/rpl-udp`, `TARGET=native udp-client -j4`, after `make TARGET=native clean`:

| Variant | `DEFINES=` | Result |
|---|---|---|
| No compression, no fragmentation (review P1) | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | rc=0, 0 warning/error lines, `LD build/native/udp-client.native` |
| No compression, default frag | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` | rc=0, 0 warning/error lines |
| IPHC, no fragmentation | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC,SICSLOWPAN_CONF_FRAG=0` | rc=0, 0 warning/error lines |
| IPHC default | (none) | rc=0, 0 warning/error lines |
| IPHC explicit | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPHC` | rc=0, 0 warning/error lines |
| 6LORH, no fragmentation | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH,SICSLOWPAN_CONF_FRAG=0` | rc=0, 0 warning/error lines |
| 6LORH, default frag | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_6LORH` | rc=0, 0 warning/error lines |
| No compression + sicslowpan driver, no fragmentation | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0,NETSTACK_CONF_NETWORK=sicslowpan_driver` | rc=0, 0 warning/error lines |
| `examples/hello-world` native, no compression + no fragmentation | `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | rc=0, 0 warning/error lines; log shows `CC ../../os/net/ipv6/sicslowpan.c`, `LD build/native/hello-world.native` |
| Clang 14, no compression + no fragmentation | `CC=clang`, `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0` | rc=0, 0 warning/error lines; `strings build/native/obj/sicslowpan.o` → `Ubuntu clang version 14.0.0-1ubuntu1.1` (proves clang compiled `sicslowpan.o`; the linked binary's `.comment` shows GCC because `LD=gcc`) |

### CI harness rules (both entries, in the WSL copy of commit `9dd10423`)

```
cd tests/01-compile-base
make "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6" \
     "rpl-udp/native__@__DEFINES_@-@_SICSLOWPAN_CONF_COMPRESSION_@-@_SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG_@-@_0" \
     CI=1 WERROR=1
```
Result: **rc=0**, no `summary` failure file; log lines:
```
Building: rpl-udp/ DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6 for target native
Building: rpl-udp/ DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6,SICSLOWPAN_CONF_FRAG=0 for target native
LD build/native/udp-client.native
LD build/native/udp-server.native
```
(The original single-entry run on `/mnt/g` also passed rc=0 before commit 2.)

### Runtime regression test of the touched `input()` path (default IPHC mode, commit `9dd10423`)

```
cd tests/20-packet-parsing
make -C packet-injector TARGET=native WERROR=1
bash ./02-test-sicslowpan.sh    # LF-normalised scripts in the WSL copy
```
Result: build **rc=0**; test **rc=0**: **72/72 injected 6LoWPAN packets SUCCESS**, 0 FAILURE, 0 TIMEOUT. Native node logs `Failed to open tun device (you may be lacking permission). Running without network.` — expected in unprivileged WSL; packet injection drives `sicslowpan_driver.input()` directly.

### Cleanup / state

- Build artifacts removed from the repo (`make TARGET=native clean` in `examples/rpl-udp`; temporary `summary`/`sizes.log` and `~/osa20-src` are outside the repo/worktree; `~/osa20-src` and `~/osa20-pkt` removed).
- Repo `git status --short` → clean; `git diff --check` → clean; commit patches contain 0 CR bytes.

## Known gaps / unverified items

1. **No runtime packet test in `SICSLOWPAN_COMPRESSION_IPV6` mode (with or without fragmentation).** The fix is compile-only and was verified by compilation (GCC 11.4, clang 14) plus the IPHC-mode packet-injection regression test. A live no-compression send/receive over a real 802.15.4 link or Cooja was not run; WSL has no tun/802.15.4 device permission.
2. **Full CI not run.** Only the two new `compile-base` harness rules, the targeted native builds listed above, the clang build, and `02-test-sicslowpan.sh` were executed. The whole `tests/01-compile-base`, `compile-arm-ports`, simulation (Cooja), macOS runner, and the CI Clang pass with `clang-15`/`clang-tidy-15` were not run (those tool versions are absent in WSL; clang 14 was used).
3. **6LORH mode** was compile-tested only with/without fragmentation (no runtime test; 6LoRH dispatch handling is a pre-existing stub).
4. **CI entry scope:** the added regressions are native `rpl-udp` builds in the `compile-base` job (with and without fragmentation); they cover the `sicslowpan.c` IPV6-mode compile regressions but do not build for an actual 6LoWPAN hardware target (sicslowpan.c is compiled by the native target because `MAKE_NET_IPV6` includes the whole `os/net/ipv6` module, as the issue notes).
5. **Maintainer acceptance / upstream submission:** nothing pushed or submitted; the human owner must decide whether to open a PR (likely target `develop`; `release-5.2` exists but appears completed) and whether a `Co-Authored-By`/AI disclosure trailer is desired, since the repo policy neither requires nor forbids it and the hub task instruction was to omit AI attribution.
6. **Pre-existing 6LORH `sicslowpan_init()` guard** (`== IPHC` instead of `>= IPHC`) and stale docs mentioning `SICSLOWPAN_COMPRESSION_HC06` were observed but left untouched as out of scope for this minimal fix.
