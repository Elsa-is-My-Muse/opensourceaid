# Test evidence — osa-t02 — huggingface/smolagents #3535

- Task: osa-t02 — "LocalPythonExecutor must keep AssertionError.args empty for assert without message (#3535)"
- Developer: developer-2 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/huggingface/smolagents/issues/3535
- Branch: `osa/osa-t02` commit `4553aca` (base `e31bf18`)
- Date: 2026-12-30
- Environment: Windows 11, Python 3.13.7, venv `G:/test/work/venvs/smolagents` (editable install of the branch, pytest 9.2.0, numpy, pandas, ruff)

## Change summary

`src/smolagents/local_python_executor.py`:
- `evaluate_assert()` now raises `AssertionError()` with empty args for `assert cond` without a message,
  attaching `"Assertion failed: <cond>"` as `ASSERTION_DIAGNOSTIC_ATTR` on the exception instead of putting it in `args`.
- The top-level `_execute_code()` handler uses that diagnostic in the `InterpreterError` message when the
  assertion escapes uncaught, so uncaught assertions still report the failing condition.

`tests/test_local_python_executor.py`:
- extended `test_assert` to assert the uncaught diagnostic text;
- new parametrized `test_assert_error_args_match_cpython` (5 statements compared against native `exec`);
- new `test_assert_without_message_uses_cpython_fallback_message`;
- new `test_assert_without_message_through_local_executor`;
- new `test_uncaught_assert_without_message_reports_condition` (assert inside a function call).

## Reproduction before the fix

With `src/smolagents/local_python_executor.py` reverted to base:

```
$ pytest tests/test_local_python_executor.py -q -k "assert"
FAILED ...test_assert_error_args_match_cpython[assert False-expected_args0]
FAILED ...test_assert_without_message_uses_cpython_fallback_message
FAILED ...test_assert_without_message_through_local_executor
3 failed, 6 passed, 425 deselected
```

## After the fix

```
$ pytest tests/test_local_python_executor.py -q -k "assert"
9 passed, 425 deselected in 1.44s
```

Full file:

```
$ pytest tests/test_local_python_executor.py -q
3 failed, 428 passed, 3 skipped, 54 warnings in 19.73s
```

The 3 failures are pre-existing on the base commit in this environment (confirmed by re-running
them with the patch reverted): `test_can_import_scipy_if_explicitly_authorized`,
`test_can_import_sklearn_if_explicitly_authorized` (scipy/sklearn not installed in the minimal venv)
and `test_vulnerability_for_all_dangerous_functions[os.system]` (Windows host).

Lint/format:

```
$ ruff format --check src/smolagents/local_python_executor.py tests/test_local_python_executor.py
2 files already formatted
$ ruff check src/smolagents/local_python_executor.py tests/test_local_python_executor.py
All checks passed!
```

## Upstream policy note

`AGENTS.md` / `CONTRIBUTING.md`: a PR must link an issue that a maintainer has validated and assigned;
the issue is currently unassigned, so the owner must ask for assignment before submitting.
`CONTRIBUTING.md` allows agent-assisted contributions with a person accountable for the result.

## Not verified

- Full repository test suite was not run (only `tests/test_local_python_executor.py`); optional
  extras (torch, transformers, etc.) are not installed in the minimal venv.
- `CodeAgent.run()` end-to-end with a real model was not exercised; the deterministic fixed-model path
  from the issue reduces to `evaluate_python_code`, covered by the new tests.

## Review round 2 (commit `b8bcebd`)

Codex review (ops/evidence/osa-t02/review.md) requested changes; see resolution.md. Amended commit
`b8bcebd`: diagnostic lookup restricted to the exact built-in `AssertionError` with empty args; regression
test added for an exception whose `__getattr__` raises. Re-verified: assert tests 9 passed; full file
429 passed, 3 pre-existing failures, 3 skipped; ruff clean.
