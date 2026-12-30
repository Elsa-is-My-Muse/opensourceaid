# osa-t20 round-two review of Contiki-NG #3326

**Verdict — APPROVE**

The round-one P1 is resolved. I found no blocking compile, behavior, or style issues in `32df0757..9dd10423` or the full `3381f7fdf..9dd10423` diff on `osa/osa-t20`. The reviewed tip is `9dd104234b3815e79726250b97aedefbb4df5fef`.

## Findings

- **P1 resolved.** At `os/net/ipv6/sicslowpan.c:1883-1886`, the guard `#if SICSLOWPAN_CONF_FRAG || SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` covers both the comment and the declaration. IPv6 with fragmentation disabled now omits the unused local. Fragment handling still has it at lines 1929-1994 and 2087-2118. With fragmentation disabled, IPHC and 6LORH still pass the initialized zero at line 2011, as the decoder requires for unfragmented packets at lines 1096-1102 and 1460.
- **Dispatch preserved.** At `os/net/ipv6/sicslowpan.c:2008-2031`, the IPHC guard matches the decoder definition at lines 531-1477 and the encoder call at lines 1713-1718. In IPHC and 6LORH builds the split `else` and `if` form one valid C11 chain. In IPv6 builds the guard removes the decoder call and its trailing `else`. Dispatch `0x41` still enters the IPv6 path and IPHC dispatches reach the existing error return (`os/net/ipv6/sicslowpan.h:73-87`). The full diff passes `git diff --check`.
- **Regression coverage.** `tests/01-compile-base/Makefile:48-49` retains the default-fragmentation case and adds a separate native IPv6 case with `,SICSLOWPAN_CONF_FRAG=0`. The harness preserves the complete assignment through clean and build with warnings treated as errors (`tests/Makefile.compile-test:54,69-84`). `Makefile.include:424-426` converts the comma-separated values into separate compiler definitions. Both UDP programs are default targets (`examples/rpl-udp/Makefile:1-2`).
- **Nonblocking evidence correction.** `dev-report.md:23,123` now acknowledges `origin/release-5.2` and reasonably identifies the release as completed. Line 23 still gives the wrong tag target. Local `release/v5.2^{commit}` resolves to `4ccd1a3b9`, the merge commit on `origin/master`. Its second parent is the release branch tip `5a2f8fb14`, which is also an ancestor of `origin/develop`. Change the tag statement to say the tagged merge includes the branch tip. This supports the same likely target of `develop` under `doc/project/Development-cycle.md:17-18,27-30`.

## Verification limits

I performed a read-only static review and checked local Git references. I changed no repository files, ran no builds or tests, created or ran no probes, and made no upstream contact. I wrote only this report.

The developer reports successful targeted native builds, both compile-base rules, and 72/72 default-IPHC packet cases (`dev-report.md:69-110`). Full CI and runtime packet behavior in IPv6 and 6LORH modes remain unverified (`dev-report.md:117-122`).
