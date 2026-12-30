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

- `merged` — the pull request shows as merged in the upstream repository.
- `accepted_manually` — landed another way: a maintainer confirmed it, or the commit can be traced upstream.
- `open` — still awaiting checks, review, or changes upstream.
- `closed_unaccepted` — closed with no evidence that the work was adopted.

For every other kind: `delivered`.

**Accepted total** combines merged and manually accepted PRs. A passing test run, an approving review, and an actual merge are distinct facts, recorded as such.

## De-duplication

- The key is the upstream repository plus PR number — the record `url` with its `#fragment` removed, lower-cased, and stripped of a trailing slash.
- A co-authored PR appears under every credited contributor but is counted **once** globally (the generator drops duplicate URLs).
- Non-PR deliveries have their own table and do not inflate PR statistics.

## Who gets credit

- The `contributor` is the main person credited; `co_contributors` lists others who worked on the same item.
- **Get consent first.** Check with anyone you name as a co-author or whose story you publish.
- Want to be listed by a display name instead of your GitHub login? Put it in `data/volunteers.json` (`display_name`).
- Want to be removed? Open an issue or contact the maintainers; removal requests are honored.

## How records enter the data

1. A contribution is registered through the [contribution form](../../../../issues/new?template=contribution.yml), either by the helper or by the requester.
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
