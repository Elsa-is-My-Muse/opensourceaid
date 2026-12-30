# Approval checklist — osa-t02

**Status: AWAITING OWNER APPROVAL — Codex APPROVE on `b8bcebd`; submission prerequisite below must be met first.**

| Field | Value |
| --- | --- |
| Upstream repo | huggingface/smolagents |
| Upstream issue | https://github.com/huggingface/smolagents/issues/3535 |
| Task | osa-t02 — LocalPythonExecutor must keep `AssertionError.args` empty for assert without message |
| Branch / commit | `osa/osa-t02` at `b8bcebd` (base `e31bf18`), local clone `G:\test\work\upstream\smolagents` |
| Diff scope | `src/smolagents/local_python_executor.py` (+15/-3), `tests/test_local_python_executor.py` (+68) — 2 files, 83 insertions / 3 deletions |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t02/review.md`) |
| Test evidence | `ops/evidence/osa-t02/tests.md`, `ops/evidence/osa-t02/resolution.md` |

## Proposed PR

- Title: `fix: keep AssertionError.args empty for assert without message`
- Body (draft):
  - Links `Fixes #3535`.
  - Problem: `LocalPythonExecutor` replaced `AssertionError.args` with `("Assertion failed: <condition>",)` for an `assert` without a message, diverging from CPython (`args == ()`) and changing `str(exc) or "fallback"` logic in executed code.
  - Change: raise `AssertionError()` with empty args; keep the failing-condition text as a diagnostic attribute that is used only when the assertion escapes uncaught, so the top-level `InterpreterError` still shows `Assertion failed: <condition>`. Only the exact built-in `AssertionError` with empty args is inspected (never `getattr` on arbitrary exceptions).
  - Tests: CPython parity matrix for 5 statements, fallback-message case, `LocalPythonExecutor` public path, uncaught diagnostic through a function call, and a regression test where a tool exception's `__getattr__` raises `KeyError`.
  - Use case: user hit this in order-validation code (`except AssertionError as exc: result = str(exc) or "Invalid order"`), see the issue reproducer.
  - Disclosure: developed with AI assistance (Claude Code) under human review; a person will own and answer review comments.

## Verification summary

- `pytest tests/test_local_python_executor.py -q -k assert`: 9 passed.
- Full file: 429 passed, 3 failed (pre-existing environment failures: missing scipy, missing scikit-learn, Windows `os.system`; identical on base), 3 skipped.
- `ruff format --check` and `ruff check`: clean.
- New tests fail on base for the original bug (3 failures) and pass with the patch.

## AI / contribution policy check

- `CONTRIBUTING.md`: "using an agent to contribute to it is entirely legitimate and welcome. What we need is a person who answers for the result".
- `AGENTS.md`: a PR must link an issue the maintainer has validated **and assigned**; PRs without assignment are closed; do not open issue + PR together; describe the real use case (exists in #3535).
- No CLA mentioned in the checked files; PR template asks for use case and disclosure.

## Prerequisite before submission (owner action)

1. Issue #3535 is currently **unassigned**. Ask the maintainer (in the issue thread, as the owner) to assign it / confirm they want an outside PR, and mention that the owner will submit it (the reporter has not claimed it in comments).
2. Once assigned, push the branch to the owner's fork and open the PR with the draft body above (do not add any comment without approval).
3. Do not merge/claim resolution until upstream shows it merged; record in `data/contributions.json` as `open` first.

## Residual risks / not verified

- Full repo test suite (with all optional extras) not run; only the local executor test file with a minimal venv.
- No end-to-end `CodeAgent.run()` with a real model (the deterministic fixed-model path reduces to `evaluate_python_code`, covered).
- Behaviour change for code that relied on the non-CPython message; matches CPython and the issue's expectation.
