# Tests

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

The suite uses only the Python standard library (`unittest`, `subprocess`,
`shutil`, `tempfile`); no third-party packages are required.

Tests that exercise `scripts/` copy the repository into a temporary directory
and run the scripts there, so the real working tree is never modified. The
repository-invariant tests at the end only read existing files.
