# OSA-T10 — Independent round-3 testing / verification

## Commit verified

- Repository: `G:/test/work/upstream/cantools`
- Branch: `osa/osa-t10`
- HEAD: `aa919c1e3f55438141d580c6abf388f26686ce27` (`test: tighten C source
  control-flow and build checks`)
- Parent of HEAD: `8082299c305fa2b01c504180f011d76918e7fb25`
- Base: `3e8712d79611d6b8f54dcc3455aaf0d33c1bdf9a` (`git merge-base 3e8712d HEAD`
  equals `3e8712d`)
- `git status --porcelain=v1`: empty (clean) before testing and after all test
  runs; HEAD matches the requested commit.

## Issue #782 status

Re-checked with `gh api` against `cantools/cantools`:

- Title: `test_generate_c_source tests use full file comparison, making
  generator extensions costly`
- State: **open**
- Assignees: none (`[]`)
- Labels: none; `closed_at`: null
- Comments: 7 (`created_at` 2026-03-21, last comment 2026-12-03)
- Timeline cross-reference: only PR #783 (`feat: add is_in_phys_range() to
  generated C source`, merged 2026-03-23), the motivating feature, not a
  competing fix for #782.
- `gh pr list --repo cantools/cantools --state all --search "generate_c_source"`
  and `--search "782"`: no competing open or merged PR implementing this
  test-decoupling change. Results are unrelated merged C-generator fixes
  (#1019 open DBC FLOAT GenMsgCycleTime, #944, #1005, #936, #1031, #960, #926,
  #947, #907, #897, #875), closed unrelated PRs (#906, #869, #727), old merged
  PRs (#600, #246, #394, #137, #102), and #974/#978/#783 from the "782" search.
- Comments describe a preference for behavior/generated-C testing; the
  fork-only branch `ilovegarick/cantools:test/generated-c-range-check` is a
  standalone C99 harness/workflow experiment, not an upstream PR or branch.
- Nothing upstream was modified.

## Commands and results

All commands run from `G:/test/work/upstream/cantools` using
`G:/test/work/venv-osa-t10/Scripts/python.exe` (editable install of this
checkout).

| Command | Result |
| --- | --- |
| `python -m pytest tests/test_command_line.py tests/test_c_source.py -q` | **63 passed, 5 warnings** in 7.08s (0 failed) |
| `python -m pytest -q` | **899 passed, 27 skipped, 1223 warnings** in 25.46s (0 failed; no rerun needed) |
| `python -m ruff check src tests` | **All checks passed!** (exit 0) |
| `git diff --check 3e8712d..HEAD` | clean, no output (exit 0) |

## Round-2 fix diff inspection (`git diff 8082299..HEAD`)

- Diff touches only `tests/test_command_line.py` (+287 / -76).
- New helpers `_return_statement_pattern`, `_if_branch`, `_short_buffer_branch_ok`,
  and `_has_balanced_header_guard` implement the strengthened checks.
- Pack/unpack bodies use `_short_buffer_branch_ok` so the `if (size < Nu)`
  branch itself must `return -EINVAL` and the success return must follow;
  empty-message packs and unpack `return 0`. Init bodies check the
  `msg_p == NULL` branch returns `-1`, then `memset` and `return 0` in the
  remainder.
- Header guard now validated by `_has_balanced_header_guard` (guard opens at
  top, stays on the conditional stack, closing `#endif` is the final directive).
- `_parse_makefile` recognizes recipes only when the raw line starts with a tab
  and normalizes whitespace; fuzzer test asserts non-empty `EXE`, required
  function subset plus exact `test_multiplex_2_*` set, `#include "multiplex_2.h"`,
  and flexible compile-command/regex checks for `-o$(EXE)`.
- `test_c_source_parser_helpers` contains positive and negative focused cases
  for short-buffer branches (including SYM-style `return (0)` counterexamples),
  init branch parsing, header guard early-close/missing-final-endif, makefile
  recipe tab vs spaces, `EXE` empty/missing, and whitespace-tolerant fuzzer
  calls. These fixes are covered by actual assertions/tests, not comments only.

## Tracked files

No tracked files in `G:/test/work/upstream/cantools` were edited, created,
deleted, committed, pushed, or otherwise modified. `git status --porcelain=v1`
was empty both before and after all verification commands. The only file written
was this report: `G:/test/opensourceaid/ops/evidence/osa-t10/tests-round3.md`.

## Verdict

**PASS** — targeted 63 passed / 0 failed; full 899 passed, 27 skipped / 0 failed;
ruff clean; diff check clean; issue still open and unassigned with no competing
PR; commit and branch match; round-2 fixes covered by tests.
