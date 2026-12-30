# Test evidence — osa-t13 — brunnojob/devrescue #35

- Task: osa-t13 — "feat(cli): add --redact flag to mask tokens, keys, and emails in exported reports"
- Developer: developer-2 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/brunnojob/devrescue/issues/35
- Branch: `osa/osa-t13` commit `4ebfc714` (base `d5e752ba`, main)
- Local clone: `G:\test\work\upstream\devrescue`; independent tester clone: `G:\test\work\tester-osa-t13`
- Date: 2026-12-30
- Environment: Windows 11, Node v22.18.0, npm 10.9.3 (zero runtime dependencies, node:test)

## Change summary

- `src/engine.js` (+31): exported pure `redact(value)` — deterministic offline regex rules masking bearer/authorization tokens,
  GitHub/AWS/OpenAI/Stripe/Google/Slack/npm-style API keys, password/token assignments and CLI args, URL credentials, and
  email addresses; recurses into report-like objects/arrays; idempotent.
- `bin/devrescue.js` (+7/-5): `analyze` accepts `--redact`; when set, redacts the report before rendering so text/Markdown,
  `--json`, `--format sarif`, `--output` files and `GITHUB_STEP_SUMMARY` all receive the redacted report; unchanged path
  without the flag; `--help` documents it; duplicate flag exits 2.
- `test/engine.test.js` (+53/-1), `test/cli.test.js` (+44): synthetic-secret positive fixtures, false-positive fixtures,
  idempotency/object recursion, and CLI coverage across all output formats and `--output`/summary.

## Developer verification (from `dev-report.md`)

- `npm test`: baseline 65 tests (63 pass, 2 skipped) -> after: 68 tests, **66 pass, 0 fail, 2 skipped** (pre-existing
  Windows symlink-privilege tests).
- Manual commands: `analyze examples/build.log --redact` (+ `--json`, `--markdown`, `--format sarif`, `--output`) exit 0 and
  produce identical output to non-redacted runs on a clean log; synthetic secret log via stdin is clean with `--redact` and
  leaks without it; `npm run demo` and `npm pack --dry-run` exit 0.

## Independent tester verification (fresh clone of branch `osa/osa-t13`)

```
$ git clone --branch osa/osa-t13 G:/test/work/upstream/devrescue G:/test/work/tester-osa-t13
$ git log --oneline -1
4ebfc714 feat(cli): add --redact flag to mask tokens, keys and emails in reports
$ npm test
# tests 68
# pass 66
# fail 0
# skipped 2
# duration_ms ~9450

$ node --test --test-name-pattern="redact" test/engine.test.js test/cli.test.js
# tests 4  # pass 4  # fail 0  # skipped 0

$ diff <(node bin/devrescue.js analyze examples/build.log --json) \
       <(node bin/devrescue.js analyze examples/build.log --redact --json)
# identical (no changes on a clean log)

$ node bin/devrescue.js --help | grep redact
4:  devrescue analyze [log|-] [--stdin] [--json|--markdown|--format sarif] [--output <file>] [--redact] [--fail-on-findings] [--top <N>] [--no-color]
14:--redact masks bearer tokens, API keys, passwords and email addresses in every exported report format.
```

## Not verified / notes

- `apps/web` checks were not run (no web files changed; issue scope is the CLI).
- Only Windows 11 / Node 22.18 was tested; the 2 skipped tests are pre-existing Windows symlink tests.
- Redaction is best-effort pattern matching; SARIF omits a location whose path becomes an unsafe bracketed placeholder
  (the secret is still absent from output).
- No upstream push/PR/comment was made from this task yet.

## Review round 1 (Codex REQUEST_CHANGES) and fix — commit `5eae092b`

Codex review (ops/evidence/osa-t13/review.md) found: (1) hyphen-ending Google-style keys survived due to
fixed-length + `\b` boundary; (2) quoted password/token values partly visible; (3) weak Markdown/SARIF assertions.
Fixes in `5eae092b` (4 files, +203/-6): alphabet lookaround token boundaries for hyphen-capable rules; quoted
single/double values handled whole in assignments and CLI arguments with idempotency; strengthened tests
(Markdown placeholder/local-part absence, unflagged leak presence, CLI path fixture with hyphen-ending Google-style
key, SARIF rule IDs typescript/go-build).

Independent tester re-verification (fresh clone of branch at `5eae092b`): `npm test` 69 tests, 67 pass, 0 fail,
2 pre-existing Windows symlink skips; redact-specific tests 5/5 pass; `git diff --check` clean.

## Review round 2 (Codex REQUEST_CHANGES) and fix — commit `402c8418`

Second review (ops/evidence/osa-t13/review.md) found: (1) new negative lookbehinds rejected a hyphen before the
key prefix (e.g. `src/cache-xoxb-...` kept in JSON/Markdown/SARIF URI); (2) unterminated/escaped quoted values left
visible. Fixes in `402c8418` (4 files, +256/-6): leading boundaries on sk-/rk-, Google and Slack rules now allow
hyphen separators while trailing checks keep the full token alphabet; quoted assignment/argument rules handle
backslash-escaped delimiters and unterminated values up to the line boundary; tests add cache--prefixed unit cases,
an isolated CLI fixture verifying unflagged SARIF URI + flagged exports, and unterminated/escaped quote cases with
next-line survival and idempotency.

Independent tester re-verification (fresh clone at `402c8418`): `npm test` 70 tests, 68 pass, 0 fail, 2 pre-existing
Windows symlink skips; redact-specific tests 6/6; `git diff --check` clean.
