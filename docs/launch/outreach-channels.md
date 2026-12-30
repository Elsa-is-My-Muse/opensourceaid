# Outreach channels — a verified, prioritized launch list

**Research snapshot:** 2026-12-30. Community rules change often — several platforms changed theirs in 2025–2026. This file is a starting map, not a contract: re-read the live rules page before every post, and never argue with a moderator about a rule you did not read.

**Companion files:** `launch-plan.md` (pre-flight checklist and day sequence), `posts.md` (ready-to-adapt copy in 9 languages), `positioning.md` (answers to hard questions). Where the channel notes in `launch-plan.md` conflict with this file, **this file reflects the newer rules** (HN new-account restriction, r/opensource's October 2026 rules, r/selfhosted's Friday megathread, V2EX invite/cooldown).

**Confidence tags used in the tables:**

- **[O] Official** — read on the platform's own rules/help page (or a moderator's own announcement) at the time of research.
- **[R] Reported** — from press coverage, mirrors, or third-party rule trackers because the platform blocks automated access (Reddit, some Chinese sites). Re-check in a browser before posting.
- **[M] Manual** — the link or rule is not fully verified. Confirm before use; do not assume it is allowed.

**Priority:**

- **P0** — launch-critical, best fit. Do in Weeks 1–2.
- **P1** — strong fit. Do in Weeks 2–4, or as soon as the prerequisite (account age, native-language writer, first real story) is met.
- **P2** — later, low fit, gated, or optional.
- **Blocked / not a fit** — do not spend time here now.

## P0 at a glance

| Priority | Channel | Why it is P0 | Gate before posting |
| --- | --- | --- | --- |
| P0 | **GitHub surfaces** — topics, Releases, Discussions, issue forms, Pages dashboard | Owned, zero platform risk, and it is where every other channel lands | None |
| P0 | **Hacker News — Show HN** | The highest-leverage external channel for a technical, honest-feedback launch | HN account must have real participation history (new accounts are restricted since March 2026) |
| P0 | **r/coolgithubprojects** | Purpose-built for sharing GitHub repos; low friction | GitHub-hosted project; follow the sub's title format |
| P0 | **r/SideProject** | Large, explicitly self-promo-friendly maker community | Real working product; disclose; no vote manipulation |
| P0 | **Dev.to** (long-form `#showdev` article) | Durable, searchable article; the "why we built it" piece every other post can link to | Substantial original article; canonical URL if cross-posted |
| P0 | **V2EX — 分享创造** | The best single Chinese-language developer channel for a new open-source project | Aged V2EX account (invite-only registration; new accounts report a ~30-day wait for this node) |

> **中文备注：** P0 是先做这六个；但 HN 和 V2EX 都有账号门槛，账号不够老就先做 GitHub / Reddit / Dev.to，把 HN 和 V2EX 放到第 3–4 周，不要硬闯。

---

## 0. Read this first: six gates that change the plan

| Gate | What the rule says | What it means for OpenSourceAid |
| --- | --- | --- |
| **HN Show HN** | Since March 2026 HN restricts Show HN for "new" accounts until they have taken part in the community; no karma or age threshold is published. [O/R] | If the HN account has no genuine comment history, **do not plan Show HN for launch day**. Spend 3–6 weeks commenting on stories you actually care about, then post. |
| **r/opensource** | Oct 24, 2026 moderator announcement: no projects that use AI, are made by AI, or are intended for AI; project must be ≥1 year old and actively maintained, have "subjectively 3+" contributors, an existing user community, an OSI-approved license, and not be a common school/capstone project; the poster's account must be ≥1 year old with significant Reddit history; **no posts recruiting maintainers or contributors**; English only; registered nonprofits can request pre-approval. [R: press and mirrors; verify live] | OpenSourceAid fails several criteria at launch (new, small team, openly asks for helpers). **Do not post in r/opensource at launch.** Revisit after a year and 3+ contributors, or if it becomes a registered nonprofit. |
| **Lobsters** | Invite-only; "new" users are their first 70 days and may not submit self-promo; self-promo must be less than a quarter of your stories and comments in the last year; narrow computing topics. [O] | Only usable if a maintainer or contributor already has an aged invite account. Otherwise P2/blocked. |
| **V2EX** | Invitation-only registration since 2024; new accounts report a ~30-day wait before posting in 分享创造 (`/go/create`). [R] | Only post if a maintainer has an aged account. Otherwise use 知乎/掘金 and let a real user share it. |
| **Habr / 少数派** | Habr: first article is moderated in the Sandbox; AI-generated text is banned; advertising and self-promotion are restricted. [R/O] 少数派: real-name account; first 3 articles reviewed (reported); interest disclosure required for promotional content. [O/R] | Budget review time, write in your own words, and disclose your role. Do not machine-translate the launch post. |
| **Reddit account gates** | Several subs use AutoModerator age/karma gates (r/learnprogramming and r/developersIndia are reported around 100 combined karma and 30 days; other subs vary). [R] | A brand-new account that only posts a link will be removed. Build a non-promotional history first, or have an established contributor post with disclosure. |

---

## 1. English-language channels

### 1.1 Hacker News — Show HN (P0, conditional)

- **Links:** rules https://news.ycombinator.com/showhn.html · general guidelines https://news.ycombinator.com/newsguidelines.html · submit https://news.ycombinator.com/submit · Show feed https://news.ycombinator.com/show
- **Audience:** engineers, founders, maintainers, and professional critics; high signal, low tolerance for marketing.
- **Best format:** `Show HN: OpenSourceAid – volunteer mutual aid for stuck open source projects` (76 characters including the prefix; the limit is 80). Link the live dashboard or the repo, and put the explanation in the first comment.
- **Priority:** P0 — the best external channel for honest technical feedback and for reaching maintainers who have never heard of the project.

**The rules (official; verify on showhn.html before posting):**

- Show HN is for something **you made that people can try out now**. You must be around to discuss it.
- On topic: runnable software, hardware you can hold, a book with a sample chapter. **Off topic:** blog posts, newsletters, sign-up pages, landing pages, fundraisers, "lists", and minor version updates. Reposts are allowed only for a major overhaul, linking the earlier Show HN and explaining what changed (roughly once or twice a year at most).
- Title: ≤80 characters, starts with `Show HN:`, no ALL CAPS, no exclamation points, no hype adjectives ("best", "revolutionary"), no editorializing. Moderators rewrite sensational titles.
- **Never ask for upvotes or comments** — not on HN, not on X, not in a group chat. No booster comments from friends or users; HN detects voting rings, same-network votes, and multi-account voting, and can kill submissions or shadow-ban accounts.
- Write the title, body and comment **by hand**. HN's guidelines and 2026 moderator guidance ban LLM-generated and LLM-edited text; the community is sensitive to it.
- Use a personal account, not a brand handle; put an email in your profile so moderators can reach you.
- Check for duplicates first: `site:news.ycombinator.com opensourceaid`.
- The page you link must not have a login wall, paywall, or popup. Browsing the ledger and dashboard must work without a GitHub account; opening an issue does require one — say so plainly in the first comment and do not force a signup just to look.

**New-account restriction (since March 2026):** Show HN is temporarily restricted for NEW accounts "until they have taken part in the community" — the notice is at https://news.ycombinator.com/showlim and was still described as in force in late 2026. HN does not publish karma or age numbers; guides quoting "50 karma" or "14 days" are folklore. **Plan around it:** if the account is new, start participating now and schedule Show HN for Weeks 3–4 or later. Do not try to work around it with an alt account, a friend's account, or by dropping the `Show HN:` prefix to dodge the filter; moderators can invite a strong post into the second-chance pool if you email `hn@ycombinator.com` with the item link.

**Best time (heuristic, not a guarantee):**

- Consensus for reach: **Tuesday–Thursday, roughly 13:00–17:00 UTC** (US morning plus European afternoon).
- A 12-month model of ~52k stories (a 2026 replication of earlier studies) put **Monday 19:00 UTC** first for front-page probability and **14:00–22:00 UTC** for reach; earlier studies pointed at Tuesday 15:00–17:00 UTC and Sunday 20:00 UTC.
- A November 2025 arXiv study of 138 HN-to-GitHub launches found **12:00–17:00 UTC** the best window; weekends were not statistically different.
- More important than the hour: being free to answer comments for **2–3 hours after posting**. Do not post right before a meeting.
- Practical additions from third-party guides: don't edit the title twice (a second edit can reset the timestamp); if the post does not appear on `/newest`, email `hn@ycombinator.com` rather than reposting.

**First comment outline (write it yourself):**

1. What it is in one sentence: "A repo plus a generated static site that matches stuck open source projects with people who have an hour, a skill, or an idle machine."
2. Why you built it: a small concrete story (a bug nobody could reproduce, docs that stop at "getting started").
3. How it works technically: JSON is the source of truth, `scripts/build.py` generates the ledger and Hall of Fame, CI fails if generated files drift, open help-wanted issues sync to the Pages dashboard.
4. What is honest about the current state: v0.1, ledger starts at zero, compute matching is not open yet, verification is manual.
5. What feedback you want: what would make a request easy to say yes to; what rules keep the numbers honest.
6. Links: repo, Pages dashboard, `data/contributions.json`, `scripts/build.py`. Do not say "please star".

**If it goes well:** stay in the thread all day; answer critical technical questions directly; ship one or two fixes the thread surfaces and say what changed. **If it does not:** do not repost with a new title; wait months and let the work speak. A Show HN is a one-shot (or once-a-year) event.

> **中文备注：** HN 2026 年 3 月起限制新账号发 Show HN；先花 3–6 周参与讨论，不要发布当天硬上，更不要找朋友点票。最佳时段一般是周二至周四 13:00–17:00 UTC（美东上午 + 欧洲下午），但更重要的是发完能守 2–3 小时评论区。

### 1.2 Reddit

Reddit blocks automated access, so every rule below is **[R]** unless marked otherwise: read the sub's live rules and sidebar before posting. Reddit sitewide anti-spam rules always apply: no vote manipulation, no alt accounts, no drive-by link posting, and most subs apply a rough 9:1 (non-promotional : promotional) heuristic.

| Subreddit | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **r/coolgithubprojects** | https://www.reddit.com/r/coolgithubprojects/ | Developers who browse GitHub for interesting projects (~140k members, reported) | Link post to the GitHub repo; tag-style title + name + one-liner, e.g. `[Project] OpenSourceAid — volunteer mutual aid for stuck open-source projects` | Purpose-built for sharing GitHub projects; self-promo allowed any day. GitHub-hosted only. Reposts only with new features and after ~6 months. Language flair is applied automatically. Trackers report no formal sidebar rule list, so Reddit sitewide spam rules still apply. Disclose and reply to comments. | **P0** |
| **r/SideProject** | https://www.reddit.com/r/SideProject/ | Indie makers and hobbyist builders (~850k members, reported) | Text post with link/screenshots: what it is, why, stack, what feedback you want | Self-promo allowed any day (the "Showoff Saturday" rule belongs to r/webdev, not here). Real, working product; no waitlist or email-gate links; no pure marketing copy; no vote manipulation or alt accounts; don't cross-post the same promotion to many subs in one day. Note: `r/sideprojects` is a separate, stricter sub with flair and tech-stack requirements — don't confuse them. | **P0** |
| **r/developersIndia** | https://www.reddit.com/r/developersIndia/ | Indian developers (large; check current size) | Project showcase post with the **"I Made This"** flair and a GitHub or live link | Rule 14: no general self-promotion, but project showcases are the sanctioned exception; one post per project (it counts as the public launch; reposting is treated as spam). Rule 2: flair required. Rule 13: jobs/freelance go to megathreads. Reported AutoMod gate ~100 karma and ~30 days. No weekly showcase thread. | **P1** |
| **r/brdev** | https://www.reddit.com/r/brdev/ | Brazilian developers (Portuguese) | Text showcase in PT-BR: story, technical details, GitHub link | Rule on "Auto-promoção / Spam": personal projects that are open source (or have no fundraising) may be promoted; commercial projects are tolerated only with clear collective interest and not recurrently; disguised ads are banned; links to Discord/WhatsApp/Telegram communities are generally not allowed. | **P1** |
| **r/opensource** | https://www.reddit.com/r/opensource/ | Open-source developers and maintainers (~400k members, reported) | Do not post at launch | October 24, 2026 rules: AI ban; project ≥1 year old and actively maintained; 3+ contributors; existing community; OSI license; not a school/capstone project; poster account ≥1 year with significant Reddit history; no recruiting maintainers/contributors; English only. Mods say exception requests after removal get a permanent ban. Nonprofits can request pre-approval. | **P2 / blocked** |
| **r/selfhosted** | https://www.reddit.com/r/selfhosted/ | Self-hosting enthusiasts | Weekly **New Project Friday** megathread only | Projects younger than 3 months may only be posted in the Friday megathread (a new megathread each Friday; the bot asks how AI is involved). Standalone posts require a production-ready, documented project ≥3 months old that is genuinely self-hostable. OpenSourceAid is a GitHub-based hub, not self-hosted software — **not a fit** unless a self-hostable app ships. | **P2 / not a fit** |
| **r/learnprogramming** | https://www.reddit.com/r/learnprogramming/ | Learners (~4.4M members) | Genuine question or code-review request, text-only | Rule 2: no spam or tasteless self-promotion; **self-promotion from first-time posters without prior participation is explicitly forbidden**. Rule 6: no app/website showcases or review requests. Text posts only. Ask the mods first if unsure. Not a launch channel. | **P2 / not a fit** |
| **r/programming** | https://www.reddit.com/r/programming/ | General programmers (~7M members) | Technical write-up only | Rule 5 bans product promotion and "I made this" demo posts; a bare GitHub link or feature list is removed. LLM-written content, newsletters, and listicles are also banned. The place for "how we built it" only. | **Blocked** |
| **r/programacion** | https://www.reddit.com/r/programacion/ | Spanish-speaking developers | Text post: candid question or story (100–400 words) | Rules do not clearly address self-promotion [M]; AutoMod reportedly requires some karma and account age; strong anti-AI sentiment. Top posts are text discussions, not launches. If you post at all, use a Spanish story and ask for feedback, not stars. | **P2** |
| **r/programmation** | https://www.reddit.com/r/programmation/ | Francophone developers | French technical post with GitHub link | Reported to tolerate relevant, non-spammy open-source shares; strict ban on any crypto mention (permanent ban). Rules not independently verified [M]. Post in French, disclose, and read the live rules first. | **P2** |
| **r/de_EDV** | https://www.reddit.com/r/de_EDV/ | German-speaking IT admins and developers | German "I built X, here is why" text post with repo link | Broad admin/hardware/career sub; OSS project presentations have been received well. Rules are not specific to promotion [M]; disclose and avoid marketing tone. | **P2** |
| **r/TrueOpenSource** | https://www.reddit.com/r/TrueOpenSource/ | Users who disagreed with the r/opensource AI ban | Unknown | Created after the r/opensource rules change; rules and size still need verification [M]. OpenSourceAid is not an AI project, so this is a closer fit than r/opensource, but do not assume it is a free-for-all. | **P2** |

**Reddit playbook**

- Build a real, non-promotional comment history in a sub before posting there. A first post that is a link from a new account is the most common removal reason.
- One subreddit per day; rewrite the post for each community; disclose "I maintain this".
- Do not post the identical text to r/SideProject and r/coolgithubprojects on the same day.
- If a post is removed, read the removal reason; message the mods once, politely; never repost the same link or argue.
- `r/OpenSourceAIAllowed` exists as another post-ban alternative, but OpenSourceAid is not an AI project — skip it unless the project's positioning changes. [M]

### 1.3 Long-form publishing (Dev.to, Hashnode, freeCodeCamp News, Indie Hackers)

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **Dev.to** | https://dev.to/ (tags: https://dev.to/t/showdev) | Working developers; strong SEO and community | Long-form `#showdev` article: "Why we built a data-driven mutual-aid hub for open source" (outline in `posts.md`). Code from `scripts/build.py`, dashboard screenshots, one clear ask. | [O/R] Terms: content must be on-topic, high quality, and **not designed primarily for promotion or backlinks**; posts that merely reference an external link are banned; disclose affiliate links; `#showdev` should be community-driven, not corporate; max 4 tags; use `canonical_url` when cross-posting; AI-assisted posts must follow DEV's AI guidelines (disclose, no promo, fact-check). | **P0** |
| **Hashnode** | https://hashnode.com/ (Code of Conduct: https://hashnode.com/code-of-conduct) | Developers; blogs and community | Cross-post the same long-form article with the canonical URL set | [O] Code of Conduct (effective March 7, 2026): no spam or manipulation — no engagement farming, misleading links, or bulk automated content; you own what you publish, including AI-assisted writing; original work or clear attribution. Use "Are you republishing? → Add original URL" in article settings. | **P1** |
| **freeCodeCamp News** | https://www.freecodecamp.org/news/ | Large beginner-to-intermediate developer audience | Tutorial-style article; contributor application required | [R] Must be accepted as a contributor (application asks for prior articles); articles are exclusive (no cross-posting to open sites); human-authored only, no AI text; 500+ words; one tasteful CTA sentence at the end; editors are slow and selective. URL of the current application form needs manual confirmation [M]. | **P2** |
| **Indie Hackers** | https://www.indiehackers.com/ | Indie founders and bootstrappers | Problem-first story or milestone: what you built, what you learned, specific ask | [R] No published rulebook; moderator guidance: create a product page, post milestones, don't post link-only, share lessons, ask for feedback. "Show IH" is not a standing format in 2026. Self-promo as fact is tolerated; ad copy is not. | **P2** |

**Long-form tips**

- Publish on your own blog first (if you have one) and cross-post with `canonical_url`; otherwise publish on Dev.to first and set the canonical on Hashnode.
- Lead with the problem and the design trade-offs (verified records vs. hand-edited lists; merged vs. accepted manually vs. open); leave the product link to the end.
- Use only numbers you can compute from `data/*.json`; the ledger is empty — say so. "The ledger starts at zero" is a stronger hook than inflated claims.

### 1.4 Lobsters (P2, invite-gated)

- **Link:** https://lobste.rs/about
- **Audience:** narrow, high-signal computing community; invite-only accounts.
- **Best format:** a technical write-up about the design and build (data model, CI checks, dashboard sync), not a bare repo link. The `show` tag exists for self-built projects but is for established users; repository-only submissions have been increasingly restricted [R].
- **Rules [O]:** self-promo must be **less than a quarter** of your stories and comments in the last year; **new users (first 70 days) may not submit self-promo**; topicality is narrowly computing ("will this improve the reader's next program?"); spam flag covers commercial promotion and content without meaningful human authorship; no tracking parameters; no vote brigading.
- **Verdict:** P2. Only post if a maintainer or contributor has an aged invite account and a genuine technical write-up. Never ask for upvotes.

### 1.5 Product Hunt (P2, later)

- **Links:** https://www.producthunt.com/ · launch page https://www.producthunt.com/launch
- **Audience:** early adopters, makers, tech press; a one-day spike rather than a lasting developer community.
- **Best format:** a product page with gallery images, a short tagline, up to 3 topics, and a maker comment posted within the first minutes of going live.
- **Rules & risk [R]:** the PH day runs midnight-to-midnight Pacific time; launching at 12:01 AM PT maximizes the voting window. Tuesday–Thursday are the usual recommendation; weekends have less traffic and less competition. Self-hunting is fine; paying a hunter is against the guidelines. **Never ask for upvotes** — ask for feedback. Comment quality now matters more than raw vote count; votes from new accounts carry little weight. Do not buy votes or join vote pods. An account about a week old is reportedly needed to schedule. Keep the maker comment factual: why you built it, what is honest about v0.1, what feedback you want.
- **Verdict:** P2. Launch only after the dashboard is polished and there are a few verified records. OpenSourceAid is a hub/repo today; make the Pages site feel like a product people can try, not a landing page.

### 1.6 GitHub (P0, owned)

| Surface | Link / how | What to do | Priority |
| --- | --- | --- | --- |
| **Topics** | https://github.com/topics (docs: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) | Keep the 8 topics from the launch plan (`open-source`, `volunteer`, `mutual-aid`, `help-wanted`, `community`, `good-first-issue`, `compute`, `translation`) and consider `opensource`, `volunteering`, `nonprofit`, `social-good`. Up to 20 topics; verify each topic page renders and the repo appears. Topics are discovery, not a trick — accurate tags only. | **P0** |
| **Releases** | `<REPO_URL>/releases` | Publish `v0.1.0` with clear notes: what exists, what does not (compute matching is not open; ledger starts at zero), what feedback you want. Use releases for real milestones, not weekly noise. | **P0** |
| **Discussions** | `<REPO_URL>/discussions` | Enable; pin "Introduce yourself — what can you help with?"; use categories for Q&A and show-and-tell. | **P0** |
| **Issue forms & labels** | `<REPO_URL>/issues/new/choose` and `/labels` | The four forms are the conversion surface. Run `scripts/init_labels.sh`. Add `good first issue` to 5–10 micro-tasks (the script does not create that label; add it manually) — it unlocks awesome-for-beginners and up-for-grabs later. | **P0** |
| **GitHub Pages dashboard** | `<SITE_URL>` | Must load fast and work without login; check mobile; make the "open requests" and "Hall of Fame" visible above the fold. | **P0** |
| **Explore / Trending** | https://github.com/explore · https://github.com/trending | Algorithmic; no submission form. Do not try to game it; stars velocity follows real traffic and engagement. | **P0 (no action beyond the above)** |

### 1.7 Awesome lists (P2, with prerequisites)

Awesome lists are maintained by volunteers, PRs sit for weeks, and the fastest way to get blacklisted is to carpet-bomb several lists with the same PR. Submit to **2–3 best-fit lists** at most, follow each template exactly, and never add tracking parameters.

| List | Link | Fit for OpenSourceAid | Rules / prerequisites | Priority |
| --- | --- | --- | --- | --- |
| **MunGell/awesome-for-beginners** | https://github.com/MunGell/awesome-for-beginners | Good long-term fit once the repo has beginner tasks | [O] Only edit `data.json` — never `README.md` (it is generated). Project must be reasonably developed, actively maintained, have a supportive community, and carry an exact beginner-friendly label (e.g. `good first issue`). One repository per PR; direct repo links only; no tracking URLs; check duplicates in the list and open PRs. | **P2** (needs `good first issue` labels + activity) |
| **oscafrica/awesome-open-source** | https://github.com/oscafrica/awesome-open-source | Resources about open source: projects, articles, books, videos, tools, funding, communities | [O] CONTRIBUTING: search for duplicates, one PR per suggestion, title-case name, `[Title Case Name](link)`, short description. OpenSourceAid may fit under Communities/Projects — ask the maintainer whether a single hub is in scope. | **P2** |
| **cornelius/awesome-open-source** | https://github.com/cornelius/awesome-open-source | Resources about *running* open source projects | [R] Prefers overview resources over specific instances; likely not a fit for one specific hub. Ask first. | **P2 / likely no** |
| **sereneblue/awesome-oss** | https://github.com/sereneblue/awesome-oss | Open-source projects with contribution/donation links | [O] CONTRIBUTING: "only … projects that have gained traction (**at least 100 stars**) and are actively being developed." Not eligible at launch. | **P2** (after 100 stars) |
| **awesome-selfhosted/awesome-selfhosted** | https://github.com/awesome-selfhosted/awesome-selfhosted | Self-hosted software | [O] Not a fit: requires first release >4 months ago, working install instructions, and a genuinely self-hosted app. Submissions are YAML files in `awesome-selfhosted-data`; human-only PRs (LLM/agent PRs are banned, and a false human attestation can get the account banned). **Do not submit.** | **Blocked / not a fit** |
| **brandonhimpfen/awesome-civic-tech** | https://github.com/brandonhimpfen/awesome-civic-tech | Civic engagement and public-service tech | [M] Scope is civic tech; volunteer mutual aid may fit. Read `CONTRIBUTING.md` and ask the maintainer before opening a PR. | **P2** (manual) |
| **drewrwilson/toolsforactivism** | https://github.com/drewrwilson/toolsforactivism | Digital tools for activism, including "open-source host-it-yourself" tools | [M] Only if positioned as a civic/activism tool; read the list's scope first. | **P2 / likely no** |
| **szabgab/awesome-for-non-programmers** | https://github.com/szabgab/awesome-for-non-programmers | Projects that need non-code contributions (translation, docs, data) | [M] OpenSourceAid counts translation and docs as contributions, so it can fit once real non-code tasks exist. Read the contributing rules and confirm scope. | **P2** |
| **up-for-grabs/up-for-grabs.net** | https://github.com/up-for-grabs/up-for-grabs.net · https://up-for-grabs.net/ | Directory of projects with curated newcomer tasks | [O] Submit a PR adding `_data/projects/<name>.yml` with `name`, `desc`, `site`, `tags`, and the issue label + link. Maintainers must be willing to guide newcomers; PRs idle for 2 weeks with unresolved feedback are closed. | **P2** (needs curated tasks) |
| **sindresorhus/awesome** | https://github.com/sindresorhus/awesome | The list of awesome lists | [O/R] Very strict (list age, awesome-lint, CC0 license, contribution guidelines, etc.). This is not a place for the hub itself. | **Not applicable** |

### 1.8 Tech newsletters (P2)

| Newsletter | Link / submission | Audience | Rules & risk | Priority |
| --- | --- | --- | --- | --- |
| **Console.dev** | https://console.dev/selection-criteria — **email `hello@console.dev`** with the tool details | ~30k subscribers (reported); weekly Thursday digest of 2–3 tools | [O] Criteria: primary user is a developer; self-service signup; part of a regular dev workflow; actively maintained; no security/privacy harm. Separate list for early access/alpha/beta (GA releases are not eligible there). No sponsored reviews; no payment for reviews. OpenSourceAid is a community hub rather than a dev tool — explain the developer-workflow angle and accept a low hit rate. | **P2** |
| **Changelog News** | https://changelog.com/news/submit | Open-source-friendly developer audience (~22k–28k, reported) | [O] Sign-in required; fields: URL, title, "What's interesting about it?". Submitting your own work is explicitly allowed. Rejects how-tos/tutorials and commercial products. You are emailed only if published; silence is a no. | **P2** |
| **PyCoder's Weekly** | https://pycoders.com/submissions | Python developers (~175k, reported); Tuesdays | [O] Free link submission; Python-only; no paywalled links; title must convey what the project does; inclusion not guaranteed. OpenSourceAid is not a Python library — only submit a Python-specific technical article (e.g. "a data-driven repo verified by Python build scripts and CI"), not the repo as a "Python project". | **P2** |
| **Hacker Newsletter** | https://hackernewsletter.com/ | Hacker News readers (~60k, reported) | [O/R] Hand-curated from Hacker News; no submission form or tip line. The only way in is a strong HN post. | **P2** (depends on HN) |
| **TLDR** | https://tldr.tech/ | Large general tech audience | [R/M] No public free submission path was found; the documented route is advertising (`advertise.tldr.tech`, behind a contact form). Editorial picks are not for sale. Some directories claim free submissions — verify directly before spending time. | **P2 / not a submission channel** |

### 1.9 Social channels (P1)

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **X** | https://x.com/ | Developers, maintainers, tech press | Short post + banner + 3–5 hashtags; a thread with screenshots for the story | [R] No engagement bait, no "please retweet/star" chains, no DM-spam to influencers. Reply to everyone. | **P1** |
| **Bluesky** | https://bsky.app/ | Growing developer and open-source audience | Short post with link card; repost your own thread | [R] Same etiquette as X; avoid automated/bulk posting; disclose affiliation. | **P1** |
| **Mastodon** | https://fosstodon.org/ (FOSS), https://hachyderm.io/ (tech professionals), https://mastodon.social/, https://floss.social/, https://techhub.social/; regional: https://piaille.fr/ (FR), https://chaos.social/ (DE), https://bolha.us/ (BR, verify) | Fediverse developers and FOSS people | Short post + banner + hashtags; link to the localized README | [O/R] fosstodon: no automated posting without monitoring/interaction; signups may be invite-only. hachyderm: project/entity accounts need visible approval and labels. Promotion is tolerated but not valued; no bots, no unattended automation. Check each instance's rules. | **P1** |
| **LinkedIn** | https://www.linkedin.com/ | Professionals, potential company supporters, students | Story-first post: the problem, the design, one honest limitation, the ask | [R] No tagging irrelevant people; no engagement pods; disclose role. Good for the "why" story, weak for developer discovery. | **P1** |

### 1.10 Optional directories (P2; rules need manual confirmation)

Low-effort long-tail listings once you have a good one-paragraph description and screenshot. Most are directories or paid-queue launch sites; none should be treated as a star source.

| Directory | Link | Notes | Priority |
| --- | --- | --- | --- |
| DevHunt | https://devhunt.org/ | Open-source/dev-tool launch site; free listing with queue (reported). Verify current rules. [M] | P2 |
| Uneed | https://www.uneed.best/ | Maker/launch directory; free and paid options. [M] | P2 |
| AlternativeTo | https://alternativeto.net/ | Software alternative directory; submit a listing. [M] | P2 |
| OpenAlternative | https://opensourcealternative.to/ | Open-source alternatives directory; long queue reported. [M] | P2 |
| LibHunt | https://www.libhunt.com/ | Project discovery/aggregator. [M] | P2 |
| Peerlist Launchpad | https://peerlist.io/launchpad | Developer professional network launch surface; rules/availability vary. [M] | P2 |

---

## 2. Chinese-language communities

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **V2EX — 分享创造** | https://www.v2ex.com/go/create (mirror: https://global.v2ex.co/go/create; node help: https://www.v2ex.com/help/node) | Chinese developers, indie makers, OSS enthusiasts | Text post with title `分享创造：OpenSourceAid —— 给卡住的开源项目搭把手`, 1–2 real screenshots, story, GitHub link, "what feedback I want" | [O/R] Personal projects go in `/go/create`; commercial/marketing in `/go/promotions`. No AI-generated content (site About). No star-begging, no clickbait, no repeated reposts with new titles; replies cannot be edited or deleted — add clarifications in a new reply or an addendum. Registration is invite-only since 2024; new accounts report a ~30-day wait for this node. Post only one node; be present 24–48h. | **P0** (if aged account) / **P1** |
| **知乎** | https://www.zhihu.com/ | Broad Chinese tech/professional readers; strong search traffic | Answer a real question first ("如何让一个 0 star 的开源项目得到帮助？"), then a column article; disclose interest; link in profile or a natural mention | [O/R] Community rules ban ad/off-site-traffic content, QR/WeChat/phone variants, mass SEO links, multi-account promotion. Content self-recommendation ("内容自荐") is available from Lv4 (3/month) or Lv8 (5/month), answers/articles/videos only, ≥300 chars (reported). Put the value in the answer; don't open with a link. | **P1** |
| **掘金** | https://juejin.cn/ | Chinese front-end/back-end developers | Technical long-form: "用 JSON 做唯一事实来源 + Python 生成 + CI 校验的开源互助社区"; project link at the end | [O] Official: promotion articles are deleted; QR codes/WeChat/公众号 QR codes are not recommended (text-only guidance to follow is allowed); body under 250 chars or non-original content is not recommended; no duplicate posting across categories; no bought likes/followers. Technical depth first. | **P1** |
| **即刻** | https://web.okjike.com/ | Indie makers, product people, developers | Short personal post + screenshots; circles such as 产品安利社, 工程师的日常, 创业者的日常 | [R/M] Authentic personal voice beats press releases; long articles don't perform. A paid "产品发布会" module exists (reported ~¥159/year) — verify current terms. Ask a circle admin if unsure. | **P1** |
| **少数派 / Matrix** | https://sspai.com/ · https://sspai.com/matrix · Matrix FAQ https://sspai.com/post/65521 · review rules https://manual.sspai.com/rules/rules-of-review/ · process https://manual.sspai.com/guides/review-procedure/ | Tech/product readers who value long, practical writing | Complete article (reported 1,500–3,000 chars) with real story, screenshots, trade-offs, how to get it; Matrix first, official submission later | [O/R] Matrix: no QR codes or hard promo; interest disclosure required for promotional content; AI-generated content must be disclosed and fact-checked; homepage requires first publication. Real-name account; first 3 articles are reviewed (reported). Official submissions are expected to be exclusive. | **P1** |
| **阮一峰 科技爱好者周刊** | https://github.com/ruanyf/weekly (issues: https://github.com/ruanyf/weekly/issues) | Very broad Chinese tech readership; weekly on Fridays | GitHub issue with title `【开源自荐】OpenSourceAid：给卡住的开源项目搭把手`, 200–500 chars, screenshot/GIF, GitHub link, license | [O/R] README: "欢迎投稿文章/软件/资源，请提交 issue." No official template; common format is `【开源自荐】`; maintainer may silently close issues (closed ≠ accepted). Check recent issues before submitting; don't resubmit the same project repeatedly. | **P1** |
| **HelloGitHub** | https://github.com/521xueweihan/HelloGitHub · https://hellogithub.com/periodical | Chinese open-source discovery audience (large; monthly) | Submit via the site's "提交项目/自荐开源项目" form (GitHub login) or a GitHub issue with the project template | [O/R] Monthly issue on the 28th; GitHub-hosted projects only; search the site first to avoid duplicates; human review and long queues; no copied descriptions. Good fit for a beginner-friendly open-source hub. | **P1** |
| **小众软件 (Appinn)** | https://meta.appinn.net/c/faxian/10 · rules https://meta.appinn.net/t/topic/43728 · https://www.appinn.com/ | Chinese desktop/app users | Post in 发现频道 (or email `hi@appinn.com`) with factual description, screenshot, source link | [O/R] Human review; no copy-paste marketing; no clickbait titles or URLs in titles; open-source apps must provide a source URL; no jump links; one product per thread; alpha/discussion category for early tests. OpenSourceAid is not a desktop app — low fit unless there is a concrete tool angle. | **P2** |
| **Linux.do** | https://linux.do/ · guidelines https://linux.do/guidelines | Chinese tech/LLM/self-hosting community | Open-source promotion post with the required tag and template | [R] Strict tiered promotion: 公益推广 / 开源推广 / 普通推广 / 高级推广; open-source promotion needs the `#开源推广` tag, ≤1 per week, full open source, and a link back to the community; no AFF; TL0 new users have link/image limits; cross-community traffic is banned. Complex and fast-changing — read the guidelines first. | **P2** |
| **小红书** | https://www.xiaohongshu.com/ | General public, young developers, indie makers | 30-second story: screenshot of a 0-star repo → the stuck issue → the hub → "help a project"; carousel or short video | [R] Community rules ban phone/WeChat/email/address and URLs/QR/third-party watermarks in body or images; traffic-diversion rules ban steering to WeChat/QQ or off-site deals; AI-assisted content must be labeled; penalties escalate. Expect no clickable link; use for storytelling/brand, not direct conversion. | **P2** |
| **抖音** | https://www.douyin.com/ | Mass consumer audience | 30-second video script (see `posts.md`) | [R] Community rules ban QR codes, URLs, emails and contact info in profile/description, including homophones and variants; "inducing third parties" includes directing users to private messages. Hard to convert to GitHub stars; only worth it if you have a genuinely good video. | **P2** |
| **B站** | https://www.bilibili.com/ | Students and young developers | 30-second short or 3–5 minute devlog: why we built it, how the ledger works, a real story | [R] Community rules treat links, QR codes and netdisk links as unauthorized promotion (违规推广); users dislike hard ads. Show the product and the story; put no links in the video, use the description carefully. | **P2** |
| **Other Chinese tech sites** | OSCHINA https://www.oschina.net/ · SegmentFault https://segmentfault.com/ · 博客园 https://www.cnblogs.com/ · W2solo https://w2solo.com/ · 电鸭 https://eleduck.com/ | Developers, indie makers, remote workers (site-dependent) | Cross-post the technical article with a source/canonical note | [M] Old-school forums/blogs with varying promo rules; ask or read the site rules first. CSDN is not recommended (low trust, high SEO-spam volume). W2solo is maker-oriented; 电鸭 is remote-work-oriented and a weaker fit. | **P2** |

**Chinese playbook**

- 先做内容，再放链接：write the story ("为什么做、原来哪里不够、现在到哪一步、希望大家测什么") before the repo link.
- Use one node/account per post; do not simultaneously post the same text to V2EX, 掘金 and 知乎 in one hour. Rewrite each version.
- Do not ask for stars in the post. Ask for a real request, a reproduction, or feedback on the rules.
- No AI-generated copy on V2EX, 知乎 or 掘金; these communities and their review systems are sensitive to it.
- Chinese evening (UTC+8) is usually when developer communities are most active — but only post when you can reply for 2–4 hours.

---

## 3. Japanese

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **Qiita** | https://qiita.com/ (terms: https://qiita.com/terms) | Japanese engineers | Technical article: "Why we made a JSON-driven mutual-aid ledger and how CI keeps it honest"; link to `README.ja.md` at the end | [O/R] Terms prohibit posts whose purpose is advertising, promotion, or SEO; community guidance says a technical explanation of your own work is not promotion, but the article must stand on its own. Affiliate links are effectively banned; link-only posts and traffic-diversion posts are removed. | **P1** |
| **Zenn** | https://zenn.dev/ (guidelines: https://zenn.dev/guideline) | Japanese engineers; Tech and Idea articles | Tech article about implementation and lessons; promo as a fixed message at the end | [O] Guideline: "製品や採用の宣伝が主目的の投稿は避けてください"; promotion should be at most a fixed message at the end of the article; no clickbait; 2025 Terms revisions explicitly treat ad/recruiting-primary content as prohibited. | **P1** |
| **はてなブックマーク** | https://b.hatena.ne.jp/ | Japanese tech/news bookmarking community | Not a submission channel — organic bookmarks only | [O] Hatena Terms prohibit bookmarks made for advertising, promotion or SEO; asking friends/followers to bookmark, cross-bookmarking, or paying for bookmarks is spam and can penalize both sides. Do not ask for bookmarks; write a genuinely useful article and let it travel. | **P2 (organic only)** |
| **tsukutta** | https://tsukutta.app/ | Japanese indie developers/makers | List the project with screenshots and a short description; collect feedback | [M] Japanese platform for sharing indie apps/sites; Google login; free listing (paid sales in preparation, reported). Check current terms and whether a GitHub/community project is in scope. | **P2** |
| **note** | https://note.com/ | Japanese general/tech readers | Essay: why you built it, the story behind it | [M] Long-form blog; no hard promo; link to the localized README. Better for the human story than for developer discovery. | **P2** |
| **X (Japanese)** | https://x.com/ | Japanese developers | Short post + banner + Japanese hashtags; quote-post the Qiita/Zenn article | Same as global X; no engagement bait. | **P1** |

> **日本語メモ：** Qiita / Zenn は「作りました」ではなく「どう作ったか・何を学んだか」を主役に。宣伝は記事末尾に少しだけ。はてブは依頼禁止。

---

## 4. Korean

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **GeekNews** | https://news.hada.io/ · guidelines https://news.hada.io/guidelines · about https://news.hada.io/about | Korean developers, founders, tech readers | **Show GN** post in Korean: what it is, who it helps, what to try, what feedback you want | [O] Official: services/products/apps/open-source projects/tools made by you or your organization must be posted as **Show**, not News; Show GN is a Korean-language space to introduce and get feedback; it must be something people can actually try — blog posts, newsletters, landing pages and YouTube links are not allowed. No reposting the same project within a period, even after a major update. News must not be used for repeated self-distribution or traffic-driving; spam/promo/short-link bypasses are deleted. | **P1** |
| **velog** | https://velog.io/ | Korean developers; long-tail search traffic | Technical post: "JSON 数据 + CI 验证的开源互助社区"; value first, link at the end | [R] Blog platform; the winning pattern is a technical devlog with the link at the bottom; SEO long tail; do not repost identical text across platforms. | **P1** |
| **OKKY** | https://okky.kr/ · policy https://okky.kr/policies/operation-policy · notice https://okky.kr/articles/1518586 | Korean developers; Q&A and community | Feedback-request post in the side-project/community board, framed as "피드백 요청" | [R/O] Operation policy hides/removes posts that are only bare links, repeated similar content, or unapproved external/commercial content; for-profit ads are deleted without warning; side-project posts can be auto-hidden at 5 downvotes; repeated identical posts lead to suspension. Post as a feedback request, not an ad; lifespan is short (1–3 days). | **P2** |
| **Disquiet** | https://disquiet.io/ | Korean indie makers and product people | Maker post: what you built, why, what you need | [M] Maker community; check current posting/launch rules and whether open-source/community projects are welcome. | **P2** |
| **X (Korean)** | https://x.com/ | Korean developers | Short post + Korean hashtags; link to the velog/Show GN post | Same as global X. | **P1** |

---

## 5. Spanish

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **r/programacion** | https://www.reddit.com/r/programacion/ | Spanish-speaking developers | Text story/question in Spanish; no bare link | [R/M] Self-promotion rules unclear; AutoMod reportedly gates by karma/account age; anti-AI sentiment; top posts are discussions. Ask for feedback, disclose, and read the live rules. | **P2** |
| **Discord communities** (midudev, FrontendCafé, Gentleman Programming) | https://midu.dev/ · https://frontend.cafe/ · https://gentlemanprogramming.com/ | Large Spanish-speaking dev communities (tens of thousands, reported) | Short intro + link in the channel designated for projects/showcase | [M] Join via each community's public site; read the channel rules and **ask a moderator before posting a link**. Invite links change; never DM members. | **P2** |
| **Alquimia** | https://alquimia.community/ | Spanish/English indie makers | Submit the project to the directory | [M] Community directory where projects are approved and voted on; verify current rules. | **P2** |
| **Menéame** | https://www.meneame.net/ | Spanish general tech/news readers | News-style submission | [M] Aggregator with its own rules on self-submission; low tolerance for promotion. Verify before posting. | **P2** |
| **Dev.to / Hashnode (Spanish tags)** | https://dev.to/ · https://hashnode.com/ | Spanish-speaking developers on global platforms | Spanish version of the long-form article | [O/R] Follow the same platform rules as English (substantial content, canonical, no link-only). Use `README.es.md` as the landing link. | **P2** |
| **X / LinkedIn (Spanish)** | https://x.com/ · https://www.linkedin.com/ | Spanish-speaking developers and professionals | Short post + banner + `README.es.md` | Same as global; neutral Spanish; no engagement bait. | **P1** |

---

## 6. German

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **r/de_EDV** | https://www.reddit.com/r/de_EDV/ | German-speaking IT admins and developers | German "Ich habe X gebaut — warum" text post with repo link | [R/M] Broad sub; OSS project presentations have been well received. Promotion rules are not explicit; disclose and avoid marketing tone. | **P2** |
| **CoderStammtisch — "Projektvorstellung"** | https://coderstammtisch.de/ | German developers | Post in the project-presentation thread using the forum's template (name, description, status, stack, screenshots, repo, license, feedback ask) | [M] Small forum; the dedicated thread invites project presentations. Check activity and rules before posting. | **P2** |
| **entwickler.de** | https://entwickler.de/ | German developers | Technical article pitch | [M] Trade publication; submission guidelines need manual confirmation. | **P2** |
| **heise developer** | https://www.heise.de/developer/ | German professional developers | Article pitch/news tip | [M] Trade medium with comments, not a community; editorial pitch process needs manual confirmation. | **P2** |
| **Mastodon (chaos.social, etc.)** | https://chaos.social/ | German tech/FOSS community | Short German post + hashtags | [M] Check instance rules; no automated posting; promotion tolerated, not valued. | **P2** |
| **X / LinkedIn (German)** | https://x.com/ · https://www.linkedin.com/ | German developers and professionals | Short post + `README.de.md` | Same as global. | **P1** |

---

## 7. French

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **LinuxFr.org** | https://linuxfr.org/ | French-speaking free-software community | A real news item ("dépêche") about the project: problem, what exists, license, repo, call for help | [M] Historical French free-software news site; submissions are moderated. Read the current submission/moderation rules; write in French; no pure ad. | **P1** (if a French writer is available) |
| **Journal du Hacker** | https://www.journalduhacker.net/ | French-speaking developers | Link submission with a short French description | [M] Community link aggregator; check self-submission rules and avoid duplicate submissions. | **P2** |
| **Developpez.com** | https://www.developpez.com/ | French developers | Technical article or forum post | [M] Forum/article site; promotion rules vary by section; verify. | **P2** |
| **r/programmation** | https://www.reddit.com/r/programmation/ | Francophone developers | French technical post with repo link | [R] Reported to tolerate relevant open-source shares; crypto mentions are banned (permanent ban). Verify live rules. | **P2** |
| **Mastodon (piaille.fr, etc.)** | https://piaille.fr/ | French tech/FOSS community | Short French post + hashtags | [M] Check instance rules; no automated posting. | **P2** |
| **X / LinkedIn (French)** | https://x.com/ · https://www.linkedin.com/ | French developers and professionals | Short post + `README.fr.md` | Same as global. | **P1** |

---

## 8. Portuguese (Brazil)

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **TabNews** | https://www.tabnews.com.br/ | Brazilian developers; strong comment engagement | **Pitch** post: title must include "Pitch"; explain how it was built, technical decisions, difficulties, GitHub link | [R/O] Moderators enforce the Terms: strictly commercial content is allowed only as a sponsored post (100 TabCash); projects must be presented as a "Pitch" that adds technical value — "deliver value before asking for anything". Technical devlogs spaced 4–7 days apart; reposting negatively rated content can lead to a ban; no tracking pixels. | **P1** |
| **r/brdev** | https://www.reddit.com/r/brdev/ | Brazilian developers | PT-BR text showcase: story, technical details, GitHub link | [R] Self-promotion of personal open-source projects is allowed; commercial projects only with clear collective interest and not recurring; disguised ads are banned; external community links (Discord/WhatsApp/Telegram) generally not allowed. | **P1** |
| **r/programacao** | https://www.reddit.com/r/programacao/ | Brazilian developers (smaller) | PT-BR post | [M] Smaller sub; rules and activity need manual confirmation. | **P2** |
| **He4rt Developers / CaféBugado / Micro-SaaS Brasil** | https://heartdevs.com/ · https://cafebugado.com.br/ · https://microsaas.com.br/ | Brazilian dev communities (Discord/forums) | Short intro + link in the projects channel; ask first | [M] Community rules vary; ask a moderator before posting; no DM spam. | **P2** |
| **Telegram groups (TI-Brasil list)** | https://github.com/TI-Brasil/lista-telegram-brasil | Brazilian developer Telegram groups | Short message with context, only where allowed | [M] Group rules vary; ask admins first; no mass DMs; no repeated posting. | **P2** |
| **X / LinkedIn (PT-BR)** | https://x.com/ · https://www.linkedin.com/ | Brazilian developers and professionals | Short post + `README.pt-BR.md` | Same as global. | **P1** |

---

## 9. Russian

| Channel | Link | Audience | Best format | Rules & risk | Priority |
| --- | --- | --- | --- | --- | --- |
| **Habr** | https://habr.com/ru/docs/help/rules/ · 2026 rules explainer: https://habr.com/ru/companies/habr/articles/1019036/ | Russian-speaking developers and engineers | Technical article: "задача → решение → результат", engineering decisions, CI, data model; repo link in context | [O/R] Rules (revised 2026-07-08): advertising and self-promotion are banned outside corporate blogs (paid) or a one-time post in the "Я пиарюсь" hub (karma 30+); restrictions cover username, avatar, profile and DMs; links to Telegram channels may be mentioned once. First article goes through the Sandbox; press releases, news, vacancies and **AI-generated text** do not pass; articles already published elsewhere are rejected. Habr representatives say non-monetized open-source technical projects are generally treated as informational, not self-promo. | **P2** (P1 with a native writer and aged account) |
| **Habr Q&A** | https://qna.habr.com/ | Russian developers | Answer real questions where the project is genuinely relevant | [R] Same anti-promo rules apply; don't drop links in unrelated questions. | **P2** |
| **Tproger** | https://tproger.ru/ · editorial policy https://tproger.ru/articles/redpolitika-tproger | Russian developers | Original article: story, technical decisions, results | [O] Anyone can submit; originality ≥85%; facts need sources; links to personal projects are allowed; moderation. | **P2** |
| **vc.ru — "Трибуна"** | https://vc.ru/ | Russian tech/business readers | Founder story: idea, first version, metrics, honest limitations | [M] Free posting in the "Трибуна" section; check current rules; no pure ad. | **P2** |
| **Telegram (via admins)** | List: https://github.com/mtdvio/ru-tech-chats | Russian developer chats and channels | Short, useful message; ask admins first | [M] Rules vary by chat; no unsolicited DMs, no repeated posts; "value first, ask later". | **P2** |
| **X (Russian)** | https://x.com/ | Russian-speaking developers | Short post + `README.ru.md` | Same as global. | **P1** |

---

## 10. Four-week publishing cadence

**Assumptions:** Week 1 starts on a Monday; all times UTC. Complete the pre-flight checklist in `launch-plan.md` §0 first (configure repo, Pages, topics, labels, 3–4 seed issues, one real verified story, social preview). Spike days are Tuesday–Thursday. **Never post the same text to two platforms on the same day; never ask for stars or upvotes.**

### Week 1 — Launch core (owned surfaces + P0 channels)

| Day | Action | Channel | Gate / note |
| --- | --- | --- | --- |
| Mon | Publish `v0.1.0` Release; pin "Introduce yourself" discussion; confirm topics, social preview, Pages live; add `good first issue` to 5–10 micro-tasks; confirm the first verified record | GitHub | If the HN or Reddit accounts are new, start participating now (no promo) |
| Tue | Publish the long-form article; announce on social | Dev.to (+ Hashnode canonical), X, Bluesky, Mastodon, LinkedIn | One article, one clear ask: open a request or pick a help-wanted issue |
| Wed | **Show HN** (13:00–17:00 UTC) only if the account has real history; otherwise use today for r/coolgithubprojects | HN (or r/coolgithubprojects) | Keep 2–3 hours free to answer. If HN account is new: skip HN, keep warming up, and move r/coolgithubprojects here |
| Thu | Chinese core: V2EX 分享创造 (if aged account) and a 知乎 answer; China evening (UTC+8) | V2EX, 知乎 | Different copy for each; stay present; no star-begging |
| Fri | If HN ran on Wed: r/coolgithubprojects; if HN was deferred: r/SideProject. Also publish the 掘金 technical article later in the day | Reddit, 掘金 | Different copy from Thursday; disclose |
| Weekend | r/SideProject / 即刻 short post if not done; catch up on comments; log traffic sources; prep Week 2 native posts | Reddit / 即刻 | Do not repost anything that was removed |

> **中文备注：** 第一周只打 P0。HN 账号不够老就把 Show HN 挪到第 3–4 周；被删帖不要换标题重发。

### Week 2 — Localized reach (P1)

| Day | Action | Channel | Gate / note |
| --- | --- | --- | --- |
| Mon | Japanese technical article (why + how, not "please use"); Zenn crosspost with promo only at the end | Qiita, Zenn (tsukutta optional later) | Write in Japanese or have a native speaker review |
| Tue | Korean launch: **Show GN** + technical devlog | GeekNews, velog | Show GN must be in Korean and directly usable; no YouTube/blog links |
| Wed | Brazil: **Pitch** post + PT-BR showcase | TabNews, r/brdev | Title includes "Pitch"; value first; one post per community |
| Thu | India: "I Made This" post; one European channel only where a native-language post exists (pick one) | r/developersIndia; LinuxFr **or** r/de_EDV **or** r/programmation **or** r/programacion | Check each sub's account gates and rules first; skip if not ready. Remaining European channels move to Week 4 |
| Fri | Submit to 2–3 best-fit newsletters; open 1–2 awesome-list PRs only if eligible | Console.dev (email), Changelog News, PyCoder's Weekly (if Python-specific), awesome-for-beginners (needs `good first issue`), up-for-grabs | Newsletters: no payment, no follow-up spam. Awesome lists: no tracking URLs, no bot/LLM PRs |
| All week | Reply within 48 hours; publish the first "verified record" update (with consent) | GitHub + social | Real numbers only; no inflated claims |

### Week 3 — Second story + product surfaces

| Day | Action | Channel | Gate / note |
| --- | --- | --- | --- |
| Mon | Publish "First verified contributions" story (with consent); update ledger/Hall of Fame; short social note | GitHub, X, LinkedIn | Only if a real verified record exists; do not invent one |
| Tue | **Product Hunt** (optional): go live 12:01 AM PT, maker comment immediately, be present all day | Product Hunt | Tue–Thu; self-hunt is fine; never ask for upvotes; ask for feedback |
| Wed | Russian: **one** technical article via the Habr Sandbox (native writer); Tproger/vc.ru/Telegram later only if it lands | Habr (then Tproger, vc.ru, Telegram) | No AI text; no duplicates from other sites; no promo-first; Sandbox review takes time |
| Thu | Lobsters (only if an aged invite account exists); retry Show HN here if it was deferred and the account is now eligible | Lobsters, HN | Lobsters: self-promo <25%, account >70 days; submit a write-up, not a bare repo link |
| Fri | Weekly metrics review; fix top feedback; follow up on PRs/submissions | GitHub Insights, issues | Stop any channel that sends traffic but no participation |

### Week 4 — Consolidate, localize, and set the monthly rhythm

| Day | Action | Channel | Gate / note |
| --- | --- | --- | --- |
| Mon | Review traffic sources, issues by template, verified records, time to first response; pick the top 2 channels | GitHub Insights, spreadsheet | Stars are a lagging indicator; contributions are the real metric |
| Tue | Publish "what we learned / what's next" with real data only; update README stats | Repo, Dev.to update, social | No "thousands of developers" language; no projections |
| Wed | Second-wave local: pick 1–2 you did not use (即刻, 少数派 Matrix if eligible, Linux.do if rules understood, or one short-video platform if you have a genuine 30s story) | Chinese platforms | 少数派: real-name, disclosure, review; short-video platforms: no links/QR in body; don't do all of them at once |
| Thu | Chinese long-tail submissions (阮一峰周刊, HelloGitHub, 小众软件 if there is a concrete tool angle); plus any remaining European channel that has a native-language post ready | GitHub issues / site forms; r/de_EDV, r/programmation, r/programacion, coderstammtisch, Journal du Hacker | One submission per project; no resubmission spam; skip channels without a real native writer |
| Fri | Retro: document which channels converted; set the monthly cadence (1 verified story/week, 1 channel deep-dive/week, 1 translation/month); plan the next milestone | Team notes | Do not re-post launch content; new posts need a new story |

**If Show HN is deferred:** keep the Week 3/4 slot flexible. Build genuine HN comment history (not "great post!" comments — answer technical questions, share relevant experience), then post once when eligible. Do not create an alt account, ask friends to post, or disguise a Show HN as a normal link.

**Pacing rule:** at most two new communities per day, with genuinely different copy for each; one post per community per launch cycle; two hours of comment replies after every post. A slow, present launch beats a same-day blast.

---

## 11. Ten compliant ways to grow stars

Stars are a discovery signal, not the product. The product is a trustworthy ledger. Everything below is allowed by the major platforms; the "Never do" list is not negotiable.

1. **Make the repository worth starring before asking anyone to look.** Clear README first screen (the current one is strong), 9 language links, MIT license, Topics, social preview, a live Pages dashboard that works without login, green CI badge, pinned issue + pinned discussion, working issue forms. Most "why no stars?" problems are "I could not tell what this is in 10 seconds".
2. **Get one real verified record and pin it.** Spend 30–60 minutes on a public project (reproduce a bug, fix a doc, add a test, review a PR), register it with a public link, get it verified, and pin the "first name on the wall" story. A star push before the first verified record converts poorly and invites "vaporware" criticism.
3. **Ask for the next small action, not for stars.** In community posts ask: "open a request if your project is stuck", "pick one help-wanted issue", "tell us what makes a request easy to say yes to". Keep the README's passive "Star this repository" line, but never put "please star" in a post, DM or comment thread.
4. **Stay inside GitHub's and every platform's rules on authentic activity.** Never buy stars, followers, upvotes, comments or reviews; never join star-for-star groups or engagement pods; never use alt accounts or ask friends for booster comments; never coordinate votes on HN, Reddit, Product Hunt or Lobsters. GitHub's Acceptable Use Policies (§4, "Spam and Inauthentic Activity") explicitly prohibit "rank abuse, such as automated starring or following" and "creation of or participation in secondary markets for the purpose of the proliferation of inauthentic activity". One manipulation scandal destroys the only asset this project has: credibility.
5. **One community, one native, disclosed post.** Rewrite the post for each audience; lead with the problem and a concrete story; no identical copy across ten subreddits in an hour; no link-only posts; disclose "I maintain this". Follow each platform's AI rules — HN, Habr, freeCodeCamp News and several awesome lists ban AI-written text or PRs; 知乎/掘金/V2EX are sensitive to AI-generated copy.
6. **Be in the thread for 48 hours.** Reply to every substantive comment, accept fair criticism, fix what is fixable, and post back with what changed ("fixed in commit abc; docs updated; test added"). Threads where the maintainer shows up convert lurkers into users and stars far better than the launch post itself.
7. **Make the first contribution ridiculously easy.** Add `good first issue` to 5–10 micro-tasks: proofread one translation, test the dashboard on mobile, add an example contribution record, fix a docs typo, add a test for `validate.py`, try an issue form in another language. Give each a definition of done and a time estimate. This also unlocks awesome-for-beginners and up-for-grabs eligibility.
8. **Credit contributors loudly, with consent.** Use the Hall of Fame, badges and a weekly "first 5 verified records" update (ask before naming anyone). Invite contributors to tell their own "I helped X" story in their own language. People share what they are proud of; that is earned reach, not vote-begging.
9. **Localize for real, not with machine-translation spam.** Each launch language links its own README; native speakers write and are credited (translation is a counted contribution); do not post the same text in 8 languages on one platform; respect per-platform AI and exclusivity rules (e.g. freeCodeCamp News requires exclusivity).
10. **Measure conversion and double down.** Every Monday, check GitHub Insights → Traffic sources, new issues by template, verified records added, and time to first response. Use campaign/UTM tags only where the platform allows them (never in awesome-list entries; check HN/Reddit link policies). Publish only numbers computed from `data/*.json`. Retire channels that send traffic but no participation; repeat what sends contributors.

### Never do (platform rules and basic ethics)

- Buy stars, followers, upvotes, comments, reviews or newsletter placements disguised as editorial.
- Join "star for star" groups, engagement pods, or vote-swap chats.
- Ask for upvotes on HN, Reddit, Product Hunt or Lobsters — or send "we are live, go upvote" messages.
- Use alt accounts, fake accounts, or booster comments from friends (HN explicitly detects and penalizes voting rings).
- Post the same link/text to many subreddits on the same day.
- DM-spam maintainers, influencers or community members.
- Add tracking parameters to awesome-list entries (most lists explicitly ban them).
- Open bot- or LLM-generated PRs to awesome lists (several lists ban them and can ban the account).
- Ask for bookmarks on はてなブックマーク (a Terms violation; both sides can be penalized).
- Repost a removed launch with a new title, or re-submit the same project repeatedly (the most-hated behavior on V2EX, HN and GeekNews).

---

## 12. What to track weekly

| Metric | Where | Why |
| --- | --- | --- |
| Stars and star velocity | GitHub repo | Reach, lagging indicator — not the goal |
| Traffic sources | GitHub Insights → Traffic | Which channel actually converts to views and clones |
| New issues by form (help / contribution / volunteer / community) | GitHub Issues | Whether the two-sided loop works |
| Verified records added | `data/contributions.json` and ledger | The real product metric |
| Time to first response on new help requests | Issue timestamps | Community health |
| Bounce by channel (qualitative) | Comments, replies | Whether the message landed or annoyed |

---

## 13. Links to re-check before posting

Official rule pages and primary sources used for this snapshot:

- Hacker News Show HN: https://news.ycombinator.com/showhn.html · guidelines: https://news.ycombinator.com/newsguidelines.html · new-account notice: https://news.ycombinator.com/showlim
- Show HN timing analyses: https://arxiv.org/html/2511.04453 (Nov 2025) · https://blog.alcazarsec.com/tech/posts/best-time-to-post-on-hacker-news
- r/opensource rules change (press): https://thenextweb.com/news/reddits-r-opensource-bans-ai-projects-and-non-english-speakers-too · https://www.helpnetsecurity.com/2026/10/26/reddit-r-opensource-ai-ban/
- Lobsters: https://lobste.rs/about
- Dev.to code of conduct: https://dev.to/code-of-conduct · Hashnode: https://hashnode.com/code-of-conduct
- Console.dev: https://console.dev/selection-criteria · Changelog News: https://changelog.com/news/submit · PyCoder's Weekly: https://pycoders.com/submissions · Hacker Newsletter: https://hackernewsletter.com/ · TLDR: https://tldr.tech/
- GitHub Acceptable Use Policies: https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies · Community Guidelines: https://docs.github.com/en/site-policy/github-terms/github-community-guidelines
- Awesome lists: https://github.com/MunGell/awesome-for-beginners · https://github.com/oscafrica/awesome-open-source · https://github.com/sereneblue/awesome-oss · https://github.com/awesome-selfhosted/awesome-selfhosted · https://github.com/up-for-grabs/up-for-grabs.net
- V2EX node help: https://www.v2ex.com/help/node · 分享创造: https://www.v2ex.com/go/create
- 知乎社区规范: https://zhuanlan.zhihu.com/p/506696688 · 掘金: https://juejin.cn/post/7667837994721656872 · https://juejin.cn/post/6844903618403893261
- 少数派: https://manual.sspai.com/rules/rules-of-review/ · https://manual.sspai.com/guides/review-procedure/ · https://sspai.com/post/65521
- 阮一峰周刊: https://github.com/ruanyf/weekly · HelloGitHub: https://hellogithub.com/periodical · 小众软件规则: https://meta.appinn.net/t/topic/43728
- Linux.do guidelines: https://linux.do/guidelines
- Qiita terms: https://qiita.com/terms · Zenn guidelines: https://zenn.dev/guideline
- GeekNews guidelines: https://news.hada.io/guidelines · OKKY operation policy: https://okky.kr/policies/operation-policy
- TabNews: https://www.tabnews.com.br/
- Habr rules: https://habr.com/ru/docs/help/rules/ · 2026 explainer: https://habr.com/ru/companies/habr/articles/1019036/ · Tproger policy: https://tproger.ru/articles/redpolitika-tproger

---

*Research status: links and rule summaries were checked on 2026-12-30. Reddit, V2EX, Zhihu, OKKY, TabNews and a few Mastodon instances block automated access, so their rules are marked [R] or [M] and must be confirmed in a browser before posting. When in doubt, read the live rules page, ask the moderators once, and do not post.*
