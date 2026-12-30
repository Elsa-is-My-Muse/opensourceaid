<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Lend a hand, or a GPU, to open source projects that need it" width="100%">
</p>

# OpenSourceAid

**Lend a hand — or a GPU — to open source projects that need it.**

OpenSourceAid is a volunteer mutual-aid hub for open source. Some projects sit for years with a bug nobody has time to chase, a test suite nobody can run, or docs nobody has written down. Some students and maintainers have a clear experiment to run but no spare compute. On the other side, developers have an hour, a skill, or an idle machine.

This repository is where the two sides find each other — and where every contribution is recorded, verified, and celebrated.

[![Validate data](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![Languages](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#languages)

**Read in your language:**
[English](README.md) ·
[简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) ·
[한국어](README.ko.md) ·
[Español](README.es.md) ·
[Deutsch](README.de.md) ·
[Français](README.fr.md) ·
[Português (BR)](README.pt-BR.md) ·
[Русский](README.ru.md)

---

## Pick your path

| I am here to… | Start here |
| --- | --- |
| **Get help** for a project that is stuck | [Open a project request](../../issues/new?template=project-help.yml) |
| **Lend a hand** — code, review, tests, docs, translation | [Browse open requests](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **Register a contribution** you already shipped | [Submit a contribution record](../../issues/new?template=contribution.yml) |
| **Sign up as a volunteer** so people can find you | [Join the volunteer list](../../issues/new?template=join-volunteer.yml) |
| **Share a project, experience, or find a partner** | [Start a community thread](../../issues/new?template=community.yml) |

No account, credit card, or long-term commitment required to help. Ten minutes of reproducing a bug is a real contribution.

---

## How it works

### If your project is stuck

1. **Open a request** with the [project help form](../../issues/new?template=project-help.yml). Link the public repository (or a minimal reproduction), describe exactly where you are stuck, what you already tried, and what a good outcome looks like.
2. **Talk to the helpers** in the issue thread. Answer questions, share what you have, keep the scope small.
3. **Close the loop.** When something is fixed or reviewed, say what landed and link the commit or PR. Your helper registers it, or you can do it yourself.

Requests that ask for compute should state **the task, expected usage, and what counts as a successful run**. Requests without a public project are fine too — use [community](../../issues/new?template=community.yml) to scope one first.

### If you want to help

1. **Pick a request** from the [help wanted list](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — or any public project you already know.
2. **Say “I'll take a look”** in the thread and name what you plan to look at, so two people do not duplicate work.
3. **Deliver in the open.** Reproduce the problem, explain the error, review a PR, improve the README, add a test, or send a fix to the upstream project under its own rules. Post the result back in the thread with **what changed, how you verified it, and what is still unverified**.

### What counts as a contribution

| Contribution | Examples |
| --- | --- |
| Pull request | Bug fix, feature, refactor, dependency or security fix |
| Patch | A fix delivered through an issue when the upstream does not take PRs |
| Code review | Walkthrough of a release, PR, or design with concrete findings |
| Reproduction / verification | Reproduce a bug on your platform, verify a fix on a device you own |
| Documentation | README, tutorials, troubleshooting guides, translations |
| Tests | Regression tests, CI fixes, cross-platform checks |
| Compute | Run a bounded experiment on your spare hardware and publish the results |

---

## Verified contributions

<!-- STATS:START -->
**No verified contributions yet — the first name on the wall could be yours.** Bring a bug fix, a test, a review, a translation, or a spare GPU.

*Auto-generated from `data/*.json` — as of **2026-12-30**. Do not edit by hand; run `python scripts/build.py`.*

[Full contribution ledger](CONTRIBUTIONS.md) · [Hall of Fame](HALL_OF_FAME.md) · [Live dashboard](docs/index.html)
<!-- STATS:END -->

The [contribution ledger](CONTRIBUTIONS.md), [Hall of Fame](HALL_OF_FAME.md), and [live dashboard](docs/index.html) are generated from [`data/contributions.json`](data/contributions.json) and [`data/volunteers.json`](data/volunteers.json). Nothing is counted from a claim alone: every record links to a public upstream PR, issue, or commit.

### How counting works

- **Merged** — GitHub shows the upstream PR is merged.
- **Accepted manually** — the PR was not merged directly, but there is a maintainer confirmation or a traceable upstream commit.
- **Open** — the upstream PR is still open.
- **Closed, not accepted** — the PR was closed without evidence of adoption.
- **Accepted = Merged + Accepted manually.** A passing test, an approval, and an actual merge are verified separately.
- Records are de-duplicated by upstream repository and PR number. Co-authors are credited on every record they share; each PR counts once site-wide.
- Read the full [counting rules](CONTRIBUTING.md#how-records-are-verified) and the [maintainer handbook](docs/guides/maintainer-handbook.md).

---

## Recognition: the Hall of Fame

Everyone with a verified contribution gets a place on the [Hall of Fame](HALL_OF_FAME.md), with tiers that grow with accepted work:

| Tier | What it takes |
| --- | --- |
| **Core Hand** | 10+ accepted upstream PRs |
| **Skilled Hand** | 3+ accepted upstream PRs |
| **Rising Hand** | 1+ accepted upstream PR |
| **Newcomer** | A verified review, repro, docs, test, or translation |
| **Registered volunteer** | Signed up to help; first contribution on its way |

Recognition is for people who show up, not for follower counts. A careful review or a clean reproduction is treated as first-class work.

---

## Languages

This hub is built for a worldwide community:

- READMEs: English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- Issue forms accept any language — write in the language you are most comfortable with.
- Translations of guides and the README are welcome and count as contributions. See the [translation guide](docs/guides/translations.md).

---

## Safety and ground rules

- **Public links only.** Never post API keys, passwords, private chat logs, or company-confidential code. See [SECURITY.md](SECURITY.md).
- **Consent first.** Before naming someone as a co-author or publishing their story, ask them.
- **Volunteer help, not a contract.** Nobody promises a deadline or a fix. Scope requests small and be kind about time.
- **Be a decent human.** Read the [Code of Conduct](CODE_OF_CONDUCT.md).
- This hub records contributions and helps people meet. Project code lives in each upstream repository and follows its rules and license.

---

## Roadmap

- **Compute for students** — match student-led projects with volunteers who can run a bounded experiment or help make the design cheaper to run. Not open yet; tell us what you are building in [community](../../issues/new?template=community.yml).
- **Auto-generated open request board** — the [dashboard](docs/index.html) syncs open `help wanted` issues automatically.
- **Volunteer profiles** — a self-maintained profile page in [`profiles/`](profiles/) with skills, timezone, and current interests.
- **More languages** — community translations with credit on the wall.

---

## Support the hub

- **Star this repository** if you want more stuck open source projects to find a helping hand — stars are how new maintainers discover the hub.
- **Share it** with one project or one person who could use it. A post in your language helps more than you think.
- **Bring one contribution** — the first record on the ledger makes the idea real.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>Ask for help</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>Lend a hand</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>Register a contribution</b></a>
</p>
