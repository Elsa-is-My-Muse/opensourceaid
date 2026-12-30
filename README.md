<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Lend a hand, or a GPU, to open source projects that need it" width="100%">
</p>

# OpenSourceAid

**Lend a hand — or a GPU — to open source projects that need it.**

OpenSourceAid is a volunteer mutual-aid hub for open source. Plenty of repositories carry a backlog nobody has had bandwidth for: an issue that has gone unanswered, a test suite that only fails on one platform, or setup notes that were never finished. Others have a clear experiment in mind and no hardware to run it on. On the other side are developers with some time, a useful skill, or hardware sitting idle.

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

You don't have to hand over hardware, share credentials, or commit to a schedule to take part. Even a short, clear reproduction of a bug counts.

---

## How it works

### If your project is stuck

1. **Open a request** with the [project help form](../../issues/new?template=project-help.yml). Share the public repository (or a minimal reproduction), explain the blocker, list the steps you have already tried, and say what result you are hoping for.
2. **Talk to the helpers** in the issue thread. Answer questions, share what you have, keep the scope small.
3. **Close the loop.** When something is fixed or reviewed, say what landed and link the commit or PR. Your helper registers it, or you can do it yourself.

If a request needs compute, spell out **the job to run, a rough resource estimate (hours, GPU memory, model size), and the test that proves it worked**. No public project yet? Use [community](../../issues/new?template=community.yml) to shape the idea first.

### If you want to help

1. **Pick a request** from the [help wanted list](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — or any public project you already know.
2. **Claim the piece you want** by posting a short note in the thread about what you will handle, so nobody else picks up the same work.
3. **Deliver in the open.** Reproduce the problem, explain the error, review a PR, improve the README, add a test, or send a fix to the upstream project under its own rules. Post the result back in the thread with **what changed, the evidence you gathered, and anything you could not test**.

### What counts as a contribution

| Contribution | Examples |
| --- | --- |
| Pull request | Bug fix, feature, refactor, dependency or security fix |
| Patch | A fix delivered through an issue when the upstream does not take PRs |
| Code review | Walkthrough of a release, PR, or design with concrete findings |
| Reproduction / verification | Reproduce a bug on your platform, verify a fix on a device you own |
| Documentation | README, tutorials, troubleshooting guides, translations |
| Tests | Regression tests, CI fixes, cross-platform checks |
| Compute | Run a small, clearly scoped job on your spare hardware and publish the results |

---

## Verified contributions

<!-- STATS:START -->
**No verified contributions yet — the first name on the wall could be yours.** Bring a bug fix, a test, a review, a translation, or a spare GPU.

*Auto-generated from `data/*.json` — as of **2026-12-30**. Do not edit by hand; run `python scripts/build.py`.*

[Full contribution ledger](CONTRIBUTIONS.md) · [Hall of Fame](HALL_OF_FAME.md) · [Live dashboard](https://elsa-is-my-muse.github.io/opensourceaid/)
<!-- STATS:END -->

The [contribution ledger](CONTRIBUTIONS.md), [Hall of Fame](HALL_OF_FAME.md), and [live dashboard](docs/index.html) are generated from [`data/contributions.json`](data/contributions.json) and [`data/volunteers.json`](data/volunteers.json). Nothing is counted from a claim alone: every record links to a public upstream PR, issue, or commit.

### How counting works

- **Merged** — the upstream repository itself shows the pull request merged.
- **Accepted manually** — the change landed another way: a maintainer confirms it, or the commit exists upstream.
- **Open** — still awaiting checks, review, or revisions on the upstream side.
- **Closed, not accepted** — closed with no sign of adoption; we revise the entry if evidence shows up later.
- **Accepted total** = merged + accepted manually. Green CI, an approving review, and a real merge are three separate facts and are checked one by one.
- Each entry is keyed by upstream repository and pull request number. Co-authors are credited on every record they share; a PR is counted once globally.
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
- **Volunteer help, not a contract.** Nobody here is on the clock; requests are answered when a volunteer has time, and no delivery is guaranteed. Scope requests small and be kind about time.
- **Be a decent human.** Read the [Code of Conduct](CODE_OF_CONDUCT.md).
- This hub records contributions and helps people meet. Project code lives in each upstream repository and follows its rules and license.

---

## Roadmap

- **Student compute pilot** — an experiment in pairing student-led projects with volunteers who have idle hardware or can help shrink a workload's resource needs. This is not live yet; tell us what you are building in [community](../../issues/new?template=community.yml).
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
