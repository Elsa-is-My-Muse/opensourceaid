# osa-t24 independent final testing/verification — PASS

Verified 2026-12-31 in WSL Ubuntu 22.04: `gcc (Ubuntu 11.4.0-1ubuntu1~22.04.5) 11.4.0`, `cmake 3.22.1`,
16 cores, x86_64 with `sse4_1`. Repository `G:/test/work/upstream/wasm-micro-runtime`
(`/mnt/g/test/work/upstream/wasm-micro-runtime`), branch `osa/osa-t24`, HEAD
`462ef1fbe8b85d8434cd73017012a1d870f0853c`. All builds/runs below were fresh and independent of the
developer's scratch builds; the baseline was `git archive`-extracted at
`e2666d712d07d3a156f040659eb1751d7f3f0ba6` into a scratch directory outside the repository.

## 1. Repository / issue state

- **Clean tree / HEAD**: `git status --porcelain=v1` on Windows is empty; Windows HEAD =
  `462ef1fbe8b85d8434cd73017012a1d870f0853c`, branch `osa/osa-t24`; `git worktree list` shows only the
  main worktree. In WSL, `git status` appears to list every file because the working tree was checked
  out with Windows `core.autocrlf=true` (CRLF on disk, LF blobs); with `core.autocrlf=true` WSL reports
  0 changed files and `git diff HEAD --stat` is empty. This is a pre-existing checkout artifact, not a
  modification.
- **Issue #5358** (`gh api repos/wasm-micro-runtime/wasm-micro-runtime/issues/5358`): `state=open`,
  `assignees=[]`, `comments=0`, `labels=[bug]`, user `xc01`, created/updated `2026-12-30T09:54:30Z`.
  Timeline has one event (`labeled`); no assignment/reference/cross-reference. No competing PR: open-PR
  searches for `NaN` (only unrelated #4950), `rounding`, `snan`, `ceil`, `floor`, `trunc`, `nearest`,
  `quiet` returned no other matches.
- **Commit**: single commit on top of parent `e2666d71`; author `Elsa-is-My-Muse`; subject
  `fix(interp): quiet signalling NaN in scalar f32/f64 rounding ops`; body explains root cause/fix/tests
  and ends `Fixes #5358`; no AI attribution trailer. Diff: 9 files, +460/−16.

## 2. Release reproducer (issue #5358 exact configuration)

Built `product-mini/platforms/linux` with `-DCMAKE_BUILD_TYPE=Release -DWAMR_BUILD_AOT=1
-DWAMR_BUILD_INTERP=1 -DWAMR_BUILD_SIMD=1 -DWAMR_BUILD_REF_TYPES=1
-DFETCHCONTENT_SOURCE_DIR_SIMDE=/mnt/g/test/work/upstream/simde` and `WAMR_BUILD_FAST_INTERP=0`/`=1`,
for both baseline (`e2666d71`) and fix (`462ef1fb`). Fixture: the issue's `interp_snan.wat` copied
verbatim from the issue body, assembled with wabt 1.0.27 `wat2wasm` (275 bytes, hash
`8fe30ad325a535501011b6dbf90e742b49a24a8c30d18910fb6c98187236d0aa`), run with `iwasm --interp -f <fn>`.

**Baseline `e2666d71` — classic and fast identical (sNaN preserved):**

```text
f32_ceil       0x7f800001:i32      f64_ceil       0x7ff0000000000001:i64
f32_floor      0x7f800001:i32      f64_floor      0x7ff0000000000001:i64
f32_trunc      0x7f800001:i32      f64_trunc      0x7ff0000000000001:i64
f32_nearest    0x7f800001:i32      f64_nearest    0x7ff0000000000001:i64
f32_sqrt       0x7fc00001:i32
```

**Fix `462ef1fb` — classic and fast identical (canonical quiet NaN):**

```text
f32_ceil       0x7fc00000:i32      f64_ceil       0x7ff8000000000000:i64
f32_floor      0x7fc00000:i32      f64_floor      0x7ff8000000000000:i64
f32_trunc      0x7fc00000:i32      f64_trunc      0x7ff8000000000000:i64
f32_nearest    0x7fc00000:i32      f64_nearest    0x7ff8000000000000:i64
f32_sqrt       0x7fc00001:i32
```

Result: **PASS**. Matches the dev report exactly; `sqrt` unchanged and already quiet.

## 3. New unit test suite `tests/unit/float-rounding-nan`

Configured `tests/unit` fresh for each mode with `-DWAMR_BUILD_TARGET=X86_64 -DFULL_TEST=OFF`,
`-DWAMR_BUILD_FAST_INTERP=0` / `=1`, `-DWABT_DIR=~/osa-t24-wabt/root/usr`,
`-DWASISDK_ROOT=~/osa-t24/fake-wasi-sdk`, and the previously fetched googletest/cmocka sources via
`FETCHCONTENT_SOURCE_DIR_*`; built only target `float_rounding_nan_test`.

| Mode | Result |
|---|---|
| classic-interp (`WAMR_BUILD_FAST_INTERP=0`) | **10/10 passed** |
| fast-interp (`WAMR_BUILD_FAST_INTERP=1`) | **10/10 passed** |

Cases: `FloatRoundingNanTest.{f32,f64}_{ceil,floor,trunc,nearest}_quiets_nan`,
`abs_preserves_signalling_nan_payload`, `rounding_keeps_non_nan_values`.
Source inspection confirms the tests assert arithmetic-NaN masks over positive/payload/negative
sNaN and qNaN inputs, exact `abs` bit preservation, ties-to-even, `ceil(-0.5) = -0.0`, infinities and
finite values.

Confirmed the developer's honest caveat: the unit suite builds at `-O0` (Debug), where glibc's
SSE4.1-dispatched `ceilf` etc. already quiet sNaN; a scratch baseline copy of the same suite at `-O0`
also passed 10/10. It is a spec-conformance/regression guard, not a local red/green reproducer.

Result: **PASS**.

## 4. Regression test `tests/regression/ba-issues` issue #5358

Committed fixture inspection:
- `rounding_snan.wat` re-assembled with `wat2wasm` is byte-identical to committed `rounding_snan.wasm`
  (421 bytes); `wasm-validate` passes; exports are `f32/f64_{ceil,floor,trunc,nearest}` and `all_quiet`.

`python3 build_run.py --llvm-dir /usr/lib/llvm-14/lib/cmake/llvm -i 5358` from
`tests/regression/ba-issues` (built `wamrc` against system LLVM 14.0.0 with a scratch-only
`-include` shim for `LLVMGetVersion`, exactly as the dev did; no repo file changed):

```text
test BA issue #5358 [classic-interp] ... == PASS ==
test BA issue #5358 [fast-interp] ... == PASS ==
test BA issue #5358 [wamrc] expected compile successfully... == PASS ==
test BA issue #5358 [aot] ... == PASS ==
Total: 3  Passed: 3  Failed: 0
```

Confirmed the review's coverage caveat: `iwasm-default` is built with `WAMR_BUILD_FAST_INTERP=1`, and
WAMR's cmake selects one interpreter at build time, so the `[classic-interp]` label in
`running_config.json` does not by itself exercise the classic interpreter. Independent coverage:

- Committed `rounding_snan.wasm` run directly with `-f all_quiet` (0 = all eight quiet):
  - Release baseline `FAST_INTERP=0`: `0xff:i32`; Release baseline `FAST_INTERP=1`: `0xff:i32`
  - Release fix `FAST_INTERP=0`: `0x0:i32`; Release fix `FAST_INTERP=1`: `0x0:i32`
  - Debug+ASAN baseline classic: `0xff:i32` (per-op `f32_ceil` `0x7f800001`, `f64_ceil`
    `0x7ff0000000000001`); Debug+ASAN baseline fast: `0xff:i32`
  - Debug+ASAN fix classic: `0x0:i32` (per-op `f32_ceil` `0x7fc00000`, `f64_ceil`
    `0x7ff8000000000000`); Debug+ASAN fix fast (ba-issues `iwasm-default`): `0x0:i32`
- AOT on the issue's original `interp_snan.wasm` (`wamrc` default, `iwasm --heap-size=0`):
  `f32_{ceil,floor,trunc,nearest}` and `f32_sqrt` → `0x7fc00001:i32`; `f64_{ceil,floor,trunc,nearest}`
  → `0x7ff8000000000001:i64` — matching the issue's expected AOT behavior (payload-preserving quiet
  NaN). AOT already behaved correctly before the fix and is unaffected by the interpreter change.

Result: **PASS** (classic, fast, and AOT all verified; red on base / green on fix confirmed for both
interpreters under CI's Debug+ASAN `-O1` configuration and under Release `-O3`).

## 5. Diff / commit inspection

Reviewed `git show` for the 9 changed files: only `DEF_OP_MATH_QUIET` added in
`wasm_interp_classic.c` and `wasm_interp_fast.c` (pop operand, host rounding call, replace NaN with
typed `NAN`) and applied to exactly the 8 f32/f64 ceil/floor/trunc/nearest handlers; `abs` and `sqrt`
untouched; unit suite + CMake registration + regression fixture/config added. Commit message
accurately describes the change and has no AI trailer. No blocking issues.

## Cleanup / constraints

- Removed `tests/regression/ba-issues/build/`, `issues/issue-5358/out.aot`, `issues_tests.log`, and the
  WSL scratch verification directory (`~/osa-t24/verify`). `tests/unit/float-rounding-nan` and
  `issues/issue-5358/rounding_snan.{wat,wasm}` remain exactly as committed.
- Post-run Windows `git status --porcelain=v1` is empty; `core/version.h` hash equals its HEAD blob
  (`1baffd2dc7c98520f3dc686c35dd302392dad295`). No tracked edits, commit, push, PR, comment, or upstream
  write was performed. Only this `tests.md` was written.

## Overall verdict: PASS

All required verification passed: issue eligibility, clean tree/HEAD, Release red→green reproducer in
classic and fast interpreters, new gtest suite 10/10 in both modes, and ba-issues #5358 PASS with
independent classic/fast/AOT confirmation. Non-blocking notes: the ba-issues `[classic-interp]` label
runs the fast interpreter (iwasm-default has `FAST_INTERP=1`), the `-O0` unit suite passes on baseline
too, and the XIP `aot_intrinsic` path / full suites remain out of scope as the dev stated.
