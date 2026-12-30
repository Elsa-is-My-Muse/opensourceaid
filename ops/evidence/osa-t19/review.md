# osa-t19 independent review · DAIKIN128 Dry mode · #2309

**APPROVE** — No blocking, high, medium, or low severity defects in the patch.

Reviewed `1e2f0f3e..d7f565158d10caaabd08d1a79b70e7d0320f91fd` on `osa/osa-t19`. The base is the commit's sole parent.

## Findings by severity

- **Low, evidence only** — `dev-report.md:68` says the old converter returned `03`. The old constant is decimal 2 (binary `10`), as shown by `src/ir_Daikin.h:142,566` and the Cool output at `red.log:56`. Use 2 when quoting the failure. No code change is needed.
- **Informational, pre-existing** — `src/ir_Daikin.cpp:2681,2699` uses `kDaikinFanQuiet` (11) for minimum fan speed in both directions. The setter at `src/ir_Daikin.cpp:2656-2673` accepts `kDaikin128FanQuiet` (9) and defaults 11 to Auto. This is unchanged from the base and outside #2309. The new test uses High.

## Correctness and coverage

- `src/ir_Daikin.cpp:2620` is the sole production change. Dry now produces `kDaikin128Dry` (1). The previous `kDaikinDry` (2) selected Cool on DAIKIN128. The setter accepts 1, and the reverse conversion returns Dry at line 2633. Auto (10), Cool (2), Heat (8), and Fan (4) also round-trip through lines 2616-2636 using `src/ir_Daikin.h:565-569`. Off is a power request handled at `src/IRac.cpp:2965`. No other Daikin converter or constant changed.
- `test/ir_Daikin_test.cpp:2775-2798` checks each native constant directly and round-trips all five supported modes. The direct checks catch a paired mistake in both conversion directions.
- `test/IRac_test.cpp:391-425` calls the helper used by `sendAc()` at `src/IRac.cpp:3247-3252`. That helper converts the mode, sets it, and sends the frame at `src/IRac.cpp:903-925`. The test checks the local Dry string, decodes the simulated transmission, verifies the protocol, bit count and decoded string, then asserts the decoded common mode is Dry. The decoder takes the mode from the frame at `src/IRac.cpp:4772-4776` and `src/ir_Daikin.cpp:2895`. The test covers the affected helper directly and leaves the top-level dispatcher untested.

## Policy and evidence

The change follows `.github/CONTRIBUTING.md:64-80` and the adjacent test style. Added lines fit the 80-column limit and the diff has no whitespace errors. The constant substitution introduces no new language requirement. The existing scoped enums in `src/IRsend.h:63` and GNU C++11 test flags at `test/Makefile:31` preclude claiming strict C++98 validation. The developer reports clean cpplint results.

The December 30, 2026 preflight in `dev-report.md` records #2309 as open and unassigned, with no claim, linked PR, or competing open PR found. The checked-in guidelines contain no assignment prerequisite or AI disclosure requirement. I relied on the supplied snapshot for GitHub status and did not contact upstream.

The supplied `red.log` identifies both new tests as failing before the fix. The supplied `green.log` and `full-tests.log` show 149/149 Daikin and 87/87 IRac tests passing afterward. The developer did not report running the entire project suite, board builds, or hardware tests.

**Static review only.** I changed no repository files and ran no builds, tests, probes, or linters. This report is the only file I wrote.
