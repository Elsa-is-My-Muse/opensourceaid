# Launch plan — taking OpenSourceAid to the world

This kit is for the maintainers. It lists where to announce OpenSourceAid, the order that works best, and the rules each community expects you to respect. **Read each community's rules before posting** — self-promotion rules differ, and one careless post can burn a channel for good.

## 0. Before you post anything (do this first)

- [ ] Run `python scripts/configure.py --repo <owner>/opensourceaid` and commit.
- [ ] Run `python scripts/build.py` and `python scripts/validate.py`.
- [ ] Push to GitHub with a clear description, website (Pages URL) and the 8 topics in the [handbook](../guides/maintainer-handbook.md).
- [ ] Enable GitHub Pages (Source: GitHub Actions), Discussions, Issues, private vulnerability reporting.
- [ ] Run `bash scripts/init_labels.sh` to create the labels.
- [ ] Replace the placeholder Code of Conduct contact in `CODE_OF_CONDUCT.md`.
- [ ] Upload the social preview image (use `docs/assets/banner.svg` or a PNG rendering of it).
- [ ] Open 3–4 seed issues so newcomers see the format:
  1. **Pinned discussion:** “Introduce yourself — what can you help with?”
  2. **Pinned issue** (`community` label): “Project recommendations wanted: what open source tool deserves a hand?”
  3. **Issue** (`help wanted` label): your own first real request, or a real project you know needs help.
  4. **Issue** (`contribution` label): an example of how a registration looks (you may close it after a while).
- [ ] Have **one real story** ready before the big posts: a small fix/review/repro on a public project, with links. A first star push without a single verified record converts poorly. If you do not have one yet, do a 30-minute contribution first.

## 1. Launch day sequence (suggested: Tuesday–Thursday)

| Time (UTC) | Channel | What to post |
| --- | --- | --- |
| Day 1, 01:00–03:00 | GitHub Release `v0.1.0` + Discussions | Release notes + pinned “Introduce yourself” discussion |
| Day 1, 13:00–15:00 | X / Bluesky / Mastodon | Short announcement + banner (see `posts.md`) |
| Day 1, 14:00–16:00 | LinkedIn (personal + company) | Story-style post: why stuck projects need hands |
| Day 1, 15:00–17:00 | Reddit (pick 1–2 subreddits that allow it) | See rules per channel below |
| Day 2, 13:00–15:00 | Hacker News — **Show HN** | Only if you have a real demo and the site is live |
| Day 2 | Dev.to / Hashnode / Medium | Long-form “Why we built a mutual-aid hub for open source” |
| Day 3 | Chinese communities (V2EX, 知乎, 掘金, 即刻) | Chinese post + 抖音/小红书 short video script |
| Day 3–4 | Japanese / Korean / Spanish / German / French / Portuguese / Russian communities | Localized short posts |
| Week 2 | Follow-up: first verified contributions | “First 5 names on the wall” update — this is what keeps stars growing |

## 2. Channels and house rules

### Global / English

| Channel | Good for | Watch out for |
| --- | --- | --- |
| **GitHub** (topics, Releases, Discussions) | Discovery by developers browsing topics | Add topics: `open-source`, `volunteer`, `mutual-aid`, `help-wanted`, `community`, `good-first-issue`, `compute`, `translation` |
| **Hacker News** — Show HN | Technical crowd, honest feedback | Post as “Show HN: OpenSourceAid – …”, be present in comments, no marketing language. Do not ask for upvotes. |
| **Reddit** — r/opensource, r/coolgithubprojects, r/selfhosted, r/learnprogramming, r/developersIndia | Curious builders, students | Each subreddit has its own self-promo rules; message mods first if unsure. One post per subreddit, ever; reply to every comment. |
| **Dev.to / Hashnode / freeCodeCamp News** | Long-form story, SEO | Cross-post the same article with a canonical link; no pure link-drop. |
| **X / Bluesky / Mastodon (fosstodon.org, hachyderm.io)** | Fast reach, dev communities | Use the banner, 3–5 hashtags (#opensource #volunteer #devcommunity), no engagement bait. |
| **LinkedIn** | Professionals, potential company supporters | Tell the human story; tag nothing irrelevant. |
| **Discord / Slack communities** (e.g. project-specific servers, Learn Discord, OSS communities) | Direct conversations | Read the promo channel rules; ask a mod before posting a link. Never DM-spam. |
| **Awesome lists** (e.g. `awesome-opensource`, `awesome-for-beginners`, `awesome-civic-tech`) | Long-tail discovery | Open a PR following the list's contribution guide; some lists reject meta-projects. |
| **Product Hunt** | Optional later, when the dashboard is polished | Prepare maker comment; not needed at launch. |

### 中文社区

| 渠道 | 适合 | 注意 |
| --- | --- | --- |
| **V2EX（分享创造节点）** | 开发者、开源爱好者 | 先读节点置顶规则，标题直白，正文讲清来龙去脉并附链接，不自己顶帖。 |
| **知乎**（问题/文章） | 长文、经验分享 | 从亲身遇到的问题谈起，例如“冷门开源项目怎样才有人管？”，少些推销味。 |
| **掘金 / 博客园 / SegmentFault** | 技术长文 | 分享工具链、自动统计与社区运营的做法。 |
| **即刻 / 小红书 / B 站 / 抖音** | 泛开发者与大众 | 短视频或图文，用 30 秒讲一个“0 star 仓库终于有人伸手”的真实片段。 |
| **微信群 / QQ 群** | 熟人扩散 | 先和群主打招呼；发简短说明加链接即可。 |

### 日本語 / 한국어 / Español / Deutsch / Français / Português / Русский

| 语言 | 渠道 | 备注 |
| --- | --- | --- |
| 日本語 | X (JP), Qiita, Zenn, はてなブックマーク | Qiita/Zenn 用日语写“作った理由”；README.ja.md 链接放前面。 |
| 한국어 | GeekNews, velog, X (KR), OKKY | GeekNews 自荐需遵守公告板规则；velog 写开发日志。 |
| Español | X, Reddit r/programacion? (ES), Dev.to (es), LinkedIn | 用 README.es.md；中性西班牙语。 |
| Deutsch | X, LinkedIn, Mastodon, Reddit r/opensource (DE posts), heise? | 用 README.de.md。 |
| Français | X, LinkedIn, Mastodon, Reddit r/france? (以规则为准), Dev.to | 用 README.fr.md。 |
| Português (BR) | X, LinkedIn, Reddit r/brdev (先看规则), tabnews.com.br | 用 README.pt-BR.md；TabNews 是巴西开发者常用平台。 |
| Русский | X, Habr (Q&A/文章), Telegram-каналы (через админов) | 用 README.ru.md；需先获得频道管理员许可。 |

## 3. Posting principles

1. **Lead with a story, not a link.** “A repo had a bug nobody could reproduce. This week someone did.” Then link.
2. **One community, one tailored post.** No identical spam across 20 subreddits in an hour.
3. **Be present.** Reply to every comment for 48 hours; thank critics; ship fixes they point out.
4. **Never buy stars or ask for upvotes.** It violates most community rules and GitHub's terms.
5. **Show proof.** Pin the first verified contribution; update with “first 5 / first 10 names” posts — those convert far better than launch-day asks.
6. **Localize the ask.** Each README language has a matching short post in `posts.md`; link to the localized README, not the English root.

## 4. Measuring the launch

Track weekly (simple table in an issue or spreadsheet):

| Metric | Why |
| --- | --- |
| Stars | Reach; grows with stories, not with launch day alone |
| Traffic sources (GitHub Insights) | Which channels actually convert |
| New issues (help wanted / contribution / volunteer / community) | Whether the two-sided loop works |
| Verified contributions added to `data/contributions.json` | The real thing |
| Time to first response on new help requests | Health of the community |

## 5. After the launch

- Every Monday: review stale requests, merge pending records, post one verified story (with consent) on two channels.
- Encourage volunteers to post their own “I helped X” stories — that content is what makes the hub travel.
- Add a new translation whenever a community offers one; credit the translator on the wall.
