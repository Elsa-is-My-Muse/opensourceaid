# OSA-T10 — Independent round-2 testing / verification

## Commit verified

- Repository: `G:/test/work/upstream/cantools`
- Branch: `osa/osa-t10`
- HEAD: `8082299c305fa2b01c504180f011d76918e7fb25` (`test: strengthen C source generator structural checks`)
- Parent of HEAD: `fd45af2bfa3c582025a8f455377763e902c36652`
- Base: `3e8712d79611d6b8f54dcc3455aaf0d33c1bdf9a` (`git merge-base 3e8712d HEAD` equals `3e8712d`)
- `git -C G:/test/work/upstream/cantools status --short`: empty (clean) before testing and after all test runs; HEAD matches the requested commit.

## Issue #782 status

Re-checked with `gh api` against `cantools/cantools`:

- Title: `test_generate_c_source tests use full file comparison, making generator extensions costly`
- State: **open**
- Assignees: none
- Comments: 7 (`created_at` 2026-03-21, last comment 2026-12-03)
- Labels: none; `closed_at`: null
- Timeline: the only cross-referenced PR is #783 (`feat: add is_in_phys_range() to generated C source`, merged 2026-03-23), the motivating feature, not a competing fix for #782.
- `gh pr list --repo cantools/cantools --state all --search "generate_c_source"` and `--search "782"`: no competing open or merged PR implementing this test-decoupling change. Recent results touching `generate_c_source`/mentioning 782 are unrelated merged C-generator fixes (#974, #978, #944, #1005, #936, #1031, #960, #926, #947, #907, #897, #875) and closed/unrelated PRs (#869, #906, #783).
- Comments describe a preference for behavior/generated-C testing; the fork experiment (`ilovegarick/cantools:test/generated-c-range-check`) is a standalone C99 harness/workflow branch in a fork, not an upstream PR or branch.
- Nothing upstream was modified.

## Commands and results

All commands run from `G:/test/work/upstream/cantools` using
`G:/test/work/venv-osa-t10/Scripts/python.exe` (editable install of this checkout).

| Command | Result |
| --- | --- |
| `python -m pytest tests/test_command_line.py tests/test_c_source.py -q` | **63 passed, 5 warnings** in 7.03s (0 failed) |
| `python -m pytest -q` | **899 passed, 27 skipped, 1223 warnings** in 26.30s (0 failed; no rerun needed) |
| `python -m ruff check src tests` | **All checks passed!** (exit 0) |
| `git diff --check 3e8712d..HEAD` | clean, no output (exit 0) |

## Review-fix diff inspection (`git diff fd45af2..HEAD`)

- Diff touches only `tests/test_command_line.py` (+785 / -120, 905 changed lines).
- Adds parser/assertion helpers: `_c_function_pattern`, `_parse_c_functions`,
  `_find_matching_brace`, `_parse_c_function_bodies`, `_find_c_struct_names`,
  `_parse_c_structs`, `_parse_c_defines`, `_c_preprocessor_directives`,
  `_parse_makefile`, `_known_function_families`, `_expected_choice_names`.
- Adds `test_c_source_parser_helpers` covering comment stripping with
  string/char literals, indented/wrapped prototypes, bit fields, define
  continuations, preprocessor directives, and makefile comment/continuation parsing.
- Existing generator tests (`test_generate_c_source`,
  `_no_signal_encode_decode`, `_sender_node_no_signal_encode_decode`,
  `_database_name`, `_working_directory`, `_bit_fields`, `_sender_node`,
  `_generate_fuzzer`, `_sym`, etc.) now assert parsed structure, exact known
  API families/macros/structs, function body behavior (returns, memset,
  rounding, node-filtered fields), fuzzer helper/makefile rules, and choices.
- `test_generate_c_source_working_directory` resolves the DBC path and runs in
  `tempfile.TemporaryDirectory()` via `contextlib.chdir()` without `-o`,
  asserting default-cwd output safely.
- Assertions are database-derived and substantive (exact expected names/values,
  regexes on parsed bodies, negative assertions for excluded node output and
  absent `round`/`math.h`), not weak smoke checks.

## Tracked files

No tracked files in `G:/test/work/upstream/cantools` were edited, created,
deleted, committed, pushed, or otherwise modified. `git status --short` was
empty both before and after all verification commands. The only file written
was this report: `G:/test/opensourceaid/ops/evidence/osa-t10/tests-round2.md`.

## Verdict

**PASS** — targeted 63 passed / 0 failed; full 899 passed, 27 skipped / 0 failed;
ruff clean; diff check clean; issue still open and unassigned with no competing
PR; commit and branch match.
