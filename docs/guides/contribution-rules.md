# Contribution rules and counting

OpenSourceAid exists to make help **visible and trustworthy**. These rules keep the numbers honest.

## What can be registered

| Kind | `kind` value | Needs a public link to |
| --- | --- | --- |
| Pull request | `pr` | The upstream PR |
| Patch | `patch` | The upstream issue comment / diff / commit |
| Code review | `review` | The review or walkthrough comment |
| Reproduction / verification | `repro` | Your reproduction post or verification comment |
| Documentation | `docs` | The docs PR, commit, or issue comment |
| Tests | `test` | The test PR or verification result |
| Translation | `translation` | The translation PR or published translation |
| Other | `other` | A public record explaining the delivery |

Private or unreachable evidence cannot be verified and will not be recorded.

## Status rules

For `kind: "pr"`:

- `merged` — GitHub shows the PR merged.
- `accepted_manually` — not merged directly, but there is a maintainer confirmation or a traceable upstream commit.
- `open` — the PR is still open (waiting on checks, review, or changes).
- `closed_unaccepted` — the PR was closed without evidence of adoption.

For every other kind: `delivered`.

**Accepted = Merged + Accepted manually.** Passing tests, an approving review, and an actual merge are three different facts; we record them separately rather than treating one as another.

## De-duplication

- Key: upstream repository + PR number, which is the record `url` without its `#fragment`, lower-cased and stripped of a trailing slash.
- A PR with co-authors appears on each contributor's record and count, but counts **once** site-wide (the generator drops duplicate URLs).
- Non-PR deliveries have their own table and do not inflate PR statistics.

## Who gets credit

- The `contributor` is the main person credited; `co_contributors` lists others who worked on the same item.
- **Ask first.** Do not add someone as a co-author or publish their story without their consent.
- Want to be listed by a display name instead of your GitHub login? Put it in `data/volunteers.json` (`display_name`).
- Want to be removed? Open an issue or contact the maintainers; removal requests are honored.

## How records enter the data

1. A contribution is registered through the [contribution form](../../../issues/new?template=contribution.yml), either by the helper or by the requester.
2. A maintainer opens the public link and confirms the status and scope.
3. The record is added to `data/contributions.json` (via PR or by a maintainer using `scripts/add_contribution.py`).
4. `python scripts/build.py` regenerates `README.md` stats, `CONTRIBUTIONS.md`, `HALL_OF_FAME.md`, `docs/data.json`, and the badge JSON. CI fails if generated files are stale.

## Tiers (Hall of Fame)

| Tier | When |
| --- | --- |
| Core Hand | 10+ accepted PRs |
| Skilled Hand | 3+ accepted PRs |
| Rising Hand | 1+ accepted PR |
| Newcomer | Any verified non-PR delivery (review, repro, docs, test, translation) |
| Registered volunteer | Listed in `data/volunteers.json` with no verified record yet |

Tiers are computed from `data/contributions.json`; they are not assigned by hand.
