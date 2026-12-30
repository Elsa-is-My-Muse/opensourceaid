# osa-t24 Developer Report — wasm-micro-runtime/wasm-micro-runtime issue #5358 (interpreters preserve signalling NaN in scalar f32/f64 rounding)

## Status

Fix implemented, tested in WSL Ubuntu 22.04 (GCC 11.4.0, CMake 3.22.1), and committed locally on
`osa/osa-t24`. Nothing was pushed, commented, labelled, assigned, or opened upstream.

- **Commit: `462ef1fbe8b85d8434cd73017012a1d870f0853c`** (single commit, parent
  `e2666d712d07d3a156f040659eb1751d7f3f0ba6` = `main` at clone time, branch `osa/osa-t24`, 1 ahead
  of `origin/main`, working tree clean).
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (local repo config, matching the
  GitHub account `Elsa-is-My-Muse`).
- Commit message: `fix(interp): quiet signalling NaN in scalar f32/f64 rounding ops`, body explains
  root cause, fix, tests, ends with `Fixes #5358`. **No AI attribution trailer** (task instruction;
  WAMR CONTRIBUTING does not require DCO/CLA sign-off).
- Repository: `G:/test/work/upstream/wasm-micro-runtime` (`/mnt/g/test/work/upstream/wasm-micro-runtime`
  in WSL). Scratch scripts/logs: `G:/test/work/upstream/wasm-micro-runtime-t24-scratch/` and WSL
  `~/osa-t24/`. `wabt 1.0.27-1` `.deb` extracted unprivileged to WSL `~/osa-t24-wabt/root/usr/bin`.
  `simde v0.8.2` cloned to `G:/test/work/upstream/simde` (needed by the `WAMR_BUILD_SIMD=1` Release
  build; passed via `-DFETCHCONTENT_SOURCE_DIR_SIMDE`).

## Issue / policy verification

Re-checked 2026-12-31 ~03:00–03:07 CST (UTC+8), read-only `gh`:

- `gh api repos/wasm-micro-runtime/wasm-micro-runtime/issues/5358`:
  `{"number":5358,"title":"[BUG] Classic and fast interpreters preserve signalling NaN in scalar f32/f64 rounding operations","state":"open","assignees":[],"comments":0,"labels":["bug"],"created_at":"2026-12-30T09:54:30Z","updated_at":"2026-12-30T09:54:30Z","user":"xc01"}`.
- `gh api repos/wasm-micro-runtime/wasm-micro-runtime/issues/5358/timeline --paginate`: 1 event,
  `{"event":"labeled","actor":"xc01","created_at":"2026-12-30T09:54:32Z","label":"bug"}` — no
  `assigned`, `cross-referenced`, `connected`, or `referenced` event.
- Competing-PR searches (`gh api -X GET search/issues -f q='repo:wasm-micro-runtime/wasm-micro-runtime is:pr is:open <kw>'`):
  - `NaN` → `#4950` (2026-05-21, matthargett, "fast-interp: relaxed-SIMD opcode lowering"), unrelated.
  - `rounding` → none.
  - `snan` → none.
  - Earlier same-day searches `"quiet" OR "rounding" OR "ceil" OR "floor" OR "trunc"` → none;
    combined `NaN/quiet/ceil/floor/trunc` search hit the 5-operator API limit and was split as above.
  - `interp` open PR list (25 hits) contains no NaN/quieting change. No open PR or comment claims #5358.
- `CONTRIBUTING.md` (`gh api repos/.../contents/CONTRIBUTING.md`):
  - "Contributors and AI tools MUST keep existing changes. Modify only files the task needs."
  - "Add or update tests for behavior changes."
  - "Keep PR focused, around 300--400 changed lines."
  - "WAMR is Apache-2.0 with LLVM exception. Contributions use same license." → **no CLA, no DCO, no AI
    ban/assignment gate**; pre-commit hook is optional.
  - The issue exists ("Open a GitHub Issue first"); no issue comment was posted (no upstream writes).
- Policy: nothing blocks the change. Upstream actions taken: none (no comment, push, PR, label, or assignment).

## Root cause and fix

`wasm_interp_classic.c` and `wasm_interp_fast.c` implement `f32/f64.ceil/floor/trunc/nearest` via
`DEF_OP_MATH(..., ceilf/floorf/truncf/rintf/ceil/floor/trunc/rint)`, which calls host libm and
pushes the result unchanged. On x86-64 with GCC 11 (`-O2`/`-O3`/`-O1` too, baseline `-march=x86-64`
SSE2 without SSE4.1) GCC expands these calls into an inline SSE/SSE2 sequence whose unordered branch
returns the operand register unchanged, so a signalling NaN (`0x7f800001` / `0x7ff0000000000001`)
comes back as an sNaN. WebAssembly requires an arithmetic (quiet) NaN for any NaN input to these
operators. `abs` uses the same macro but must preserve sNaN payload bits (only the sign is cleared),
so the quieting must not be placed in `DEF_OP_MATH` itself.

Fix (both interpreter files):

- Added `DEF_OP_MATH_QUIET(src_type, src_op_type, method)`, which evaluates `method(src_val)` and
  replaces a NaN result with the canonical quiet NaN `(src_type)NAN` (same convention as the
  existing `f32_min`/`f64_min` helpers and `wasm_application.c`; the spec accepts canonical or
  payload-preserving arithmetic NaN).
- Switched the eight rounding handlers (`WASM_OP_F32_CEIL/FLOOR/TRUNC/NEAREST`,
  `WASM_OP_F64_CEIL/FLOOR/TRUNC/NEAREST`) in `wasm_interp_classic.c` and `wasm_interp_fast.c` from
  `DEF_OP_MATH` to `DEF_OP_MATH_QUIET`.
- `f32.abs`/`f64.abs`, `f32.sqrt`/`f64.sqrt` keep `DEF_OP_MATH`. `sqrt` was left unchanged (issue
  says "optionally sqrt"): `sqrtss`/`sqrtsd` and IEEE libm `sqrt` already quiet sNaN on all targets
  (verified: `f32_sqrt` returns `0x7fc00001` before and after, in both modes).
- Fixed output on Release x86-64: `0x7fc00000:i32` for all four f32 ops and
  `0x7ff8000000000000:i64` for all four f64 ops (canonical quiet NaN).

## Changed files (commit `462ef1fb` vs parent `e2666d71`)

1. `core/iwasm/interpreter/wasm_interp_classic.c` — add `DEF_OP_MATH_QUIET`; use it for the 8
   rounding handlers.
2. `core/iwasm/interpreter/wasm_interp_fast.c` — same for the fast interpreter.
3. `tests/unit/float-rounding-nan/CMakeLists.txt` (new) — gtest suite, `MODES classic-interp
   fast-interp`, builds `float_rounding_nan_test` and compiles the `.wat` fixture at build time with
   `wamr_unit_test_compile_wat_to_wasm` (no committed `.wasm`).
4. `tests/unit/float-rounding-nan/wasm-apps/rounding_snan.wat` (new) — exports
   `f32/f64_{ceil,floor,trunc,nearest,abs}` taking/returning raw bits.
5. `tests/unit/float-rounding-nan/float_rounding_nan_test.cc` (new) — 10 gtest cases: eight
   per-op NaN-quieting tests over sNaN (positive, payload, negative) and qNaN inputs asserting an
   arithmetic NaN (exponent all ones, quiet bit set); one `abs` test asserting sNaN payload bits are
   preserved and the sign is cleared; one non-NaN test (ceil/floor/trunc/nearest, ties-to-even,
   `ceil(-0.5) = -0.0`, infinities).
6. `tests/unit/CMakeLists.txt` — `add_subdirectory(float-rounding-nan)`.
7. `tests/regression/ba-issues/issues/issue-5358/rounding_snan.wat` (new) + assembled
   `rounding_snan.wasm` (421 bytes, wabt 1.0.27 `wat2wasm`, default flags) — reproduces the issue's
   module (8 ops on sNaN) plus `all_quiet` returning an 8-bit failure mask (`0` = all eight return an
   arithmetic NaN; bit per op).
8. `tests/regression/ba-issues/running_config.json` — three `ids: [5358]` entries against the
   existing `iwasm-default` runtime: `classic-interp` (`-f all_quiet`), `fast-interp` (`-f all_quiet`),
   and `aot` (`wamrc` compile `rounding_snan.wasm` → `out.aot`, then `--heap-size=0 -f all_quiet`),
   each expecting `0x0:i32`.

Diff: 9 files, +460/−16 lines; `core/version.h` was touched by `configure_file()` at CMake configure
time but has identical content and is not in the commit.

## Build and test results

Environment: WSL2 Ubuntu 22.04, `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`,
`gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`, 16 cores, CPU has `sse4_1`.

### 1) Issue reproducer — Release, before and after

Configurations exactly as in the issue (`product-mini/platforms/linux`, `-DCMAKE_BUILD_TYPE=Release`,
`-DWAMR_BUILD_AOT=1 -DWAMR_BUILD_INTERP=1 -DWAMR_BUILD_SIMD=1 -DWAMR_BUILD_REF_TYPES=1`, with
`-DWAMR_BUILD_FAST_INTERP=0` and `=1`; the SIMD build was given
`-DFETCHCONTENT_SOURCE_DIR_SIMDE=/mnt/g/test/work/upstream/simde` because the WSL GitHub clone of
simde timed out). Fixture: issue's `interp_snan.wat` assembled with wabt 1.0.27 `wat2wasm`; run with
`./build-classic/iwasm --interp -f <fn> interp_snan.wasm` and
`./build-fast-interp/iwasm --interp -f <fn> interp_snan.wasm`.

Before fix (baseline `e2666d71`), identical for both classic and fast interpreters:

```text
f32_ceil       0x7f800001:i32      f64_ceil       0x7ff0000000000001:i64
f32_floor      0x7f800001:i32      f64_floor      0x7ff0000000000001:i64
f32_trunc      0x7f800001:i32      f64_trunc      0x7ff0000000000001:i64
f32_nearest    0x7f800001:i32      f64_nearest    0x7ff0000000000001:i64
f32_sqrt       0x7fc00001:i32
```

After fix (`462ef1fb`), identical for both classic and fast interpreters:

```text
f32_ceil       0x7fc00000:i32      f64_ceil       0x7ff8000000000000:i64
f32_floor      0x7fc00000:i32      f64_floor      0x7ff8000000000000:i64
f32_trunc      0x7fc00000:i32      f64_trunc      0x7ff8000000000000:i64
f32_nearest    0x7fc00000:i32      f64_nearest    0x7ff8000000000000:i64
f32_sqrt       0x7fc00001:i32
```

Host probe confirming the compiler sensitivity (GCC 11.4, glibc 2.35): `ceilf/floorf/truncf/rintf`
(and double variants) return `0x7f800001`/`0x7ff0000000000001` at `-O1`, `-O1 -fsanitize=address`,
`-O2`, `-O3`, `-Og`, and quiet NaNs at `-O0` or with `-msse4.1`; `sqrtf`/`sqrt` always quiet.

### 2) Unit test suite (`tests/unit/float-rounding-nan`, commits `462ef1fb`)

Tested in both default unit-test run modes (`tests/unit` configures as Debug; the suite declares
`MODES classic-interp fast-interp`). Local configure only: WABT from the extracted deb
(`-DWABT_DIR=$HOME/osa-t24-wabt/root/usr`); googletest/cmocka fetched by CMake FetchContent; a
minimal stub `wasi-sdk` directory (`~/osa-t24/fake-wasi-sdk`, `bin/clang`, `bin/clang++`,
`share/wasi-sysroot`) satisfied `find_package(WASISDK)` for the other suites at configure time —
the stub is never invoked because only the new target was built.

```sh
cmake -S /mnt/g/test/work/upstream/wasm-micro-runtime/tests/unit -B ~/osa-t24/unit-build-classic \
  -DWAMR_BUILD_TARGET=X86_64 -DFULL_TEST=OFF -DWAMR_BUILD_FAST_INTERP=0 \
  -DWABT_DIR=$HOME/osa-t24-wabt/root/usr -DWASISDK_ROOT=$HOME/osa-t24/fake-wasi-sdk
cmake --build ~/osa-t24/unit-build-classic --target float_rounding_nan_test -j16
ctest --test-dir ~/osa-t24/unit-build-classic/float-rounding-nan --output-on-failure
# same with -DWAMR_BUILD_FAST_INTERP=1 (unit-build-fast)
```

| Mode | Result |
|---|---|
| classic-interp (`WAMR_BUILD_FAST_INTERP=0`) | **10/10 passed** (`FloatRoundingNanTest.{f32,f64}_{ceil,floor,trunc,nearest}_quiets_nan`, `abs_preserves_signalling_nan_payload`, `rounding_keeps_non_nan_values`) |
| fast-interp (`WAMR_BUILD_FAST_INTERP=1`) | **10/10 passed** |

Honest note on red/green: the unit tests build at `-O0` (`CMAKE_BUILD_TYPE Debug`), where GCC calls
glibc's IFUNC-resolved `ceilf` etc. (SSE4.1 `roundss` on this host), which already quiets sNaN. I
copied the suite into a scratch base worktree at `e2666d71` and confirmed it also passed there
(9/9 at that point, before the `abs` case was added; `abs` is unchanged by the fix so it passes on
base too): the unit suite is a spec-conformance/regression guard for compilers/libms that preserve
sNaN and for `abs`, not a reproducer on this host. The CI regression suite below is the red/green
guard because it compiles with `-O1`.

### 3) Regression test (`tests/regression/ba-issues`, CI configuration Debug + ASAN → `-O1`)

The CI uses the same ubuntu-22.04/GCC 11.4 setup; `build_run.py` builds `iwasm-default`
(`-DWAMR_BUILD_REF_TYPES=1 -DWAMR_BUILD_AOT=1 -DWAMR_BUILD_FAST_INTERP=1`) with
`-DCMAKE_BUILD_TYPE=Debug -DWAMR_BUILD_SANITIZER=asan` (GCC flags include `-g -O1 ...`).

- **Red on base**: built `e2666d71` (scratch worktree, same cmake flags, removed afterwards) and ran
  the fixture directly: `all_quiet` returned **`0xff:i32`** for both classic (`--interp`) and fast
  interpreters; `f32_ceil` returned `0x7f800001:i32`. (Debug+ASAN binary at
  `~/osa-t24/build-base-asan/iwasm`.)
- **Green on fix**: from `tests/regression/ba-issues`:

```sh
# wamrc was pre-built into tests/regression/ba-issues/build/build-wamrc against system LLVM 14.0.0
# (/usr/lib/llvm-14/lib/cmake/llvm). LLVM 14 lacks LLVMGetVersion (called unguarded in
# wamr-compiler/main.c), so a scratch-only `-include .../llvm14-shim.h` supplied it; no repo file
# was changed for this. CI uses the bundled newer LLVM and does not need the shim.
python3 build_run.py --llvm-dir /usr/lib/llvm-14/lib/cmake/llvm -i 5358
```

  Result:

```text
test BA issue #5358 [classic-interp] ... == PASS ==
test BA issue #5358 [fast-interp] ... == PASS ==
test BA issue #5358 [wamrc] expected compile successfully... == PASS ==
test BA issue #5358 [aot] ... == PASS ==
Total: 3  Passed: 3  Failed: 0
```

  The AOT run (`wamrc` default options → LLVM `llvm.ceil.f32` etc.) returned `0x0:i32` before and
  after our fix, i.e. default AOT already produces quiet NaNs, matching the issue report. The
  fixture's `out.aot` and the harness `build/` directory were removed after the run (both gitignored).

### 4) Formatting / policy checks

- `clang-format 21.1.0` (installed via pip wheel `clang-format==21.1.0`, matching CI's version) on
  `wasm_interp_classic.c`, `wasm_interp_fast.c`, `float_rounding_nan_test.cc`:
  `--style=file --Werror --dry-run` → clean for all three.
- New files follow the repo naming rules (directories with `-`, files with `_`) and carry
  `Copyright (C) 2026 WAMR Community.` + `SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception`
  headers (`.wat` fixtures included too).
- No compiler warnings from the modified/new sources in the Release and unit builds.

## Gaps / notes

- **AOT "builtin intrinsics" path not changed or verified**: `core/iwasm/aot/aot_intrinsic.c`
  (`aot_intrinsic_ceil_f32` etc., used only with `wamrc --disable-llvm-intrinsics`, i.e. XIP mode)
  has the same host-`ceilf` pattern and could preserve sNaN when the runtime is built with `-O1`+.
  It is outside the issue scope (the issue reports default AOT as correct) and I could not exercise
  it locally: my scratch `wamrc` (LLVM 14.0.0) segfaults whenever `--disable-llvm-intrinsics` is
  passed (pre-existing LLVM-version incompatibility; not caused by this change). Worth a follow-up
  if maintainers want the XIP intrinsic path covered too.
- **Unit suite is not a local red/green reproducer** at the default `-O0` unit build (see above); the
  `ba-issues` regression case is (verified `0xff` on base, `0x0` on fix under `-O1`+ASAN).
- **Not run**: the full `tests/unit` CTest suite (needs real wasi-sdk for the C-to-wasm suites; only
  the new suite was configured/built/run; other suites were not built and the wasi-sdk stub exists
  only in WSL scratch), the full `ba-issues` suite (only `-i 5358`), the WAMR spec-test suite
  (external checkout; its runner also treats any NaN as equal to any NaN, so it would not detect
  this bug), and fast-JIT (not in scope; issue reports it already returns quiet NaNs).
- **`sqrt`** left on `DEF_OP_MATH` per issue scope ("optionally sqrt"); verified quiet
  (`0x7fc00001`) on this host because SSE `sqrtss`/`sqrtsd` quiet sNaN.
- Local `wamrc` used a scratch-only LLVM 14 shim for `LLVMGetVersion`; the committed tree does not
  contain it and CI's bundled LLVM does not need it.
- Scratch/build artifacts live outside the repository commit: `G:/test/work/upstream/simde`,
  `G:/test/work/upstream/wasm-micro-runtime-t24-scratch/`, WSL `~/osa-t24*`. The base worktree was
  removed (`git worktree list` shows only `G:/test/work/upstream/wasm-micro-runtime`). The commit is
  local only; nothing was pushed.
