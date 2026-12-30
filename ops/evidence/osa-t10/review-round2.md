# OSA-T10 independent review, round 2

**Verdict — REQUEST CHANGES**

I reviewed `fd45af2..8082299` and `3e8712d..8082299` on `osa/osa-t10` at `8082299c305fa2b01c504180f011d76918e7fb25`. Both diffs change only `tests/test_command_line.py`. The two high-severity findings from round 1 are resolved. Three coverage gaps remain in the new assertions. The examples below are static counterexamples, with line numbers at the reviewed commit.

## Findings in severity order

1. **Medium — Short buffers can be reported as successful.** `tests/test_command_line.py:582-594,609-613`. The pack and unpack checks look for the size comparison and a success return anywhere in the body. Changing the short-buffer return from `-EINVAL` to zero passes both checks. For unpack, that erroneous return could even satisfy the success check by itself. The generator specifies the error at `src/cantools/database/can/c_source.py:633-634,652-653`. Check that the short-buffer branch returns `-EINVAL` and that the expected success return occurs after that branch. Accept optional braces and parentheses. This matters for the letter-terminated SYM case, which the native suite omits.

2. **Medium — The fuzzer build check accepts an unusable Makefile.** `tests/test_command_line.py:299-303,2970-2983`. The parser treats any leading whitespace as a recipe prefix and strips it. Replacing the compile line's initial tab with spaces passes, although this Makefile uses the default tab prefix. Removing `EXE = fuzzer` also passes, leaving the compiler's `-o` without an output argument in a clean environment. See `src/cantools/database/can/c_source.py:307-322`. Require the recipe tab before normalizing command whitespace and check that `EXE` has a nonempty value. Add negative helper cases for both changes. The fuzzer C checks also omit its own generated header include at `src/cantools/database/can/c_source.py:212`. Check it in `fuzzer_source` at `tests/test_command_line.py:2898-2903` so missing struct definitions are caught. The native suite does not build this artifact.

3. **Medium — A balanced header can leave every declaration unguarded.** `tests/test_command_line.py:653-669`. Move the final `#endif` in `tests/files/c_source/motohawk.h:261` immediately after the guard definition at line 33. The first two directives remain correct, the stack balances, and the C++ block at lines 257-259 still provides the last `#endif`. A second inclusion would redefine the message struct. Require the guard to remain on the stack until the last directive and check that its closing directive ends the comment-stripped header. Include an early-close case in the focused checks.

4. **Low — Several checks reject harmless changes.** `tests/test_command_line.py:590-594,613,628-635,2936-2968,2981-2998`. The checks require parentheses on pack and unpack success returns, forbid braces around the init null check, require adjacent tokens in `&unpacked`, compare compiler command spacing literally and reject every additional fuzzer helper. Allow equivalent spacing and optional punctuation where appropriate. Check the required fuzzer helpers and exact per-message test names separately so an unrelated private helper can be added. At `tests/test_command_line.py:758,763`, both declarations named `indented_proto` actually start in column one. Indent the prototype to exercise the new leading-whitespace support.

## Round-1 verification

| Item | Result | Evidence in tests/test_command_line.py |
| --- | --- | --- |
| 1. Default destination | Resolved | Lines 2792-2810 resolve the input first, omit the output option and restore the working directory before temporary cleanup, including on exceptions. |
| 2. Node and floating-point options | Resolved | Lines 459-525, 689-717 and 2731-2764 check the expected message structs, exact members, known macros and all seven public function families in both files. Combined cases expect empty encode and decode families. Lines 615-621 reject references to unreceived fields. |
| 3. Function bodies | Partial | Lines 525-565, 573-642 and 2473-2510 check field references, initialization, both scaled MotoHawk expressions, rounding and default truncating casts. Finding 1 covers the outstanding error path. |
| 4. Fuzzer and build | Partial | Lines 2903-3015 check the entry signature, calls inside the entry body, per-message pack and unpack calls, comparisons, traps, sources and sanitizer flags. Finding 2 covers the remaining build gaps. |
| 5. Macros and guard | Partial | Lines 233-253, 680-693, 2442-2455 and 2511-2529 check complete replacement values, duplicate definitions, all eight signed choice names and values including punctuation and collisions, and both unsigned choices. Finding 3 covers the guard. |
| 6. Parsing and focused cases | Substantially resolved | Lines 58-230 and 735-853 handle comments as whitespace, quoted literals, wrapped parameters, selected structs, bit fields and continuations. Finding 4 identifies residual formatting sensitivity and a missing indentation case. |

All 20 former file comparisons across nine tests have been replaced. The examples in `tests/files/c_source` remain intact for the links at `README.rst:513-539`. The development report records passing Ruff checks and a full rerun with 899 passed and 27 skipped after a transient plotting failure. Those results were supplied by the developer.

**Review method** — Static inspection only. I changed no repository files and ran no builds, tests or probes. I wrote, generated and compiled no programs. This report was the only file I wrote.
