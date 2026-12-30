# Contributing to OpenSourceAid

Thanks for showing up. There are two very different ways to contribute here — **helping on a project** and **helping the hub itself** — and both are welcome.

## 1. Help on an open source project

1. **Find a request.** Browse the [help wanted list](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) or any public project you already know.
2. **Claim your slice.** Post a short note in the issue about which part you will handle, so two people don't chase the same piece.
3. **Work in the open.** Follow the upstream project's own contributing rules (CLA, code style, tests). Do not paste secrets, private logs, or internal code into any issue or PR.
4. **Report back in the issue.** Say what you changed, show how you checked it, and flag anything still untested. If a PR is waiting on the upstream maintainer, write “pending review” — it does not count as resolved yet.
5. **Register the contribution** — group a whole batch into a single [contribution issue](../../issues/new?template=contribution.yml).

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

- A maintainer must be able to open a **public link** for every record — private repositories, screenshots alone, or verbal claims don't qualify.
- Maintainers open the link and assign a status:
  - **Merged** — the upstream repository itself shows the pull request merged.
  - **Accepted manually** — the change landed another way: a maintainer confirms it, or the commit exists upstream.
  - **Open** — still awaiting checks, review, or revisions upstream.
  - **Closed, not accepted** — closed with no sign of adoption.
- **Accepted total** is the sum of merged and manually accepted PRs; a green test run, an approving review, and a merge are checked as separate facts.
- **De-duplication** keys on the upstream repository plus PR number (the URL without its fragment, case-insensitive). Every co-author named on a PR gets credit, yet the PR itself is counted once globally.
- **Non-PR deliveries** (patch, review, reproduction, docs, test, translation) are recorded separately and do not inflate PR statistics.
- The generated files (`README.md` stats block, `CONTRIBUTIONS.md`, `HALL_OF_FAME.md`, `docs/data.json`, `docs/badges/*.json`) must be regenerated with `python scripts/build.py` in the same PR. CI runs `validate.py` and `build.py --check` and will fail if they are out of date.

## Commit and PR conventions

- Keep one logical change per PR (one profile, one translation, one tooling change).
- Never include credentials, tokens, private contact details, or confidential material.
- Respect [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Report concerns privately as described in [SECURITY.md](SECURITY.md).

## Reporting a data correction

Spotted a wrong status, a duplicated record, or a missing co-author? Open an issue with the record `id` and the public evidence, or send a PR that fixes `data/contributions.json` and rebuilds.
