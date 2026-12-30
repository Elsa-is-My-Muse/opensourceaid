# Secret Scanning Audit — 2026-12-30

## 1. Executive summary

GitHub secret scanning raised three `google_api_key` alerts on the two public
repositories in scope (`Elsa-is-My-Muse/opensourceaid` and
`Elsa-is-My-Muse/devrescue`). The flagged string was traced to a synthetic test fixture
that our own `osa-t13` work added to evidence documentation and devrescue tests earlier
the same day. It is **not a real Google API key**, was never used to call any Google API,
and no real credential of any kind was found in either repository.

Actions taken:

- Replaced the literal fixture in the opensourceaid evidence docs with explicit
  placeholders (`YOUR_GOOGLE_API_KEY`, `YOUR_SLACK_BOT_TOKEN`).
- Refactored the devrescue tests to assemble synthetic fixtures at runtime from
  placeholder text (`bb1c0998`, pushed to the PR #65 branch, no force push).
- Added Gitleaks protection to opensourceaid: configuration, pre-commit hook,
  `.githooks/pre-commit`, and a GitHub Actions workflow scanning both history and the
  working tree.
- Confirmed GitHub push protection is already enabled on both repositories.
- Did **not** revoke any key (none is real), did **not** rewrite git history or force
  push, and did **not** close any GitHub alert — those remain owner decisions.

Residual risk is low: only the historical commits still contain the synthetic literal
(see §6). All three GitHub alerts were resolved as `used_in_tests` on 2026-12-30T16:00Z
on owner instruction, with resolution comments pointing to this audit.

## 2. Scope

| Repository | Visibility | Default/base branch audited | Notes |
| --- | --- | --- | --- |
| `Elsa-is-My-Muse/opensourceaid` | public | `main` | hub repo, 37 commits, 3 remote branches |
| `Elsa-is-My-Muse/devrescue` | public | upstream `main` + PR branch `fix/redact-reports-flag` (fork) | fork of `brunnojob/devrescue`, 4,821 commits, 19 remote branches in local clone |

Methods:

- GitHub REST API: `repos/{owner}/{repo}/secret-scanning/alerts?state=open|resolved`,
  alert `/locations`, and repository `security_and_analysis` settings.
- Local clones: current working trees, all local and remote branches, and full git
  history inspected with `git grep`/`git log -G` pickaxe searches and
  **Gitleaks v8.30.1** (`gitleaks dir` and `gitleaks git --log-opts="--all"`).
- File classes checked: `.env*`, configuration files, test reports, Markdown docs,
  logs, example code, tests, and CI/workflow files.
- Credential families searched: Google API keys (`AIza…`), GitHub classic and
  fine-grained tokens (`ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_`, `github_pat_…`),
  OpenAI/DeepSeek-style secret keys (`sk-…`/`rk-…`, including `sk-proj-` variants),
  AWS access key IDs (`AKIA`/`ASIA`/`ABIA`/`ACCA` + 16), Stripe keys (`sk_live_`/`rk_`),
  Slack tokens (`xox[baprs]-…`), npm tokens (`npm_…`), JWTs, PEM private keys,
  passwords and database URLs.

## 3. Alert inventory

Values are intentionally not reproduced in full; all flagged values are synthetic
sequential fixtures (`AIzaSyA` followed by `1234567890` + alphabet, 39 characters,
ending in `-` or `v`).

| Repo | Alert | Type | State | Labels / flags | Location(s) | Commit |
| --- | --- | --- | --- | --- | --- | --- |
| opensourceaid | #1 | `google_api_key` (Google API Key) | Resolved (`used_in_tests`, 2026-12-30T16:00:08Z) | Public leak, Multi-repository, validity Unknown | `ops/evidence/osa-t13/dev-report.md:62` | `67ab7f97` |
| devrescue | #1 | `google_api_key` | Resolved (`used_in_tests`, 2026-12-30T16:00:11Z) | Public leak, Multi-repository, validity Unknown | `test/engine.test.js:19`, `test/cli.test.js:40` | `482672ab` |
| devrescue | #2 | `google_api_key` | Resolved (`used_in_tests`, 2026-12-30T16:00:14Z) | Public leak, validity Unknown | `test/engine.test.js:30` | `482672ab` |

No open alerts remain on either repository; all three were resolved by the repository
owner as synthetic test fixtures after the audit confirmed no real credential exists.

Observed out of scope: `Elsa-is-My-Muse/hq-website` currently has two open
`google_api_key` alerts (files `assets/js/calendar.js` and `assets/js/upcoming.js`).
They are unrelated to this incident, were not audited or modified, and should be
reviewed separately as soon as possible (§7).

## 4. Classification: synthetic test fixture, not a real key

Evidence:

1. **Value shape.** The string is `AIza` + a purely sequential suffix
   (`1234567890` followed by `abcdefghijklmnopqrstu`/`…v`), with no randomness. Real
   Google API keys are random.
2. **Origin and date.** The literal was authored by us on 2026-12-30 in the devrescue
   redaction tests and summarized in the `osa-t13` evidence report; GitHub created all
   three alerts at 2026-12-30 13:07 UTC.
3. **Usage.** It appears only in test fixtures and documentation of redaction behavior.
   It was never configured in any client, never sent to Google, and never validated; no
   environment variable, secret store or config file references it.
4. **Validity = Unknown.** GitHub reports `validity: unknown` because it did not verify
   the value with the provider. This does not mean the key is valid.
5. **No other matches.** Searches across both repositories found no other
   credential-shaped strings besides known synthetic fixtures and placeholder examples.

Conclusion: false positive caused by key-shaped synthetic test data; **no revocation or
rotation is required**.

## 5. Other credential checks

- `.env` / credentials / key files: opensourceaid tracks none. devrescue's only
  `.env*` files are upstream `.env.example` templates containing placeholders
  (`YOUR_OAUTH_APP_CLIENT_ID`, `YOUR_EXISTING_BASE64_KEY`, etc.); no `.env` file is
  committed.
- PEM private keys: none in either repository's history (`git log -G` pickaxe).
- Gitleaks v8.30.1, default rules:
  - opensourceaid: 0 findings in working tree and 0 in full history.
  - devrescue at the alert commit `482672ab`: 7 findings, all in
    `test/engine.test.js` / `test/cli.test.js` and all synthetic fixtures
    (3 `gcp-api-key`, 2 `stripe-access-token`, 1 `jwt`, 1 `generic-api-key`).
    Working tree after `bb1c0998`: 0 findings.
- Upstream devrescue `origin/main` contains its own synthetic example token
  (`ghp_` + alphabet sequence) in `apps/web/src/lib/samples.ts` and
  `apps/web/src/lib/sync-report.test.ts`; it is a well-known placeholder allowlisted by
  Gitleaks defaults and was not part of our alerts or changes.
- No Google, GitHub, OpenAI, DeepSeek, AWS, Stripe, Slack, npm, JWT or private-key
  credentials were found in current files or history of either repository.
- Gitleaks default rules miss key-shaped strings next to `/` in paths and
  low-entropy literals; the new `.gitleaks.toml` adds strict provider-format rules to
  close that gap (verified against synthetic probes).

## 6. Remediation

### 6.1 opensourceaid (working tree)

- `ops/evidence/osa-t13/dev-report.md`: replaced 6 literal synthetic fixtures with
  `YOUR_GOOGLE_API_KEY` / `YOUR_SLACK_BOT_TOKEN` placeholders.
- `ops/evidence/reviewer-rereview-t13-v3-body.txt`: replaced 1 synthetic Slack token
  with `YOUR_SLACK_BOT_TOKEN`.
- Current tree and all branches scan clean with Gitleaks.

### 6.2 devrescue (PR #65)

- Branch `osa/osa-t13`, new commit `bb1c0998` (on top of `482672ab`, non-force):
  `test/engine.test.js` and `test/cli.test.js` now build every synthetic credential at
  runtime from explicit placeholder strings (e.g. `YOUR_GOOGLE_API_KEY`,
  `YOUR_OPENAI_API_KEY`, `YOUR_SLACK_BOT_TOKEN`) instead of storing key-shaped
  literals. Redaction assertions and coverage are unchanged.
- `npm test`: 94 tests, 92 passed, 0 failed, 2 skipped (same as before the change).
- Pushed to `Elsa-is-My-Muse/devrescue` branch `fix/redact-reports-flag`; PR #65
  (`brunnojob/devrescue#65`) now includes `bb1c0998`. No amend, rebase or force push.
- Working tree after the commit scans clean with Gitleaks.

### 6.3 Git history risk

Git history was **not** rewritten (prohibited without owner approval). The synthetic
literals still exist in:

- opensourceaid commit `67ab7f97a335f1030d37964134959a42653ad9da`
  (`ops/evidence/osa-t13/dev-report.md`, and the reviewer body file);
- devrescue commit `482672abd5160e3a3be46b2ade8be1d173988b46` (the PR #65 branch
  history; the PR tip is fixed by `bb1c0998`).

Because the values are synthetic and were never valid, the risk of leaving them is low.
`.gitleaks.toml` allowlists only these exact legacy fixtures so the CI workflow stays
green while any new literal is caught. If the owner later wants the history scrubbed
(e.g. to clear scanner noise), it requires approval plus coordination for the open PR;
do not force-push.

### 6.4 GitHub push protection

Already **enabled** on both public repositories:

| Setting | opensourceaid | devrescue |
| --- | --- | --- |
| `secret_scanning` | enabled | enabled |
| `secret_scanning_push_protection` | enabled | enabled |
| `secret_scanning_validity_checks` | disabled | disabled |
| `secret_scanning_non_provider_patterns` | disabled | disabled |

No setting change was needed or made. Optionally the owner can enable validity checks
and non-provider patterns in repository settings to reduce false positives and catch
custom patterns.

### 6.5 Owner actions still required

1. ~~Review and resolve GitHub alerts~~ — **Done**: on 2026-12-30T16:00Z the owner
   directive was carried out and all three alerts (opensourceaid #1, devrescue #1/#2)
   were resolved as `used_in_tests` with explanatory comments. Current open-alert count
   is 0 on both repositories.
2. Decide whether to audit `Elsa-is-My-Muse/hq-website`'s two open `google_api_key`
   alerts (out of scope for this audit).
3. Optional: enable validity checks / non-provider patterns, and consider making the
   Gitleaks workflow a required status check.

## 7. Automated protection plan

Added to opensourceaid (committed and pushed with this audit):

| File | Purpose |
| --- | --- |
| `.gitleaks.toml` | Extends Gitleaks default rules with strict Google, GitHub classic/fine-grained, AWS, OpenAI/DeepSeek, Stripe, Slack and npm rules; allowlists only the exact legacy synthetic fixtures from this incident. |
| `.pre-commit-config.yaml` | `pre-commit` hook pinning `gitleaks` v8.30.1 with `--config=.gitleaks.toml --redact`. |
| `.githooks/pre-commit` | Native git hook alternative; scans staged changes, skips with a warning if `gitleaks` is not installed. Enable with `git config core.hooksPath .githooks`. |
| `.github/workflows/gitleaks.yml` | CI on push to `main`, all pull requests and manual dispatch: checks out full history, installs Gitleaks v8.30.1, runs `gitleaks git --redact --no-banner --config .gitleaks.toml .` and `gitleaks dir ...`. `contents: read` only. |

Contributor guidance was added to `SECURITY.md`: use placeholders, build fixtures at
runtime, install a local hook, and escalation steps for alerts.

Verification performed:

- `gitleaks git --redact --no-banner --config .gitleaks.toml .` → no leaks (hub).
- `gitleaks dir --redact --no-banner --config .gitleaks.toml .` → no leaks (hub and
  devrescue working tree).
- Pre-commit hook tested: blocks a staged synthetic AWS key and a valid-shape synthetic
  Google key (exit 1); allows a safe file (exit 0).
- Custom rules verified to fire on random-format synthetic tokens for all eight provider
  families; placeholders such as `YOUR_GOOGLE_API_KEY` do not match.
- Workflow and pre-commit YAML validated; Gitleaks v8.30.1 downloaded from the official
  GitHub release.

Residual limitations:

- Gitleaks cannot catch secrets in binary files, encoded/obfuscated payloads, or
  providers outside the configured rules; push protection is the server-side backstop.
- The local hook is opt-in per clone and skips if `gitleaks` is missing; CI remains the
  authoritative check.
- Git history is immutable here until an owner-approved rewrite; old synthetic fixtures
  remain visible in commits listed in §6.3.

## 8. Appendix — commands used (safe, redacted)

```sh
# GitHub alert and location inspection (metadata only; no secret values fetched)
gh api "repos/Elsa-is-My-Muse/opensourceaid/secret-scanning/alerts?state=open"
gh api "repos/Elsa-is-My-Muse/opensourceaid/secret-scanning/alerts/1/locations"
gh api "repos/Elsa-is-My-Muse/devrescue/secret-scanning/alerts?state=open"
gh api "repos/Elsa-is-My-Muse/devrescue" --jq '.security_and_analysis'

# Local scanning (Gitleaks v8.30.1)
gitleaks dir --redact --no-banner --config .gitleaks.toml .
gitleaks git --redact --no-banner --log-opts="--all" --config .gitleaks.toml .
gitleaks git --pre-commit --staged --redact --no-banner --config .gitleaks.toml .

# devrescue verification
npm test   # 94 tests, 92 pass, 0 fail, 2 skipped
```

No real secret values were written to this report, logs, commits, or PR comments.
