# Launch posts — ready to adapt

Replace `<REPO_URL>` with your repository URL (e.g. `https://github.com/your-name/opensourceaid`) and `<SITE_URL>` with the GitHub Pages URL. Adapt the tone to the platform; do not post identical text everywhere.

---

## Short posts (X / Bluesky / Mastodon / LinkedIn)

### English

> Open source runs on people who show up.
>
> OpenSourceAid is a global volunteer mutual-aid hub: bring an hour, a code review, a reproduction, a translation — or a spare GPU — to a project that's stuck. Every contribution is verified against a public link and counted openly.
>
> Ledger + Hall of Fame → `<REPO_URL>`
> #opensource #volunteer #devcommunity

### 简体中文

> 开源能走下去，靠的是肯伸手的人。
>
> OpenSourceAid 是面向世界各地的开源志愿互助社区：抽一小时重现故障、评审一段代码、补写说明、做一次译制，或是拿出一点空闲算力，都能让受困的开源项目迈出下一步。每项付出都凭公开网址查证，并在明面上记账。
>
> 成果总账 + 荣誉榜 → `<REPO_URL>`
> #开源 #志愿者 #开发者社区

### 日本語

> オープンソースは、手を貸す人たちで動いています。
>
> OpenSourceAid は、行き詰まったプロジェクトに「1 時間・スキル・余った GPU」を持ち寄る国際的なボランティア相互扶助ハブです。すべての貢献は公開リンクで確認され、オープンに記録されます。
>
> 台帳と殿堂 → `<REPO_URL>` #オープンソース #ボランティア

### 한국어

> 오픈소스는 손을 보태는 사람들로 굴러갑니다.
>
> OpenSourceAid는 막힌 프로젝트에 한 시간, 기술, 리뷰, 번역, 또는 남는 GPU를 나누는 글로벌 자원봉사 상호 지원 허브입니다. 모든 기여는 공개 링크로 검증되고 투명하게 기록됩니다.
>
> 장부와 명예의 전당 → `<REPO_URL>` #오픈소스 #자원봉사

### Español

> El código abierto funciona gracias a quien echa una mano.
>
> OpenSourceAid es un centro global de ayuda mutua: aporta una hora, una revisión, una reproducción, una traducción — o una GPU libre — a un proyecto atascado. Cada contribución se verifica con un enlace público y se registra en abierto.
>
> Registro y Salón de la Fama → `<REPO_URL>` #opensource #voluntariado

### Deutsch

> Open Source lebt von Menschen, die mit anpacken.
>
> OpenSourceAid ist eine globale Freiwilligen-Börse: Bring eine Stunde, ein Review, eine Reproduktion, eine Übersetzung — oder eine freie GPU — in ein Projekt, das feststeckt. Jede Leistung wird per öffentlichem Link geprüft und offen gezählt.
>
> Register & Ruhmeshalle → `<REPO_URL>` #opensource #ehrenamt

### Français

> L'open source avance grâce à celles et ceux qui donnent un coup de main.
>
> OpenSourceAid est une plateforme mondiale d'entraide bénévole : apportez une heure, une revue, une reproduction, une traduction — ou un GPU inutilisé — à un projet bloqué. Chaque contribution est vérifiée par un lien public et comptée ouvertement.
>
> Registre et Panthéon → `<REPO_URL>` #opensource #bénévolat

### Português (Brasil)

> Código aberto vive de gente que dá uma mão.
>
> O OpenSourceAid é um hub global de ajuda mútua voluntária: traga uma hora, uma revisão, uma reprodução, uma tradução — ou uma GPU parada — para um projeto travado. Cada contribuição é verificada por um link público e registrada abertamente.
>
> Registro e Hall da Fama → `<REPO_URL>` #opensource #voluntariado

### Русский

> Open source держится на людях, готовых помочь.
>
> OpenSourceAid — глобальный хаб волонтёрской взаимопомощи: принесите час времени, ревью, воспроизведение баги, перевод — или свободную GPU — проекту, который застрял. Каждый вклад проверяется по публичной ссылке и учитывается открыто.
>
> Реестр и Зал славы → `<REPO_URL>` #opensource #волонтёрство

---

## Show HN (English, Hacker News)

**Title:** Show HN: OpenSourceAid – volunteer mutual aid for stuck open source projects

**Body:**

> Hi HN,
>
> Plenty of repositories carry a backlog nobody has had bandwidth for: an issue that keeps getting reopened, a test suite that only fails on one platform, or setup notes that were never finished. Meanwhile, many developers have a spare hour and a useful skill, and a few have GPUs sitting idle.
>
> OpenSourceAid is a small volunteer hub to connect the two sides. There are four issue forms: project help requests, contribution registration, volunteer sign-up, and community threads. Every recorded contribution needs a public link (PR, review, repro, commit) which a maintainer verifies before it goes into the ledger; the generated pages (ledger, Hall of Fame, dashboard) come from a JSON file in the repo, with CI checking they're in sync.
>
> It's early: the repo is the product right now, and the first priority is getting real stuck projects matched with real helpers. The dashboard is static and supports 9 languages.
>
> Feedback welcome — especially: what would make you actually use this to get help or to help someone? And what should the rules be so that the numbers stay honest?
>
> `<REPO_URL>` · `<SITE_URL>`

---

## Reddit (r/opensource and similar — check each sub's rules first)

**Title:** I built a volunteer mutual-aid hub for stuck open source projects (looking for feedback and first projects)

**Body:**

> A lot of small open source projects aren't dead — they're stuck. A bug nobody can reproduce, a failing build on Windows, docs that stop at "getting started". And a lot of people have an hour, a review, or a spare machine but don't know where to put it.
>
> OpenSourceAid tries to be the meeting point:
> - Request form for projects (public link + where you're stuck + what help looks like)
> - Contribution registration with public evidence; "merged" vs "accepted manually" vs "open" are counted separately
> - Generated ledger, Hall of Fame, and a small dashboard; issue forms accept any language
>
> It's brand new. I'm not asking for stars so much as I'm asking: if you maintain a project that's stuck, open a request; if you're a helper, tell me what makes a request easy for you to say yes to. What's missing or wrong?

---

## Dev.to / Hashnode / Medium (long-form outline)

1. **Hook:** “A tiny repository nobody starred, an issue that stayed open for years, and the stranger who finally reproduced it.”
2. **The problem:** why stuck ≠ dead; why maintainers don't ask; why helpers don't know where to start.
3. **The design:** two-sided loop, small scope, public evidence; what counts and what doesn't (merged / accepted manually / open / closed; non-PR deliveries).
4. **The build:** why data lives in JSON and pages are generated (`build.py`), why CI checks generated files, how the dashboard syncs open requests via GitHub Actions.
5. **Global by default:** nine README languages, any-language issue forms, translation as a counted contribution.
6. **What we learned / what's next:** compute matching for students, volunteer profiles, auto-synced board.
7. **Call to action:** one stuck project, one hour, one name on the wall.

---

## 中文长文（知乎 / V2EX 分享创造 / 掘金）

**标题参考：**
- 知乎：「0 star 的开源项目，怎样才能等来帮手？我们试着搭了一个志愿互助社区」
- V2EX：「分享创造：OpenSourceAid —— 为受困的开源项目找帮手」
- 掘金：「做了一个开源互助社区：用数据说话 + 多语种 + 自动出数」

**正文草稿：**

> 许多小型开源项目并非无人打理，只是暂时陷在困境里：某个只有作者本人才弄得出的故障、一组怎么都通不过的测试、一份只写到“快速开始”的说明。另一边，不少人其实乐意伸手——挤得出一个小时、懂一门语言，或正好有台闲电脑——却不知道该把力气使在哪。
>
> OpenSourceAid 希望成为连接全球开源志愿互助的一处入口：
> - 需要帮助的项目填写表单：附上公开地址，写清受阻之处、已做过的尝试和期望得到的支援（若要用算力，也请注明打算跑什么、大约消耗多少、以何标准判定跑成）；
> - 帮手先在原帖留句话说明要接哪部分，之后无论重现问题、做评审、补说明、译制、提交 PR，还是做一轮试跑，都会记上一笔；
> - 每项成果凭公开网址登记，经维护者查证后进入 `data/contributions.json`，随后由程序生成总账、荣誉榜与在线看板；CI 负责核对生成物是否一致；
> - Issue 表单不限语种，README 备有 9 种语言版本。
>
> 数字的算法尽量公开透明：合并成功、维护者认可、仍在处理、关闭且未采纳各记各的；测试过了不代表已经合入；同一个 PR 即便有数位合作者署名，整站也只统计一条。
>
> 项目刚刚起步，欢迎抛出第一条真实求助，也欢迎来帮一把。你认为现有规则还缺什么？`<REPO_URL>`

### 小红书 / 抖音 30 秒脚本

> 画面 1（3 秒）：一个 0 star 的 GitHub 仓库截图。
> 旁白：“这个仓库十年间 star 寥寥，作者却始终在更新。”
> 画面 2（5 秒）：一个 issue 里只留下一句“没法复现”。
> 旁白：“许多开源项目并非死了，只是被困住了。”
> 画面 3（6 秒）：打开 OpenSourceAid 页面，指向求助列表和荣誉榜。
> 旁白：“我们搭了这个开源互助社区：项目有难处就发求助，你有空就伸手——重现故障、评审代码、补写说明、做译制，哪怕只出一点空闲算力，都作数。”
> 画面 4（5 秒）：“成果凭公开网址查证，随后自动登上荣誉榜。”
> 结尾（4 秒）：“地址放在评论区或主页，欢迎来帮一把。”

---

## 日本語（Qiita / Zenn / X）

> 小さいオープンソースプロジェクトは「終わった」のではなく「行き詰まっている」だけのことがあります。再現できない不具合、通らないテスト、書きかけのドキュメント。一方で、1 時間の余裕やスキル、遊んでいる GPU を持っている人はたくさんいます。
>
> OpenSourceAid は、その二つを結ぶボランティア相互扶助のハブです。依頼フォーム、貢献登録（公開リンク必須）、ボランティア登録、交流スレッドの 4 種類の Issue フォームがあり、貢献は `data/contributions.json` に記録されて台帳・殿堂・ダッシュボードが自動生成されます。README は 9 言語、Issue はどの言語で書いても構いません。
>
> まだ始まったばかりです。行き詰まっているプロジェクトの依頼か、最初の「手を貸す」を歓迎します → `<REPO_URL>`

## 한국어 (GeekNews / velog / X)

> 작은 오픈소스 프로젝트는 죽은 게 아니라 막혀 있는 경우가 많습니다. 아무도 재현하지 못하는 버그, 돌아가지 않는 테스트, 빠진 문서. 반면 한 시간의 여유, 기술, 리뷰, 번역, 혹은 노는 GPU를 가진 사람들도 많습니다.
>
> OpenSourceAid는 그 둘을 연결하는 글로벌 자원봉사 상호 지원 허브입니다. 4종의 이슈 폼(도움 요청·기여 등록·자원봉사 등록·커뮤니티), 공개 링크 기반 검증, JSON 데이터에서 자동 생성되는 기여 장부·명예의 전당·대시보드가 있습니다. README는 9개 언어를 지원합니다.
>
> 이제 막 시작했습니다. 막힌 프로젝트가 있다면 요청을, 시간이 있다면 첫 번째 도움의 손길을 보내 주세요 → `<REPO_URL>`

---

## Reply templates for comments

- **“Sounds nice, but will anyone actually help?”** — “Honest answer: it depends on clear, small requests. That's why the request form asks for a public link, where you're stuck, and what help looks like. Small and specific gets answered first.”
- **“Is this just for stars?”** — “No — stars help projects find us, but the metric we actually track is verified contributions in the ledger. The counting rules are public and CI-checked.”
- **“Can I promote my project?”** — “Use the community form for recommendations, or the help form if you're stuck on something specific. Keep one thread per topic.”
- **“Is my language supported?”** — “Issue forms accept any language and the README is in 9 languages. Translations are counted contributions — see docs/guides/translations.md.”
- **Critical feedback** — “Fair point. Could you say what would change your mind or what's missing? We'll fix what we can.” (Then actually fix or open an issue.)
