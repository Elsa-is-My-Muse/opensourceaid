Hi — I'd like to work on this if it is still available.

I reproduced the issue with the script from the report on current `main`: for `assert <expr>` without a message, `evaluate_assert()` raises `AssertionError("Assertion failed: <expr>")`, so `exc.args` is non-empty and `str(exc) or "fallback"` code in the executed program behaves differently from CPython.

Proposed change: raise a plain `AssertionError()` (empty args) and keep the failing condition as a diagnostic attached to the exception, using it only when the assertion escapes uncaught into the `InterpreterError` message. Tests would cover the CPython parity matrix, the fallback-message case, the `LocalPythonExecutor` path and uncaught diagnostics. I see #3543 attempted a similar fix and was closed for the assignment requirement, so I'm happy to continue that direction if this issue can be assigned to me.

Developed with AI assistance (Claude Code); I have reviewed and tested the change and will answer review comments.
