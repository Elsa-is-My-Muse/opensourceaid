# Maintainer handbook

This page explains how the hub is wired, how to verify a record, and what to do after publishing.

## Repository layout

```
README.md                 Main page (English) + auto-updated stats block
README.<lang>.md          Translations (9 languages)
CONTRIBUTIONS.md          Generated ledger
HALL_OF_FAME.md           Generated wall + tiers
data/meta.json            Name, tagline, repo slug (replace YOUR_GITHUB_USERNAME here)
data/contributions.json   Verified records (source of truth)
data/volunteers.json      Volunteer profiles (source of truth)
scripts/build.py          Generates the files above + docs/data.json + badges
scripts/validate.py       Schema + link checks for data/*.json
scripts/add_contribution.py  Append one record, validate, rebuild
scripts/sync_requests.py  Turns `gh issue list --json ...` into docs/requests.json
docs/index.html           Static dashboard (GitHub Pages) with 9-language UI
docs/launch/              Launch kit: channel checklist + announcement drafts
profiles/                 Self-written volunteer profiles (optional)
.github/ISSUE_TEMPLATE/   Project help, contribution, volunteer, community forms
.github/workflows/        validate, pages, sync-requests, stale, welcome
```

## Verify a contribution

1. Open the public link from the issue. Check that it matches the claimed project and contributor.
2. Assign the status — one of `merged`, `accepted_manually`, `open`, `closed_unaccepted` for PRs, or `delivered` for other kinds. When acceptance is manual, quote or link the supporting evidence.
3. Check for secrets in the posted content; remove/hide if any.
4. Add the record:
   ```bash
   python scripts/add_contribution.py \
     --contributor <login> --co-contributors <a,b> \
     --kind pr --repo <owner/name> --url <https://...> \
     --status merged --summary "..." --date 2026-12-30
   ```
   The script validates, rebuilds generated files, and prints the result.
5. Commit `data/contributions.json` together with the regenerated files and open/merge a PR. CI runs `validate.py` and `build.py --check`.

For a volunteer sign-up, add an entry to `data/volunteers.json` and run `python scripts/build.py`.

## Labels to create once

Create these labels in the repository (script: `scripts/init_labels.sh`, requires an authenticated `gh`):

| Label | Purpose |
| --- | --- |
| `help wanted` | Project help requests (auto-applied by the form) |
| `contribution` | Contribution registration posts |
| `volunteer` | Volunteer sign-ups |
| `community` | Project recommendations, experience, partner search |
| `needs-compute` | Requests that could use spare compute |
| `translation` | Translation help |
| `pending review` | A PR/contribution is waiting on an upstream maintainer |
| `verified` | The record has been checked and added to `data/` |
| `waiting for response` | Applied by the stale workflow after 45 days of silence |

`.github/workflows/sync-requests.yml` publishes open `help wanted` issues to the dashboard as `docs/requests.json`.

## Publishing checklist (one time)

1. Create the GitHub repository and replace `YOUR_GITHUB_USERNAME/opensourceaid` in `data/meta.json` (used for dashboard issue links).
2. Push the repository, then check **Settings → General**:
   - Description: `Lend a hand — or a GPU — to open source projects that need it. Global volunteer mutual aid for open source.`
   - Website: your GitHub Pages URL once enabled.
   - Topics: `open-source`, `volunteer`, `mutual-aid`, `help-wanted`, `community`, `good-first-issue`, `compute`, `translation`.
3. **Settings → Pages → Build and deployment → Source: GitHub Actions** (the `pages.yml` workflow deploys `docs/`).
4. **Settings → Features**: enable **Discussions** and **Issues** (issue forms are on by default once the templates exist).
5. **Settings → Security**: enable private vulnerability reporting.
6. **Settings → Actions → General → Workflow permissions**: allow the default `GITHUB_TOKEN` to read/write? No — it is safer to leave default read-only; the `sync-requests.yml` and `pages.yml` workflows request `contents: write` / `pages: write` explicitly at the job level.
7. Create the labels above (run `scripts/init_labels.sh` or create them manually).
8. Replace the Code of Conduct contact placeholder with a real public contact or moderation channel.
9. Upload `docs/assets/banner.svg` (or a PNG screenshot) as the **social preview** image: Settings → General → Social preview.
10. Create a release `v0.1.0` and a pinned discussion: “Introduce yourself — what can you help with?”. Suggested seed posts are in `docs/launch/launch-plan.md`.
11. Run the launch sequence in `docs/launch/launch-plan.md`.

## Routine maintenance

- Triage new issues within a few days; apply labels, respond in the language of the author if you can (translation tools are fine), and mark verified records with `verified`.
- Weekly: check the dashboard and `CONTRIBUTIONS.md` for stale “open” PRs; update statuses when upstream PRs get merged or closed.
- The stale workflow marks `waiting for response` after 45 days and closes after 30 more days if nothing changes. Pinned or `community`/`volunteer`/`contribution` issues are exempt.
- Every change to `data/` must be rebuilt (`python scripts/build.py`) and pass CI.

## Moderation principles

- Assume good faith first; ask clarifying questions before removing anything.
- Remove secrets and personal data immediately, then tell the author privately how to rotate the secret.
- Enforce the Code of Conduct with proportionate warnings; ban for sustained or severe behavior.
- Never edit someone's contribution record to increase numbers; corrections should cite public evidence.
