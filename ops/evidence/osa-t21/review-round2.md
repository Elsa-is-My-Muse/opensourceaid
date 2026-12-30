# osa-t21 round 2 review of IRremoteESP8266 #2312

**Verdict — APPROVE**

The round 1 model regression is resolved. I found no remaining blocking issues in the follow-up `92a79fd5..1e9dbbd1` or the full six-file diff `1e2f0f3e..1e9dbbd1`. I reviewed commit `1e9dbbd1bc9fb0b415fb217449808a5e1a3925e8`.

## Findings

- **Model preservation** — `src/ir_Tcl.cpp:70–91,132–174` and `src/ir_Tcl.h:79`. The reset template sets bit 7 of byte 12. The first 13 bytes sum to `0x203`, yielding the stored checksum `0x03`. The intermediate sum in `dev-report.md:125` is off by `0x100`, with no effect on the low byte. After either Quiet transition, `setRaw(save)` restores the entire normal frame and `getRaw()` recalculates its checksum. GZ055BE1 keeps the bit clear for Model 2. Default TCL and explicit TAC09CHSD keep it set for Model 1. The shared Type 2 frame still identifies as Model 1 by design.
- **Default behavior** — `src/ir_Tcl.cpp:60–62,139–161`. The reset correction also changes a fresh instance's model and normal frame before any Quiet transition, from Model 2 to Model 1. This matches the intended default. Direct callers needing GZ055BE1 should select it explicitly. IRac already selects the model at `src/IRac.cpp:2543,3672–3682`.
- **Previous state** — `src/IRac.cpp:2536–2559,3101–3110,3667–3685,3790–3793` and `src/ir_Tcl.cpp:325–339`. Matching protocol and model supply previous Quiet. Null or mismatched history assumes off. The stateless vendor overload preserves Quiet On for both protocols. The zero-argument overload uses saved history. The original one-argument setter remains available. The helper is private in production (`src/IRac.h:120–132,525–532`), despite the public API description in `dev-report.md:115`. All in-tree calls match the new signature.
- **Regression coverage** — `test/ir_Tcl_test.cpp:676–715` and `test/IRac_test.cpp:2219–2261` check 457 capture entries, a Type 2 Quiet Off frame, then a strict decode at offset 229. Both verify a clear model bit and Model 2 with power on, Cool, 24°C, low fan, swing value 0 and timers off. The class test also checks the retained model. The public TEKNOPOINT send test checks only the first frame because the hook discards raw timing data (`src/IRac.cpp:96–105`). The helper and class tests cover both frames. The existing Model 1 expectations remain intact (`test/ir_Tcl_test.cpp:574–614,617–673` and `test/IRac_test.cpp:2072–2131`).
- **Compatibility and style** — The production additions use C++98-compatible constructs. The test-only C++11 features match `test/Makefile:31`. New lines fit the 80-column limit, `test/IRac_test.cpp:3` includes `<memory>` directly, and static `git diff --check` found no whitespace issues.

## Evidence and limits

The supplied `red-model.log:36,67` records both new regressions failing against the earlier sender. The supplied `green.log:41,63,76,88` records both passing and totals of 25 Tcl and 88 IRac tests passed. The developer reports 3 Teknopoint tests passed and clean cpplint results. The full repository suite, embedded build and hardware behavior remain unverified.

I changed no repository files, wrote or generated no test or probe programs, ran no builds, tests, probes or linters, and made no upstream contact. The only file I wrote was `G:/test/opensourceaid/ops/evidence/osa-t21/review-round2.md`.
