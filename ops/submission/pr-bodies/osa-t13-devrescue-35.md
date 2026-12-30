## Summary

Adds an optional `--redact` flag to `devrescue analyze` that masks bearer tokens, API keys, passwords and email addresses in every exported report format (Markdown/text, JSON, SARIF, JUnit, `--output` files and `GITHUB_STEP_SUMMARY`).

Fixes #35

## Changes

- `src/engine.js`: exported pure `redact(value)` using deterministic offline regex rules for bearer/authorization tokens; GitHub/AWS/OpenAI/Stripe/Google/Slack/npm-style API keys; password/token assignments and CLI arguments (including quoted, escaped and unterminated values); URL credentials; and email addresses. It recurses over report-like objects/arrays, preserves property names and non-string scalars, and is idempotent.
- `bin/devrescue.js`: `analyze` accepts `--redact` (alongside `--json`, `--markdown`, `--format sarif|junit`, `--output`), applies it to the limited report before rendering so all output paths and the GitHub step summary receive the redacted report, leaves behavior unchanged without the flag, and documents it in `--help`.
- `test/engine.test.js`, `test/cli.test.js`: synthetic-secret positive fixtures, false-positive lookalikes, idempotency, and CLI coverage across formats/summary/output files, including hyphen-prefixed and hyphen-suffixed token fixtures and quoted/unterminated values.

## Verification

- `npm test`: 94 tests, 92 pass, 0 fail, 2 skipped (pre-existing Windows symlink-privilege tests).
- Manual commands on `examples/build.log` with `--redact` in text/Markdown, `--json`, `--format sarif`, `--format junit`, and `--output` produce identical output to non-redacted runs on a clean log; synthetic fixture logs are redacted; `npm run demo` and `npm pack --dry-run` pass.
- Only Windows 11 / Node 22.18 was tested locally.

## Notes

- Developed with AI assistance (Claude Code); I have reviewed and tested the change and will answer review comments.
