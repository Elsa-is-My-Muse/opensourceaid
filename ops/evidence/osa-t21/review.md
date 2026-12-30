# osa-t21 independent review of IRremoteESP8266 #2312

**Verdict — REQUEST CHANGES**

I reviewed all six files in `git diff 1e2f0f3ef0a93cbf2a8ddb2e95130f8f4c584b3f..92a79fd578b4585879438c4e1231d26befaf196f` on `osa/osa-t21`. The base is local `master`, the merge base and the commit's parent.

## Blocking finding

**P2 — Quiet off changes the model of the following normal frame for GZ055BE1** (`src/IRac.cpp:3673–3683`, `src/ir_Tcl.cpp:73–93`, `test/IRac_test.cpp:2180–2192`).

With matching TEKNOPOINT states and Quiet changing from on to off, the new previous-state argument sends the correct Type 2 Quiet Off frame. It also newly enters a branch that overwrites the model of the Type 1 frame. The same problem applies to TCL112AC with an explicit GZ055BE1 model.

1. `setModel(GZ055BE1)` clears the high bit of byte 12 (`src/ir_Tcl.cpp:161–163`, `src/ir_Tcl.h:79`). On the base commit a fresh instance sending Quiet off skipped the special branch and transmitted that model bit unchanged. The supplied simulated red run also shows a Model 2 normal frame.
2. After sending the special frame, `send()` restores the saved bytes at line 88, then forces `_.isTcl = true` at line 90 before calculating the checksum and sending the normal frame at line 93. That changes the transmitted bytes and identifies the normal frame as TAC09CHSD, Model 1 (`src/ir_Tcl.cpp:134–137,154–156`). The assignment predates this patch, but the on-to-off path through IRac now reaches it.
3. The new TEKNOPOINT assertion checks only the shared Type 2 frame. The test hook at `src/IRac.cpp:97–105` decodes once and discards the raw buffer. The developer report's claim that the following normal frame retains the correct model conflicts with the send path. Hardware impact is unverified.

**Requested change.** Preserve the explicitly selected GZ055BE1 model in the normal frame after a Quiet transition. Add a two-frame regression test with GZ055BE1 selected, checking the special Quiet Off frame and decoding the second frame at offset 229 to verify Model 2 and the requested normal settings. Keep the existing default TCL and explicit TAC09CHSD expectations intact. The reset template at `src/ir_Tcl.cpp:143–146` also has byte 12 clear, so simply deleting line 90 would affect default-instance tests.

## Other review results

- `src/ir_Tcl.h:171–172` and `src/ir_Tcl.cpp:329–341` preserve the one-argument setter. The overload delegates to it and sets the previous value. The existing comparison sends the absolute Quiet bit only on a transition and records the sent value.
- `src/IRac.cpp:2550,3101–3110,3677–3683,3790–3792` correctly passes previous Quiet only for matching protocol and model. Null or mismatched history falls back to off. The zero-argument overload supplies saved state. The vendor overload assumes off for just the two affected protocols, preserving stateless Quiet on. Stateless Quiet off still cannot establish a transition. Other vendors retain their existing path.
- `src/IRac.h:120–132,525–532` places `tcl112()` in the private section for production builds. The report describes it as public. All in-tree calls were updated, including `test/IRac_test.cpp:2079,2104`. The production test hook expands to nothing.
- `test/ir_Tcl_test.cpp:617–673` checks exact Quiet Off bytes, length, normal settings and unchanged Quiet on. `test/IRac_test.cpp:2134–2216` exercises both TCL transitions, decoded Quiet off, TEKNOPOINT's first frame and stateless Quiet on. Optional coverage would check null and mismatched history with Quiet on and assert a single frame for unchanged Quiet.
- The production additions use C++98-compatible constructs. The new test uses C++11 features supported by `test/Makefile:31`. The added lines fit the 80-column limit, include `<memory>` directly and pass static `git diff --check`. The developer reports clean cpplint results.

## Evidence and limits

The supplied `red.log` shows the new IRac test failing with previous Quiet forced off. `green.log` records 24/24 Tcl tests and 87/87 IRac tests passing. The developer separately reports 3/3 Teknopoint tests passing. Those results do not exercise the affected second frame for GZ055BE1.

Per `dev-report.md` section 1, the December 30, 2026 16:04 UTC check found #2312 open, unassigned and unclaimed, with no linked or competing PR identified. I relied on that snapshot and made no upstream contact.

This was a static review only. I changed no repository files, wrote or generated no probes or test programs, and ran no builds, tests, probes or linters. The only file written was `G:/test/opensourceaid/ops/evidence/osa-t21/review.md`.
