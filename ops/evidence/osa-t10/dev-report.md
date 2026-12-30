# OSA-T10 — Decouple CAN C-source generator tests from full-file comparison

## Issue and policy verification

- Issue: https://github.com/cantools/cantools/issues/782
  - State: open, unassigned, no linked PR that fixes it (timeline checked with
    `gh api repos/cantools/cantools/issues/782/timeline --paginate`).
  - The only cross-referenced PR, #783 ("feat: add is_in_phys_range() to
    generated C source"), is the merged feature that motivated the issue; it
    is not a competing fix for #782.
  - Comments describe a preference for avoiding full-file reference
    comparison; the last comments mention a fork-only experiment
    (`ilovegarick/cantools:test/generated-c-range-check`) and a standalone C99
    harness, not an upstream PR or branch.
  - Searched upstream PRs with `gh pr list --repo cantools/cantools --state all
    --search "generate_c_source"` and `--search "782"`: no competing PR found.
- Repository policy: no `CONTRIBUTING*`, `.github/PULL_REQUEST_TEMPLATE*`, or
  AI-policy file exists in the cloned repository. `.github/workflows/
  pythonpackage.yml` defines the expected checks: `tox -e gh` (pytest),
  `tox -e codegen` (CMake compile/run), `tox -e mypy`, `tox -e ruff`.
  No upstream comments/labels/PRs/branches were modified, and nothing was
  pushed.

## Workspace / branch / commit

- Clone: `G:/test/work/upstream/cantools` (shallow clone of `master`, base
  commit `3e8712d`).
- Branch: `osa/osa-t10` (created from `master`).
- Commit: `fd45af2bfa3c582025a8f455377763e902c36652`
  - Message: `test: decouple C source generator tests from full-file comparison`
  - No AI attribution trailers.

## Changed files

- `tests/test_command_line.py`
  - Removed `assert_files_equal`, `read_utf8_file`, and `remove_date_time`.
  - Added structural C-output helpers that strip comments, normalize
    signatures/whitespace, and parse header prototypes, source definitions,
    struct members (including bit-field widths), and macros.
  - Added `assert_c_source_structure` / `assert_c_source_matches_database`,
    which verify against the loaded database:
    - include guard and standard includes;
    - frame ID, length, extended-frame, cycle-time, message-name and
      signal-name macros with expected values;
    - structs and member raw C types, excluding excluded messages and
      preserving bit-field widths under `--bit-fields`;
    - header declarations and source definitions for pack/unpack/init and
      per-signal encode/decode/is_in_range/is_in_phys_range functions,
      with raw/physical types, `--no-floating-point-numbers`,
      `--use-float`, `--no-exact-integers`, and `--node` filtering;
    - `--use-round` including `<math.h>` and calling `round()`.
  - Converted all `assert_files_equal` users:
    `test_generate_c_source`,
    `test_generate_c_source_no_signal_encode_decode`,
    `test_generate_c_source_sender_node_no_signal_encode_decode`,
    `test_generate_c_source_database_name`,
    `test_generate_c_source_working_directory` (cleanup now in `finally`),
    `test_generate_c_source_bit_fields`,
    `test_generate_c_source_sender_node`,
    `test_generate_c_source_generate_fuzzer` (now checks fuzzer test function
    per message, `LLVMFuzzerTestOneInput`, calls, and makefile source names),
    `test_generate_c_source_sym`.
  - Added explicit normalized checks for representative motohawk functions
    and choices macros.
- `tests/files/c_source/*` was intentionally **not deleted**: `README.rst`
  links to `tests/files/c_source/motohawk.h`, `motohawk.c`,
  `my_database_name.*`, `motohawk_no_floating_point_numbers.*`, and
  `motohawk_sender_node.*` as documentation examples. No test reads these
  files anymore.

## Commands and results

Environment created outside the repo:
`uv venv G:/test/work/venv-osa-t10 --python 3.13`
then `uv pip install -e ".[dev]" pytest parameterized freezegun` and
`uv pip install diskcache`. Python 3.13.7, pytest 9.2.0, editable install of
this checkout.

| Command | Result |
| --- | --- |
| `python -m pytest tests/test_command_line.py -k generate_c_source -q` (first run) | 21 passed, 1 failed: explicit motohawk `assertIn` used a mismatched newline-space snippet; fixed to use normalized parsed signature. |
| `python -m pytest tests/test_command_line.py -q` | **52 passed** |
| `python -m ruff check tests/test_command_line.py` | **All checks passed!** |
| `python -m ruff check src tests` | **All checks passed!** |
| `python -m pytest tests/test_command_line.py tests/test_c_source.py -q` | **62 passed, 5 warnings** (expected UserWarnings from collision tests) |
| `python -m pytest -q` (first full run, without optional `diskcache`) | 894 passed, 27 skipped, 4 failed (`tests/test_database.py`: `test_cache_env_var`, `test_database_comment_reparses_legacy_cache`, `test_kcd_document_comment_reparses_legacy_cache`, `test_message_receivers_reparse_legacy_cache`; failures due optional `diskcache` not installed / `AttributeError: module 'cantools.database' has no attribute 'diskcache'`) |
| `uv pip install diskcache` then `python -m pytest tests/test_database.py -q` | **429 passed, 747 warnings** |
| `python -m pytest -q` (full suite with diskcache) | **898 passed, 27 skipped, 1223 warnings** |

## Unverified / gaps

- Did not run `tox -e codegen` (CMake compile of generated C) or full `tox`
  environments; only Python tests and ruff were run locally. The C codegen
  suite is not affected by these test-only changes, but CI should confirm.
- Did not run `tox -e mypy`; mypy config excludes `tests/` (`exclude =
  "^(?!src).*$"`).
- Local pytest is 9.2.0, while CI/tox pins `pytest==7.4.*`; tests use standard
  unittest/assertions and should be compatible, but exact pinned-version run
  was not performed.
- Did not update README links or delete documentation-only reference fixtures;
  these outputs are now snapshots rather than test goldens.
- No formatting change test was added; structural parsing was designed for
  whitespace/wrapping/order/additive changes, but only current generator
  output was exercised.

## Review follow-up — commit 8082299c305fa2b01c504180f011d76918e7fb25

Codex review verdict was REQUEST CHANGES (`review.md`). Added a new commit
(no amend, no push, no upstream writes) on `osa/osa-t10`:

- Commit: `8082299c305fa2b01c504180f011d76918e7fb25`
  - Message: `test: strengthen C source generator structural checks`
  - Parent: `fd45af2bfa3c582025a8f455377763e902c36652`
- Changed files: `tests/test_command_line.py` only (785 insertions, 120
  deletions). `tests/files/c_source/*` kept for README.rst links.

### Review findings addressed

1. **Working-directory isolation**: resolves the DBC input path before
   changing directory, uses `tempfile.TemporaryDirectory()` with
   `contextlib.chdir()` and omits `-o`, so the default destination is tested
   without touching or deleting repository/peer files on success or failure.
2. **Node filtering / combined no-floating point**: shared helper now checks
   exact signature sets for every known API family (`_encode`, `_decode`,
   `_is_in_range`, `_is_in_phys_range`, `_pack`, `_unpack`, `_init`) in both
   header and source while permitting unrelated future suffixes; rejects
   excluded message structs and all known message/meta/choice macros; requires
   exact struct fields; removed text `_encode(`/`_decode(` checks in favor of
   parsed function-family checks in the shared helper.
3. **Option-specific body behavior**: parses function bodies and checks
   pack/unpack/init size handling, returns, memset, init raw values, exact
   received/unreceived `dst_p->member` fields in unpack bodies, pack field
   references, non-empty returns, per-encoder rounding rules (`round`/`roundf`
   only with `--use-round` and only for scaled non-exact non-float signals),
   and explicit MotoHawk average-radius/temperature encoder expressions plus
   truncating helper casts for default and rounded builds; asserts `<math.h>`
   and `round` presence/absence appropriately.
4. **Fuzzer and makefile**: verifies `LLVMFuzzerTestOneInput` signature and
   calls inside its body, each per-message test helper signature, struct types,
   pack/unpack/round-trip assertion calls, assertion-helper bodies/traps, and
   parses active makefile lines (comments stripped) for `CC`, exact
   `C_SOURCES` (`multiplex_2.c multiplex_2_fuzzer.c`), sanitizer flags, and
   the active `all:` compile rule.
5. **Macros and choices**: parses directives line-by-line to exact replacement
   tokens, checks include-guard open/close pairing and nesting stack, exact
   known-macro name/value sets, full `choices` fixture distinct/duplicate/
   punctuation choice map, and MotoHawk unsigned `(0u)`/`(1u)` choices.
6. **Parser robustness and focused cases**: comment scanner replaces block
   and line comments with whitespace while preserving string/char literals;
   function/struct parsers tolerate indentation, whitespace before `(` and
   `;`, and struct brace/semicolon spacing; struct member parsing restricted
   to expected structs; added `test_c_source_parser_helpers` covering comment
   joining/literals, indented/wrapped prototypes, bitfields, define
   continuations, preprocessor directives, and makefile comment/continuation
   parsing.

### Exact commands and results (review follow-up)

Environment: `G:/test/work/venv-osa-t10` (Python 3.13.7, pytest 9.2.0,
editable checkout, `diskcache` installed).

| Command | Result |
| --- | --- |
| `python -m pytest tests/test_command_line.py -k "generate_c_source or c_source_parser" -q` | **23 passed, 30 deselected** (repeated after final edits) |
| `python -m pytest tests/test_command_line.py tests/test_c_source.py -q` | **63 passed, 5 warnings** |
| `python -m ruff check src tests` | **All checks passed!** |
| `git diff --check` | clean (no output) |
| `python -m pytest -q` (first run after changes) | **1 failed, 899 passed, 27 skipped**: transient `tests/test_plot_without_mock.py::CanToolsPlotTest::test_plot_partially_mapped_choice_signal_with_break_time` Tk `init.tcl` `SystemExit`; isolated rerun of that test passed and `tests/test_command_line.py tests/test_plot_without_mock.py` passed 60/60 |
| `python -m pytest -q` (rerun) | **899 passed, 27 skipped, 1223 warnings** |

Unverified: no native C compilation (`tox -e codegen`), no mypy (`tests/`
excluded by project config), no pinned pytest 7.4/tox run, nothing pushed.

## Round-2 review follow-up — commit aa919c1e3f55438141d580c6abf388f26686ce27

Codex round-2 review (`review-round2.md`) was also REQUEST CHANGES. Added a
new commit (no amend, no push, no upstream writes) on `osa/osa-t10`:

- Commit: `aa919c1e3f55438141d580c6abf388f26686ce27`
  - Message: `test: tighten C source control-flow and build checks`
  - Parent: `8082299c305fa2b01c504180f011d76918e7fb25`
- Changed files: `tests/test_command_line.py` only (287 insertions, 76
  deletions).

### Round-2 findings addressed

1. **Short-buffer error/control-flow**: `_short_buffer_branch_ok` locates the
   `if (size < Nu)` branch (optional braces/condition parentheses), requires
   the branch itself to be `return -EINVAL` (optional return parentheses /
   spacing), and requires the success return to occur after the branch;
   pack/unpack non-empty checks use it, while empty-message packs/unpacks
   still check their zero return. Added positive and counterexample focused
   cases, including SYM length-8 pack/unpack bodies returning `0` from the
   short-buffer branch.
2. **Fuzzer build validation**: `_parse_makefile` now recognizes a recipe only
   when the original line starts with a tab before normalizing whitespace;
   `EXE` must parse to a nonempty value (empty/missing negative cases added);
   fuzzer source must include `"multiplex_2.h"` via preprocessor directive
   parsing; compile rule is matched with flexible command spacing and
   `-o$(EXE)`/quoted output tolerance.
3. **Header guard early close**: `_has_balanced_header_guard` requires the
   guard `#ifndef`/`#define` pair at the top, the guard to remain on the
   conditional stack until the final directive, and the closing `#endif` to
   be the last non-whitespace content after comment stripping; added valid,
   early-close, and missing-final-endif focused cases.
4. **Harmless-change tolerance / formatting**: return/init checks accept
   optional parentheses, braces, and spacing; fuzzer call checks allow
   whitespace around `&`; compile commands normalize whitespace; fuzzer
   checks now require the known assertion/entry helpers as a subset and check
   `test_multiplex_2_*` names exactly, allowing unrelated private helpers;
   `indented_proto` declarations in the focused test are now actually
   indented.

### Exact commands and results (round-2 follow-up)

Environment: `G:/test/work/venv-osa-t10` (Python 3.13.7, pytest 9.2.0,
editable checkout, `diskcache` installed).

| Command | Result |
| --- | --- |
| `python -m pytest tests/test_command_line.py -k "generate_c_source or c_source_parser" -q` | **23 passed, 30 deselected** |
| `python -m pytest tests/test_command_line.py tests/test_c_source.py -q` | **63 passed, 5 warnings** |
| `python -m pytest -q` | **899 passed, 27 skipped, 1223 warnings** |
| `python -m ruff check src tests` | **All checks passed!** |
| `git diff --check` | clean (no output) |

Unverified: no native C compilation (`tox -e codegen`), no mypy (`tests/`
excluded by project config), no pinned pytest 7.4/tox run, nothing pushed.
