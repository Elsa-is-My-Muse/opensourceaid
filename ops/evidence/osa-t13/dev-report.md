# osa-t13 Developer Report — devrescue `--redact` flag

## Target / issue verification

- Repository: `brunnojob/devrescue` (MIT, default branch `main`), local clone `G:/test/work/upstream/devrescue`.
- Issue: https://github.com/brunnojob/devrescue/issues/35 — title `feat(cli): add --redact flag to mask tokens, keys, and emails in exported reports`.
- Re-verified at start via `gh api repos/brunnojob/devrescue/issues/35` and the issue timeline: `state: open`, `assignee: null`, `comments: 0`, labels `enhancement`, `good first issue`; timeline contained only two `labeled` events and no `assigned`, `cross-referenced` or linked-PR events. No linked PR.
- Local only: no push, no fork, no PR, no GitHub comments; no other repository modified.

## Branch / commit

- Branch: `osa/osa-t13` (created from `main` at `d5e752ba`, "Merge pull request #63 from hdphuc201/feat/15-drop-logs").
- Commit: `402c84188167ac3b477db3f49fe0b52353592dc9` (amended twice; supersedes `5eae092bd76eba8faa4b51b6da8154492b042518` and `4ebfc71467357bd6cfd641bfc2867e8552429e0b` after Codex reviews in `G:/test/opensourceaid/ops/evidence/osa-t13/review.md`).
- Author / committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>`
- Subject: `feat(cli): add --redact flag to mask tokens, keys and emails in reports` (no AI trailers).

## Review follow-up history

### First review (fixed in `5eae092b`, kept in `402c8418`)

1. **High — hyphen-ending token rules.** Token boundaries use lookarounds based on the token alphabet instead of `\b`. The Google-style rule consumes a final `-` before `/` or end of string; `sk-`/`rk-` and `xox[baprs]-` rules likewise consume trailing hyphens. Synthetic unit cases plus a CLI path fixture with a hyphen-ending fake Google key as a directory name assert the unflagged reports contain the fake value and every flagged export removes it.
2. **Medium — quoted password/token values.** Assignment and CLI-argument rules mask complete double- and single-quoted values (spaces, commas, semicolons, apostrophes in double quotes) before unquoted fallbacks, preserving quotes and neighboring harmless fields; idempotency tested.
3. **Low — stronger assertions.** Markdown/default output checked for absence of the email local part and presence of entity-encoded placeholders (`REDACTED&#95;EMAIL`, `REDACTED&#95;API&#95;KEY`); SARIF checked for both rule IDs `['typescript', 'go-build']`.

### Second review (fixed in `402c8418`)

1. **High — a hyphen before a key prevented masking.** The negative lookbehind on the `sk-`/`rk-`, Google and Slack rules included `-`, so a separator such as `cache-` before the key failed to match (e.g. `src/cache-xoxb-123456789012-abcdefghijkl/app.go`). Leading boundaries are now `(?<![A-Za-z0-9_])` (allowing `-`, `/`, space, start-of-input, etc. as separators) while trailing checks remain the full token alphabet (`(?![A-Za-z0-9-])` / `(?![A-Za-z0-9_-])`), keeping the trailing-hyphen fix. Added `cache-`-prefixed unit cases for the Google, `sk-proj-` and Slack shapes, and changed the CLI fixture's second path to the isolated `src/cache-xoxb-123456789012-abcdefghijkl/app.go` (only sensitive value in the path). The test asserts the unflagged SARIF location URI is exactly `src/cache-xoxb-123456789012-abcdefghijkl/app.go`, the flagged JSON path is `src/cache-[REDACTED_API_KEY]/app.go`, the flagged default/Markdown/summary/JSON/SARIF outputs contain no fake key, and SARIF keeps both results with rule IDs `['typescript', 'go-build']`.
2. **Medium — unterminated quoted values and escaped delimiters.** Quoted rules now allow backslash-escaped delimiters (`\"`, `\'`, `\\`) and, when the closing delimiter is missing, consume the value up to the line boundary (`\r?\n` or end of input) without consuming the newline, so the next line survives. Untrusted input stays linear: the quoted body uses disjoint alternatives (`[^quote\\\r\n]`, `\\[^\r\n]`, `\\(?=\r?\n|$)`), verified fast (~5 ms) on 8k–16k-char backslash runs. Added unit test `redact masks unterminated quoted values and escaped delimiters up to the line boundary` covering assignment (`password: "demosecret`, `"password": "jsonsecret`), argument (`--token 'tokensecret`), escaped quotes in assignments and arguments, escaped backslash, and a trailing backslash before EOL; it asserts the whole value and next line survival, harmless following fields, and second-pass idempotency.

## Changed files and summary

- `src/engine.js` (+58): exported pure `redact(value)` helper. Offline, deterministic regex rules mask:
  - `authorization:` header values and `Bearer <token>` bearer tokens;
  - API keys: GitHub (`ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_`, `github_pat_`), AWS (`AKIA`/`ASIA` + 16 chars), OpenAI/Stripe-style (`sk-`/`rk-` including `proj-`/`svcacct-`/`admin-`/`ant-` prefixes, `sk_live_`/`sk_test_`/`rk_live_`/`rk_test_`), Google (`AIza...`), Slack (`xox[baprs]-...`), npm (`npm_...`), plus `api_key`/`apikey`/`access_token`/`auth_token`/`client_secret` assignments;
  - passwords: `password`/`passwd`/`pwd` assignments (JSON-style quoted keys, complete or unterminated quoted values, escaped delimiters), `user:password@` URL credentials, `--password`/`--token`/`--api-key` CLI arguments (quoted single/double and unquoted); generic `secret`/`token` assignments;
  - email addresses (`local@domain.tld`).
  - Token rules use leading lookbehind `(?<![A-Za-z0-9_])` (hyphen allowed as a separator) and trailing alphabet lookahead so hyphen-ending keys are fully consumed. Quoted value rules are generated by `quotedBody`/`assignmentQuoted`/`argumentQuoted` helpers and run before unquoted fallbacks; all rules are idempotent. `redact()` accepts a string or a report-like object/array: object keys are preserved, string values are recursively masked; non-string scalars pass through.
- `bin/devrescue.js` (+7/-5): parsed boolean `--redact` in `analyze` (added to `parseArgs`, the allowed-flag list so duplicates/unknown combinations still exit 2, and `--help` usage/explanation). When set, `redact()` is applied to the report (after `--top` limiting) before rendering, so default text/Markdown, `--markdown`, `--json`, `--format sarif`, `--output` files and `GITHUB_STEP_SUMMARY` all receive the redacted report. Without `--redact` the code path returns the original report object unchanged.
- `test/engine.test.js` (+123/-1): four unit tests using synthetic/fake secrets only — positive fixtures for each rule category including hyphen-ending keys and `cache-`-prefixed paths, idempotency and object-recursion checks; complete quoted multiword values with punctuation and neighboring fields; unterminated quoted values, escaped delimiters and line-boundary preservation; false-positive fixtures (`npm@10.9.3`, `node_modules/@types/node`, `user@localhost`, `@scope/package`, `sk-learn-to-rank-pipeline`, `AKIA` prefix, empty `password: `, plain URL, `sku-...`, `src/api.ts(45,7): error TS2322`) asserted unchanged.
- `test/cli.test.js` (+68): CLI test `--redact masks secrets and emails in text, Markdown, JSON, SARIF, summaries and --output`. Synthetic email, hyphen-ending Google-style key and OpenAI-style key in one finding path plus an isolated `cache-`-prefixed Slack-style key path are asserted present in unflagged text/Markdown/JSON/SARIF (including the exact unflagged SARIF URI) and absent from every flagged export; checks JSON placeholder paths, Markdown entity-encoded placeholders and absence of the local part, SARIF result rule IDs, summary content, `--output` file equality with stdout, duplicate/conflicting flag handling, `--help`, and byte-identical output on `examples/build.log` with and without `--redact`.

## Commands run and outcomes

All commands run in `G:/test/work/upstream/devrescue` on branch `osa/osa-t13`, Node v22.18.0, npm 10.9.3, git 2.56.1.windows.2.

| Command | Outcome |
| --- | --- |
| `gh api repos/brunnojob/devrescue/issues/35 --jq ...` | Issue open, unassigned, 0 comments, labels enhancement/good first issue. |
| `gh api repos/brunnojob/devrescue/issues/35/timeline --jq ...` | Only `labeled` events; no assignee, no linked PR/reference. |
| `git clone https://github.com/brunnojob/devrescue.git` (into `G:/test/work/upstream/devrescue`) | Cloned `main` at `d5e752ba`. |
| `git checkout -b osa/osa-t13` | Branch created. |
| `npm test` (before changes) | 65 tests, 63 pass, 0 fail, 2 skipped (Windows symlink-privilege checks). |
| `npm test` (first commit `4ebfc714`) | 68 tests, 66 pass, 0 fail, 2 skipped. |
| `npm test` (after first review, `5eae092b`) | 69 tests, 67 pass, 0 fail, 2 skipped. |
| `npm test` (after second review, amended `402c8418`, run twice incl. final clean state) | 70 tests, 68 pass, 0 fail, 2 skipped (same pre-existing Windows symlink tests). New/updated tests all pass: `--redact masks secrets and emails in text, Markdown, JSON, SARIF, summaries and --output`, `redact masks bearer tokens, API keys, passwords and emails with synthetic fixtures`, `redact masks complete quoted password and token values and keeps neighboring fields`, `redact masks unterminated quoted values and escaped delimiters up to the line boundary`, `redact leaves lookalike versions, scoped packages and plain text unchanged`. |
| `node bin/devrescue.js analyze examples/build.log --redact` | Exit 0; output byte-identical to run without `--redact` (`diff` empty; report contains no sensitive data). |
| `node bin/devrescue.js analyze examples/build.log --redact --json` | Exit 0; valid JSON, 4 findings (`npm-peer, typescript, python-module, port`); `diff` against non-redacted output empty. |
| `node bin/devrescue.js analyze examples/build.log --redact --markdown` | Exit 0; report rendered, identical to non-redacted output. |
| `node bin/devrescue.js analyze examples/build.log --redact --format sarif` | Exit 0; valid SARIF 2.1.0, 4 results; identical to non-redacted output. |
| `node bin/devrescue.js analyze examples/build.log --redact --json --output <tempdir>/out.json` | Exit 0; stderr `DevRescue: report written to ...`; file written. |
| Second-review fixture via CLI: `printf 'src/cache-xoxb-123456789012-abcdefghijkl/app.go:3:4: undefined: x\n' \| node bin/devrescue.js analyze - [format] [--redact]` | Unflagged SARIF URI is `src/cache-xoxb-123456789012-abcdefghijkl/app.go` (location present because the path has no other placeholder); flagged JSON shows `"file": "src/cache-[REDACTED_API_KEY]/app.go"`; flagged default text, `--markdown`, `--json`, `--format sarif` contain the fake key 0 times; flagged SARIF keeps `ruleId: go-build`. |
| First-review fixture via CLI: `printf 'src/AIzaSyA1234567890abcdefghijklmnopqrstu-/app.ts(45,7): error TS2322: mismatch\n' \| node bin/devrescue.js analyze - [format] [--redact]` | Unflagged JSON and SARIF contain the fake key (count 1 each); flagged default text, `--json` and `--format sarif` contain it 0 times; flagged JSON shows `"file": "src/[REDACTED_API_KEY]/app.ts"`. |
| Synthetic leaked log via stdin with email, hyphen-ending Google-style key, `sk-proj-...` and `cache-xoxb-...` in paths (covered by tests) | Without `--redact`, raw values appear in reports; with `--redact`, all outputs and `GITHUB_STEP_SUMMARY` are clean; Markdown contains `&#91;REDACTED&#95;EMAIL&#93;` / `&#91;REDACTED&#95;API&#95;KEY&#93;`; SARIF keeps 2 results with rule IDs `typescript`, `go-build`. |
| `node bin/devrescue.js analyze examples/build.log --redact --redact` | Exit 2, `DevRescue: invalid options...` (duplicate flag rejected as with other boolean flags). |
| `node bin/devrescue.js --help` | Exit 0; usage lists `[--redact]` and the masking explanation line. |
| Node script comparing `redact()` applied vs not applied to JSON/Markdown/SARIF for `examples/build.log` and all 18 `test/fixtures/*` | 0 of 19 files changed — no false positives on existing reports (re-run after both review rounds). |
| Node timing probe on `redact()` with 8k–16k-char backslash/quote runs | ~5 ms total; no catastrophic backtracking. |
| `npm run demo` | Exit 0; `node bin/devrescue.js analyze examples/build.log` ran and printed the report. |
| `npm pack --dry-run` | Exit 0; tarball `brunnodev-devrescue-0.1.0.tgz` with 10 files (`src/engine.js` 36.7 kB included, 78.4 kB unpacked); no tarball written to disk by dry run. |
| `git diff --check d5e752ba..osa/osa-t13` | Clean (no whitespace errors). |
| `git status --porcelain` after amend | Empty (clean working tree). |

## What was NOT verified / notes

- No push, PR, or GitHub comment was made (per task instructions: work locally only).
- `apps/web` checks listed in AGENTS.md (`npm ci`, `npm test`, `npm run lint`, `npm run build`, `npm run typecheck`, `npm run api:build`) were not run: the task scope is the root CLI, no `apps/web` files were changed, and the issue concerns CLI exported reports. The separate browser analyzer was not modified (CONTRIBUTING notes the two engines are separate).
- The root CLI has no standalone "table" output format; its default text report is `markdown()`, which is covered along with `--json` and `--format sarif`.
- `--redact` was added only to `analyze`, matching the existing `--json`/`--markdown`/`--format sarif`/`--output` option group; `compare`, `doctor` and `fix` were intentionally left unchanged (minimal scope).
- When a finding path is redacted, SARIF omits that result's `locations` entry because `exportPath()` rejects the bracketed placeholder as an unsafe path (existing safety behavior); the secret is therefore absent from SARIF, at the cost of dropping that location. JSON and Markdown retain the redacted placeholder path. The isolated `cache-xoxb-...` CLI fixture ensures a missed match would otherwise surface in the SARIF URI.
- Email redaction in Markdown location paths is rendered through the existing HTML-entity escaping for path characters (e.g. `&#91;REDACTED&#95;EMAIL&#93;`); the original address is not present.
- Single-quoted values containing an unescaped apostrophe remain ambiguous for regex and fall back to the unquoted first-token rule; double-quoted values may contain unescaped apostrophes and escaped delimiters and are masked whole. Redaction is best effort, as the CLI already states.
- Performance/linearity of the new regexes on adversarial 16k-char lines was spot-checked only with backslash/quote runs (see above), not benchmarked exhaustively; `npm test` completed normally (~9 s).
- Not tested on Node 24, Linux, or macOS runners (only Windows 11 + Node 22.18.0 locally); the 2 skipped tests are the repo's pre-existing Windows symlink tests in `test/cli.test.js`.
