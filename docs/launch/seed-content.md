# Seed content for launch (create by hand on GitHub)

This file holds the **seed posts** to create manually on GitHub before the public launch: one pinned discussion, one pinned community issue, and a few example issues that show newcomers what a good post looks like. Everything here is a draft. Copy it into the GitHub UI, replace every `<PLACEHOLDER>`, and delete the "SAMPLE" banners from the example issues once you swap in a real project.

Related docs: [launch-plan.md](launch-plan.md) · [posts.md](posts.md) · [maintainer-handbook.md](../guides/maintainer-handbook.md)

## 0. Before you paste anything

- [ ] Replace `<REPO_URL>` with the real repository URL (e.g. `https://github.com/<owner>/opensourceaid`) and `<SITE_URL>` with the GitHub Pages URL.
- [ ] Replace `<OWNER>` in issue links.
- [ ] Labels exist: `help wanted`, `contribution`, `volunteer`, `community`. See `scripts/init_labels.sh`.
- [ ] Discussions are enabled (**Settings → Features → Discussions**) and the categories below are created.
- [ ] Placeholders like `YOUR_GITHUB_USERNAME` are gone from `data/meta.json` and the issue forms.
- [ ] Every "SAMPLE" issue is either replaced with a real project/contribution or closed after a week.

> **Honesty rule for seed content:** do not invent contribution records, stars, user counts, or partner organizations. The sample issues below are explicitly labelled as examples and use fictional projects (`example-org/ledger-notes`). Never copy a sample link into `data/contributions.json`.

---

## 1. Suggested Discussion categories

Create these under **Discussions → Categories**. GitHub categories have a fixed *format*; the table maps each suggested name to the closest one.

| Suggested category | GitHub format | Who can post | Purpose | Pin? |
| --- | --- | --- | --- | --- |
| **Announcements** | Announcements | Maintainers only | Releases, rule changes, monthly "new names on the wall" updates. Keeps signal high. | Yes (welcome post) |
| **Help / Requests** | Q&A | Everyone | Questions about a stuck project, scoping a request, or following up on a `help wanted` issue. Mark accepted answers. | No |
| **Show your contribution** | Show and tell | Everyone | Helpers share what they shipped, the evidence behind it, and anything they could not verify. Ask consent before naming a requester. | No |
| **Ideas** | Ideas | Everyone | Feature ideas for the hub itself (dashboard, badges, new forms, compute matching). Upvote to show demand. | No |
| **General** | General | Everyone | Introductions, small talk, "I'm looking for a project in X" posts. | No |
| **International lounge / 多语言角** | General | Everyone | Threads in languages other than English, translation requests, and offers to translate guides. Prefix titles with the language, e.g. `[日本語]`. | No |

**Optional later:** a **Polls** category for quick questions like "Which tier name is clearest?" Keep it closed at launch to avoid noise.

**Moderation note:** enable "Require approvals for new discussions" only if spam appears; otherwise leave open and rely on reports + the Code of Conduct.

---

## 2. Pinned Discussion — "Introduce yourself — what can you help with?"

- **Category:** General (cross-link it in Announcements if you want)
- **Pin:** Yes. Mark the first reply as the example/template so people see the shape.
- **Title:** `Introduce yourself — what can you help with? / 自我介绍：你愿意帮哪些忙？`

### Body (paste and adapt)

```markdown
Welcome to OpenSourceAid. 👋

This thread is the front door. Tell us who you are and what kind of help you enjoy — it takes one minute, and it makes it much easier for a project to find you.

**You do not need to be an expert.** Reproducing a bug on your OS, reviewing a 50-line PR, fixing a typo in a README, or translating a page are all real contributions here.

### Reply with this template (copy, paste, fill in)

```text
What I can help with: (bug fixes / review / testing & repro / docs / translation / compute / design / mentoring)
Languages I speak:
Timezone (optional):
One thing I'd enjoy helping with right now:
Public link (optional):
```

Example:

```text
What I can help with: testing & repro on Windows; English -> Japanese docs
Languages I speak: 日本語, English
Timezone: UTC+9
One thing I'd enjoy helping with right now: anything with a Windows-only bug
Public link (optional): https://github.com/your-login
```

### Where to go next

- **Need help with a project?** [Open a help request](<REPO_URL>/issues/new?template=project-help.yml)
- **Browse open requests:** [help wanted](<REPO_URL>/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
- **Want to be listed as a volunteer?** [Volunteer form](<REPO_URL>/issues/new?template=join-volunteer.yml) — or just reply here first.
- **Just shipped something?** [Register a contribution](<REPO_URL>/issues/new?template=contribution.yml)

Write in any language — replies in this thread are welcome in all 9 README languages and beyond. Please keep it public-safe: no passwords, keys, private logs, or company-confidential details.

Thanks for being here. The first name on the wall could be yours.
```

### 中文对照（关键段）

> 欢迎加入 OpenSourceAid。这里是认识大家的起点：用一分钟说说自己拿手或乐意做的事，有需要的项目就更容易锁定你。
>
> **不必是行家。** 在某种系统上重现问题、评审一段 50 行的 PR、纠正 README 里的笔误、翻译一页说明，都会被记作一份付出。
>
> 回复格式：擅长哪些事（改缺陷 / 代码评审 / 跑测试与重现 / 写文档 / 翻译 / 算力 / 设计 / 解答疑问）、掌握的语言、所在时区（可不填）、近期愿意接哪类活、公开主页（可不填）。
>
> 接下来：项目遇到难题就填写求助表单；想找事做可翻 `help wanted`；希望出现在志愿者名册上，就提交志愿者登记表；已经交出成果，记得去登记。用什么语言回复都行；切勿公开口令、密钥、私人日志或企业内部资料。

### Participation guidance (for maintainers)

- Reply to the first 20 introductions with a short personal welcome and **one concrete pointer** (a request that matches their skill, or an invitation to open one). Do not paste the same reply each time.
- Once a week, skim new introductions and tag relevant open requests in-thread: "This one needs exactly a Windows repro — would you take a look?"
- Ask people who only reply here to also submit the volunteer form if they want to appear on the dashboard; do not add anyone to `data/volunteers.json` without their consent.

---

## 3. Pinned Issue (`community` label) — "Project recommendations wanted: what open source tool deserves a hand?"

- **Label:** `community`
- **Pin:** Yes
- **Title:** `Project recommendations wanted: what open source tool deserves a hand? / 推荐：哪个开源项目值得帮一把？`

### Body

```markdown
Some small open source tools quietly hold up a lot of other work while their issue trackers fill up. This thread is for recommending them.

**Recommend a project if:**

- It is public and has a clear repository link.
- It is maintained or at least responsive — not abandoned-and-unreachable.
- You can say *what kind of help* it needs: a Windows reproduction, a test suite, docs, a translation, a careful review, or a small, clearly scoped compute job.
- You are not the only person who would benefit — others can chime in with "+1, I use this too".

**Reply format (copy, paste, fill in):**

```text
Project: https://github.com/owner/name
What it does (one line):
What kind of help it needs:
Why it matters to you (optional):
```

**What happens next:** a maintainer reads the thread, checks the repo is public and active, and (if the maintainer/author agrees) helps turn the top recommendations into `help wanted` requests using the [project help form](<REPO_URL>/issues/new?template=project-help.yml). Recommendations alone do not create a request — the project's maintainer should be on board before we send volunteers their way.

**Not the right place for:** your own project's specific bug (use the [help form](<REPO_URL>/issues/new?template=project-help.yml)), or anything private. One recommendation per comment, please. Re-posts are fine if the project changes status.

Suggestions in any language are welcome. 任何语言都欢迎。用中文或其他文字推荐都可以。
```

### 中文要点

> 欢迎提名那些“不显眼却撑起一片天”的小项目：附上公开仓库地址，用一句话概括它的用途，说明它缺哪种支援（重现故障、补测试、写说明、译制、评审，或一次小规模算力试验），并谈谈它对你为何重要。维护者会确认仓库公开、作者或维护者仍会回应，并在征得本人同意后，才把它变成 `help wanted` 求助帖。一条评论只放一个提名；若是某个具体缺陷需要处理，请改用求助表单。

---

## 4. Sample `help wanted` issue (SAMPLE — replace before publishing)

> **SAMPLE — 这是示例，发布时替换为真实项目。**
> The project `example-org/ledger-notes` is fictional. Replace the title, links, environment, and text with a real request from a real maintainer (or your own project). Keep the field structure — it mirrors `.github/ISSUE_TEMPLATE/project-help.yml`.
> Before posting, confirm the maintainer consents to volunteers showing up, and make sure the repo is public.

- **Label:** `help wanted`
- **Title:** `[Help] ledger-notes: CSV export crashes on Windows 11 — need a reproduction`

### Body

```markdown
> **SAMPLE — replace with a real project before publishing.**
> Fictional project: `example-org/ledger-notes`. This post demonstrates the fields and the level of detail that gets answered fastest.

### Project link / 项目链接

https://github.com/example-org/ledger-notes

### What is blocking you? / 遇到什么阻碍？

`ledger-notes export --format csv > out.csv` works on Linux and macOS, but on Windows 11 (PowerShell 7.4, Python 3.12) it fails with:

```text
Traceback (most recent call last):
  ...
UnicodeEncodeError: 'charmap' codec can't encode character '\u2014' in position 12
```

The README says CSV export is supported on all platforms. I can reproduce it on one Windows laptop but I don't know whether it is the console encoding, the file writing, or something in the CSV writer. Logs are attached in the linked comment (scrubbed of paths).

### Steps you have tried / 做过哪些尝试？

- Setting `PYTHONUTF8=1` — the crash goes away, but I'm not sure that's a real fix or just a workaround.
- Running from Git Bash instead of PowerShell — same error.
- Read #41 and #57; neither mentions Windows.
- Checked that the input file is valid UTF-8 — it is.

### The outcome you need / 期待怎样的支援？

1. Reproduce on Windows 10 or 11 and confirm it's not specific to my machine.
2. Tell me whether the fix belongs in the console handling or in the file writer (a short comment is enough).
3. If you want to send a PR: a regression test that writes a non-ASCII character on Windows would be ideal. I review PRs on weekends.

Honest scope: this is a small bug, one afternoon at most. If you only have 15 minutes, a confirmed reproduction with your OS/Python versions is already useful.

### Environment / 环境

- OS: Windows 11 Home (10.0.26300)
- Runtime: Python 3.12.4, PowerShell 7.4.1
- Package manager: uv 0.4.x
- Install: `uv pip install -e .` on a clean virtualenv

### Compute needs (optional) / 算力方面的需要（可选）

_None._

### Preferred language / 期望语言

English or 简体中文.

### Checklist / 确认

- [x] This issue is public-safe: no secrets, private logs, or confidential code.
- [x] I searched existing issues and did not find the same request.
```

### Variant B — translation request (short, also a SAMPLE)

If the project also needs docs translations, **open a separate issue** rather than bundling it here (one issue, one problem):

- **Title:** `[Help] ledger-notes: translate the README and quickstart into Japanese and Spanish`
- **Project link:** `https://github.com/example-org/ledger-notes`
- **What is blocking you?** The README and `docs/quickstart.md` are English-only; a few users have asked for Japanese and Spanish. The maintainer speaks neither and cannot review nuance.
- **Steps you have tried:** a machine translation draft; terminology in the CLI flags is inconsistent, so it needs a human pass.
- **The outcome you need:** a translation PR following the upstream [`CONTRIBUTING.md`], with a native speaker review if possible; or a reviewed translation posted as a gist if upstream prefers not to merge docs PRs.
- **Environment:** n/a (docs only).
- **Checklist:** public-safe, not duplicated.

**Maintainer note:** after a real request like this is posted, let it sit pinned for a few days; once it is resolved, close it and (with the helper's consent) point to the contribution record. Do not fabricate a "resolved" story for the launch.

---

## 5. Sample `contribution` issue (SAMPLE — replace or close later)

> **SAMPLE — 这是示例。** Demonstrates the [contribution form](<REPO_URL>/issues/new?template=contribution.yml) fields for a helper who already shipped something. The PR link is fictional. In practice, a real contribution issue should link to a real public PR/commit/review; after it is verified and added to `data/contributions.json`, close this issue with a link to the ledger entry. Keep one sample open for a week at most.

- **Label:** `contribution`
- **Title:** `[Contribution] ledger-notes: Windows CSV export fix (PR #128) + quickstart translation review`

### Body

```markdown
> **SAMPLE — replace with real links before the launch, or close after newcomers have seen the format.**
> Fictional project: `example-org/ledger-notes`.

### Contribution list / 成果清单

| Upstream link | Status | Summary |
| --- | --- | --- |
| https://github.com/example-org/ledger-notes/pull/128 | merged | Fix `UnicodeEncodeError` in CSV export on Windows by writing UTF-8 explicitly; adds a regression test |
| https://github.com/example-org/ledger-notes/issues/131#issuecomment-000000000 | delivered (review) | Reviewed the Japanese quickstart translation, checked CLI flag names and 6 command examples |

### Credit as / 署名

@example-helper (main), @example-reviewer (co-author on PR #128, agreed in the PR thread)

### Preferred language / 期望语言

English

### Checklist / 确认

- [x] Every link is public and I have the right to share it.
- [x] I asked any co-authors before naming them.
- [x] No secrets, private data, or confidential code are included.
```

**What the maintainer does with this (for training new maintainers):**

1. Open each link; confirm the PR is really merged and the co-author consent is visible.
2. Check the text for secrets or private data.
3. `python scripts/add_contribution.py --contributor example-helper --co-contributors example-reviewer --kind pr --repo example-org/ledger-notes --url https://github.com/example-org/ledger-notes/pull/128 --status merged --summary "..." --date 2026-12-30`
4. Add the review as a separate `review` record (`status: delivered`) — non-PR work does not inflate PR counts.
5. Comment "verified, added in #<PR number>" and close.

---

## 6. Sample `volunteer` issue (SAMPLE — replace or close later)

> **SAMPLE — 这是示例。** Shows the [volunteer form](<REPO_URL>/issues/new?template=join-volunteer.yml). A maintainer adds the entry to `data/volunteers.json` only with the author's consent and after removing anything private (e.g. email addresses, phone numbers).

- **Label:** `volunteer`
- **Title:** `[Volunteer] Windows tester + English/日本語 docs & translation`

### Body

```markdown
> **SAMPLE — replace with a real sign-up or close after the first week.**

### GitHub login / GitHub 用户名

example-volunteer

### Display name (optional) / 展示昵称（可选）

Rin (example)

### What can you help with? / 你擅长帮哪些忙？

- [x] Testing / reproduction / 测试、复现
- [x] Documentation / 文档
- [x] Translation / 翻译
- [ ] Bug fixes / 修 bug
- [ ] Code review / 代码审查
- [ ] Spare compute / 算力支持
- [ ] Design / UI / 设计
- [ ] Mentoring / scoping / 答疑、把关范围

### Short intro / 自我介绍

I test desktop apps on Windows 10/11 and write developer docs. I'm most useful for "works on Linux, breaks on Windows" bugs and for English → Japanese docs. I can give 1–2 hours a week.

### Timezone / 时区

UTC+9

### Public links (optional) / 公开地址（可选）

https://github.com/example-volunteer

### Checklist / 确认

- [x] I agree to be listed publicly in data/volunteers.json and on the dashboard
- [x] No secrets or private contact details are included
```

**Maintainer note:** after adding to `data/volunteers.json`, run `python scripts/build.py`, open a PR with the regenerated files, and reply with the dashboard link. Keep the issue open until the entry appears, then close it.

---

## 7. Release `v0.1.0` — release notes draft

- **Tag:** `v0.1.0`
- **Title:** `v0.1.0 — Lend a hand, or a GPU, to open source projects that need it`
- **Target:** `main`
- **Pre-release:** No (this is the public starting point; say clearly that it is an early v0.1, not a mature platform).

### Body

```markdown
**OpenSourceAid v0.1.0 — the starting line.**

OpenSourceAid is a global volunteer mutual-aid hub for open source. Some projects are not dead — they are stuck: an open issue with no conclusion, a CI failure on one platform, a setup guide that ends too early. Plenty of developers, meanwhile, have an hour, a skill, or an idle machine. This repository is where the two sides find each other, and where every contribution is verified against a public link and recorded openly.

This is the first public release. The ledger starts empty on purpose — there are no invented numbers, and the first verified record will be worth more than any launch-day count.

### What's in v0.1.0

- **Four issue forms** (accept any language):
  - [Project help request](<REPO_URL>/issues/new?template=project-help.yml) → label `help wanted`
  - [Contribution registration](<REPO_URL>/issues/new?template=contribution.yml) → label `contribution`
  - [Volunteer sign-up](<REPO_URL>/issues/new?template=join-volunteer.yml) → label `volunteer`
  - [Community thread](<REPO_URL>/issues/new?template=community.yml) → label `community`
- **Data-driven generated pages** — `data/contributions.json` and `data/volunteers.json` are the source of truth. `scripts/build.py` regenerates the README stats block, [CONTRIBUTIONS.md](<REPO_URL>/blob/main/CONTRIBUTIONS.md), [HALL_OF_FAME.md](<REPO_URL>/blob/main/HALL_OF_FAME.md), badge JSON, and the dashboard data. CI fails if generated files are out of date.
- **Live dashboard** — [<SITE_URL>](<SITE_URL>) (GitHub Pages), static, with a 9-language UI. Open `help wanted` issues are synced automatically by a GitHub Actions workflow.
- **Honest counting** — merged, manually accepted, open, and closed-unaccepted PRs each have their own status; the accepted total sums merged and manually accepted PRs. Every entry is keyed by upstream repository and PR number; co-authors get credit, while the PR counts once globally. See [contribution-rules.md](<REPO_URL>/blob/main/docs/guides/contribution-rules.md).
- **Hall of Fame tiers** — Core Hand (10+ accepted PRs), Skilled Hand (3+), Rising Hand (1+), Newcomer (any verified review/repro/docs/test/translation), Registered volunteer.
- **9 README languages** — English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский. Translations count as contributions.
- **Automation** — validation of data schemas and links, Pages deployment, request syncing, a 45-day stale nudge, and a welcome workflow for first-time posters.
- **MIT licensed** — fork it, translate it, or run your own instance for your community.

### How to use it (three paths)

1. **Your project is stuck** → [open a help request](<REPO_URL>/issues/new?template=project-help.yml). Include the public repo link, the blocker, the steps you already tried, and the result you want.
2. **You have an hour** → [browse help wanted](<REPO_URL>/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22), claim a piece in the thread, and post what you found back there.
3. **You already shipped something** → [register the contribution](<REPO_URL>/issues/new?template=contribution.yml) with a public link.

### Known limitations (v0.1.0)

- **Records are verified by humans.** A maintainer opens each public link and confirms status; this does not scale yet and may lag during bursts.
- **Compute matching is a roadmap item, not open.** Requests may describe compute needs, but there is no pool of machines yet.
- **The ledger is empty at release.** First contributions are needed to prove the loop.
- **Translations are community-driven.** 9 READMEs exist; some guides are English-first and need translation help.
- **The dashboard is a static page** rebuilt on workflow runs — not real-time.
- **No guarantees.** This is volunteer mutual aid: there is no delivery commitment, and nobody is on a clock.

### What we need from you

- A real stuck project (or your own) for the first help request.
- One hour to reproduce, review, translate, or fix — [introduce yourself](<REPO_URL>/discussions>) in the pinned thread.
- Translations and wording fixes for the guides.
- Feedback on what makes a request easy to say "yes" to, and what keeps the numbers honest.

### Thanks

Thanks to everyone who showed up during the build-out. The Hall of Fame is empty today; the first name on the wall could be yours.

**Links:** [Repository](<REPO_URL>) · [Dashboard](<SITE_URL>) · [Contribution rules](<REPO_URL>/blob/main/docs/guides/contribution-rules.md) · [Code of Conduct](<REPO_URL>/blob/main/CODE_OF_CONDUCT.md) · [Security](<REPO_URL>/blob/main/SECURITY.md)
```

### 中文摘要（可贴在 Release 正文末尾，或单独用于中文社区）

> **OpenSourceAid v0.1.0 正式露面。** 这是一个面向世界各地的开源志愿互助社区：遇到障碍的项目可发起求助（改代码、跑测试、补说明、译制、评审，或安排一次小规模算力试验），手头有空的开发者可以来帮一把。每项成果都要凭公开网址登记，经维护者查验后写入 `data/contributions.json`，再由程序产出总账、荣誉榜、徽章与在线看板（GitHub Pages），CI 会核对生成物与数据是否一致。合并成功、维护者认可、仍在处理、关闭且未采纳分别计数，同一个 PR 只算一条。README 准备了 9 种语言，Issue 表单不限语种。
>
> 眼下版本是 v0.1.0，总账刻意保持空白起步——绝不编造任何数字。尚待补足的方面：条目靠人工查验、算力撮合还没开放、看板目前是静态页、多语种依赖社区贡献。欢迎抛出第一个真实求助，或者争取成为荣誉榜上的首位名字。

---

## 8. Seeding order and housekeeping

1. Create the Discussion categories (§1), then post and pin the welcome discussion (§2).
2. Post and pin the community recommendation issue (§3).
3. Post the sample `help wanted` issue (§4) and the sample `contribution` / `volunteer` issues (§5–§6), **keeping the SAMPLE banners**. Replace §4 with a real request as soon as one exists.
4. Publish the `v0.1.0` release (§7).
5. Within 48 hours, reply to every comment; convert real recommendations into help requests.
6. After one week: replace or close the sample issues. Never leave a fictional link open longer than needed, and never let a sample link reach `data/`.

### Suggested labels for the seed posts

| Post | Label | Pin |
| --- | --- | --- |
| Introduce yourself discussion | — (pinned in General) | Yes |
| Project recommendations | `community` | Yes |
| Sample help request | `help wanted` (+ `pending review` is not needed) | No |
| Sample contribution | `contribution` | No |
| Sample volunteer | `volunteer` | No |

### If someone asks "is the sample real?"

Answer plainly: "No — it's a labelled example so people can see the format. We don't record anything that isn't a real public link, which is why the ledger is empty until the first real contribution lands." Then invite them to open the first real one.
