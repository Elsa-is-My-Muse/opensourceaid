# osa-t22 independent review

**Verdict — APPROVE**. No blocking findings.

Reviewed `1e2f0f3e..5583211992ef4921d9bc3d56c1b75606789ef1c8` on `osa/osa-t22` against crankyoldgit/IRremoteESP8266 issue #2313. The base is the commit's parent.

## Finding

**Low priority — `test/ir_Hitachi_test.cpp:1665-1670,1680-1685`**. Both explicit Auto and unknown-speed requests start with Low already stored. A setter that ignored unknown inputs would pass those assertions. An optional improvement is to set High or Medium before each fallback request, then assert Low. The existing transitions from Auto mode already exercise conversion of a stored Auto speed to Low. The implementation handles both cases correctly.

## Static checks

- `src/ir_Hitachi.cpp:617-644` accepts exactly Low, Medium and High in Heat and Fan. The new break reaches the assignment at line 641. Every other input, including Auto, 0 and 255, sets Low and returns. At line 588, mode changes revalidate the stored speed, preserving valid manual speeds.
- `src/ir_Hitachi.cpp:620-625,636-644` keeps Dry locked to Low and Auto mode locked to Auto. Cool retains all four speeds and falls back to Auto for unknown inputs. The only production edit is inside the AC1 Heat/Fan branch.
- `src/ir_Hitachi.h:228-231` and `src/IRsend.h:75-85` define no separate fan-off speed. Native zero is unknown. Power and toggle handling at `src/ir_Hitachi.cpp:539-561` is unchanged. The helper sets speed independently of power, so the corrected speed can also appear in a powered-off Heat/Fan frame without changing its power bits.
- `test/ir_Hitachi_test.cpp:1628-1685` exercises actual changes to each manual speed in both modes and retains Cool, Auto and Dry checks. `test/IRac_test.cpp:1051-1111` checks stored state and independently decodes the transmitted Heat/High and Fan/Medium frames, resetting the capture between sends. It calls the helper directly. `src/IRac.cpp:3449-3451,1686-1690` confirms that `sendAc()` forwards the requested speed to that helper, which sets mode before fan.
- The production edit uses C++98-compatible control flow and existing constants. The tests follow the adjacent scoped-enum style under GNU C++11 (`test/Makefile:31`). The diff passes whitespace inspection and follows the 80-column convention in `CPPLINT.cfg:3`. The supplied `cpplint.log` lists all three files without diagnostics.

## Issue and evidence

Read-only GitHub API checks on December 30, 2026 at 16:43–16:44 UTC confirmed #2313 was open with no assignees, zero comments and an empty timeline. Its expected behavior matches the patch. Searches across PR states for `2313` and `HITACHI_AC1 fan` returned no matches. I reviewed the 33 open PR titles and found no competing fix. PR #2318 concerns HITACHI_AC296.

The developer's `red.log` shows failures in both affected tests against the base. `green.log` and `final-tests.log` show 68/68 Hitachi and 87/87 IRac tests passing with the fix. These are supplied results. Full CI and hardware behavior remain unverified.

I changed no repository files and ran no builds, tests, lint tools or probes. I wrote only this report and made no upstream changes or communications.
