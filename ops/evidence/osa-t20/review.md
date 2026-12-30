# osa-t20 independent review of Contiki-NG #3326

**Verdict — REQUEST CHANGES**

Reviewed `3381f7fdfead82847506ecc6c0fe78e01d5e6acd..32df0757ceb0c2fa683c65bb8be141e767651ed1` on `osa/osa-t20`. The dispatch fix addresses the reported default-fragmentation build. One valid IPv6 configuration still fails under the native warning policy.

## Blocking finding

**P1 — Unused `frag_size` when both compression and fragmentation are disabled**

`os/net/ipv6/sicslowpan.c:1884,2006–2014`

With `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` and `SICSLOWPAN_CONF_FRAG=0`, the new guard removes the only use of `frag_size` outside the fragmentation blocks at lines 1927–1992 and 2085–2116. Its local declaration at line 1884 survives. The native build enables `-Wall` and defaults to `-Werror` (`arch/cpu/native/Makefile.native:20–24`, `Makefile.include:24–26`), so the unused variable is a build error. This is a static finding. Fragmentation defaults to 1 (`os/contiki-default-conf.h:213–217`), which explains why the reported builds miss it.

Guard the declaration and its comment with `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC`. Keep the zero initializer because IPHC and 6LORH still pass the value when fragmentation is off. Retain the original regression case and cover the combined configuration with an additional `rpl-udp/native` entry that appends `,SICSLOWPAN_CONF_FRAG=0` to the same `DEFINES` value.

## Other review findings

- **Dispatch and C11** — `os/net/ipv6/sicslowpan.c:531,1102,1477,1713–1718,2006–2029`. The guard matches the decoder definition and the encoder call in `output()`. IPHC (1) and 6LORH (2) preserve the original mutually exclusive IPHC, IPv6 and error branches. The split `else` and `if` form a valid C11 chain after preprocessing. IPv6 (0) removes both the IPHC call and its trailing `else`. Only dispatch `0x41` enters the IPv6 copy path. An IPHC dispatch (`0x60–0x7f`) reaches the existing unknown-dispatch/IPHC-disabled error and returns before payload delivery (`os/net/ipv6/sicslowpan.h:73–87`). No style or whitespace issue found in the diff.
- **Compile coverage** — `tests/01-compile-base/Makefile:48` is a distinct, correctly continued example. The harness decodes both equals signs and passes the override only to this example's clean and build commands (`tests/Makefile.compile-test:54,61–94`). Both native UDP programs are covered (`examples/rpl-udp/Makefile:1–5`). Existing configurations retain their settings.
- **Issue and policy** — `dev-report.md:3–20` records an open issue with no assignees, labels, comments, timeline events or identified competing PR at the recorded check. I relied on that snapshot. The local contribution guidance (`CONTRIBUTING.md:1–3`, `doc/project/Contributing.md:15–47`) has no AI disclosure or claim requirement, encourages regression tests for fixes and requires passing CI before merge.
- **Nonblocking evidence correction** — `dev-report.md:16,117` says the clone has no release branch. The local ref `origin/release-5.2` exists at `5a2f8fb14`. Its tip is already merged into both `origin/master` and `origin/develop` and included in `release/v5.2`. Under `doc/project/Development-cycle.md:11–18,30`, this appears to be a completed release. The evidence supports `develop` as the likely target, with no active release identified.

## Scope and limitations

Read-only static review. I changed no repository files, ran no builds or tests, created or ran no probes, and made no upstream contact. Only this review was written. The developer reports successful targeted builds and 72/72 default-IPHC packet cases. Full CI, IPv6-mode packet behavior and 6LORH runtime behavior remain unverified (`dev-report.md:70–104,113–115`).
