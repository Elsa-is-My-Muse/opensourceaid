# Contributing to OpenSourceAid

Thanks for showing up. There are two very different ways to contribute here — **helping on a project** and **helping the hub itself** — and both are welcome.

## 1. Help on an open source project

1. **Find a request.** Browse the [help wanted list](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) or any public project you already know.
2. **Claim your slice.** Comment “I'll take a look” in the issue and say what you plan to look at, so nobody duplicates work.
3. **Work in the open.** Follow the upstream project's own contributing rules (CLA, code style, tests). Do not paste secrets, private logs, or internal code into any issue or PR.
4. **Report back in the issue.** Say what you changed, how you verified it, and what is still unverified. If a PR is waiting on the upstream maintainer, write “pending review” — it does not count as resolved yet.
5. **Register the contribution** in one [contribution issue](../../issues/new?template=contribution.yml) per batch.

## 2. Help the hub itself

- **Translations** — READMEs and guides in more languages. See [docs/guides/translations.md](docs/guides/translations.md).
- **Data and profiles** — add yourself as a volunteer in [`data/volunteers.json`](data/volunteers.json), or add verified records in [`data/contributions.json`](data/contributions.json) through a pull request.
- **Tooling** — the generator and validators in [`scripts/`](scripts/) use only the Python standard library.
- **Docs and design** — better guides, better dashboard, better issue forms.

### Data and profile PR workflow

```bash
# 1. Fork and clone, then create a branch
git checkout -b profile/your-github-login

# 2. Edit data/volunteers.json (see the schema below) and optionally add profiles/<github>.md
# 3. Rebuild the generated files and run the checks
python scripts/validate.py
python scripts/build.py
python scripts/build.py --check

# 4. Commit everything, including the regenerated files
git add data/volunteers.json profiles/ README.md CONTRIBUTIONS.md HALL_OF_FAME.md docs/data.json docs/badges/
git commit -m "profile: add <your-github-login>"
```

> If you have a registered contribution, maintainers can also add the record for you after verifying the public link in your contribution issue. You do not need to open a PR for the hub unless you want to.

### `data/contributions.json` record schema

```json
{
  "id": "2026-12-30-example-42",
  "contributor": "alice",
  "co_contributors": ["bob"],
  "kind": "pr",
  "repo": "owner/project",
  "url": "https://github.com/owner/project/pull/42",
  "status": "merged",
  "date": "2026-12-30",
  "summary": "Fix the YAML loader so empty files no longer crash the CLI."
}
```

| Field | Rules |
| --- | --- |
| `id` | Unique, lowercase letters/digits/dashes. `scripts/add_contribution.py` generates one for you. |
| `contributor` | GitHub login (no `@`), the main person credited. |
| `co_contributors` | Optional list of other GitHub logins who worked on the same item. |
| `kind` | `pr`, `patch`, `review`, `repro`, `docs`, `test`, `translation`, or `other`. |
| `repo` | Upstream repository as `owner/name`. |
| `url` | Public `https://` link to the PR, issue comment, or commit. |
| `status` | For `pr`: `merged`, `accepted_manually`, `open`, `closed_unaccepted`. For other kinds: `delivered`. |
| `date` | `YYYY-MM-DD` of verification / registration. |
| `summary` | One line (max 300 characters): what was done. |

Use the helper to append a record and rebuild in one go:

```bash
python scripts/add_contribution.py --contributor alice --kind pr --repo owner/project \
  --url https://github.com/owner/project/pull/42 --status merged \
  --summary "Fix the YAML loader so empty files no longer crash the CLI."
```

### `data/volunteers.json` entry schema

```json
{
  "github": "alice",
  "display_name": "Alice",
  "skills": ["python", "code review", "ci"],
  "interests": ["developer tools", "docs"],
  "timezone": "UTC+8",
  "intro": "Backend engineer. Happy to review small Python PRs or help reproduce bugs on Linux.",
  "links": [{"label": "GitHub", "url": "https://github.com/alice"}],
  "joined": "2026-12-30"
}
```

## How records are verified

- Every record needs a **public link** that a maintainer can open. Private repos, screenshots only, or verbal claims are not enough.
- Maintainers check the link and set the status:
  - **Merged** — GitHub shows the upstream PR is merged.
  - **Accepted manually** — the PR was not merged directly, but there is a maintainer confirmation or a traceable upstream commit.
  - **Open** — the PR is still open.
  - **Closed, not accepted** — closed without evidence of adoption.
- **Accepted = Merged + Accepted manually.** Passing tests, an approving review, and a merge are verified separately.
- **De-duplication** is by upstream repository and PR number (URL without the fragment, case-insensitive). A PR with co-authors is credited to each person on the record, but counts once site-wide.
- **Non-PR deliveries** (patch, review, reproduction, docs, test, translation) are recorded separately and do not inflate PR statistics.
- The generated files (`README.md` stats block, `CONTRIBUTIONS.md`, `HALL_OF_FAME.md`, `docs/data.json`, `docs/badges/*.json`) must be regenerated with `python scripts/build.py` in the same PR. CI runs `validate.py` and `build.py --check` and will fail if they are out of date.

## Commit and PR conventions

- Keep one logical change per PR (one profile, one translation, one tooling change).
- Never include credentials, tokens, private contact details, or confidential material.
- Respect [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Report concerns privately as described in [SECURITY.md](SECURITY.md).

## Reporting a data correction

Spotted a wrong status, a duplicated record, or a missing co-author? Open an issue with the record `id` and the public evidence, or send a PR that fixes `data/contributions.json` and rebuilds.
