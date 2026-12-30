<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — 为卡住的开源项目出份力" width="100%">
</p>

# OpenSourceAid · 开源互助

**把时间、经验或少量空闲算力，送到真正卡住的开源项目手上。**

OpenSourceAid 是面向世界各地的开源志愿互助组织。不少项目搁置多年：报错无人跟进、测试在别人机器上跑不通、文档语焉不详；也有学生或维护者手握明确实验计划，唯独缺少可用的设备。与此同时，许多开发者手里正好挤出半小时、掌握一门技能，或有一台长期空闲的计算机。

本仓库为双方牵线，同时把每次付出登记在案、逐条查证，并郑重致谢。

[![数据校验](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![欢迎 PR](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)

**选择你的语言：**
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

## 选一条路开始

| 我想…… | 从这里开始 |
| --- | --- |
| **为受阻项目发出求助** | [提交项目求助](../../issues/new?template=project-help.yml) |
| **我想出力**——改代码、做审查、跑测试、写文档、做翻译 | [浏览求助列表](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **把我已经交付的成果登记下来** | [登记贡献](../../issues/new?template=contribution.yml) |
| **留下志愿者信息**，让别人更容易找到我 | [加入志愿者名单](../../issues/new?template=join-volunteer.yml) |
| **推荐好项目、交流心得、寻找合作者** | [发起交流帖](../../issues/new?template=community.yml) |

参与帮忙既不用花钱，也不必答应长期参与，更无须交出任何账号。哪怕只用十分钟重现一处故障，同样算一份真切的付出。

---

## 怎么运作

### 项目遇到阻碍时

1. **发出求助**：打开[项目求助表单](../../issues/new?template=project-help.yml)，给出公开仓库地址（或最小复现步骤），讲明当前受阻的环节、已经做过的尝试，以及达到什么状态就算问题解决。
2. **在讨论串里与帮手交流**：回应疑问、补充手上已有的素材，让问题聚焦到尽可能小的范围。
3. **收尾**：修复或审查结束后，回到原帖交代最终情况，并贴出 commit / PR 地址。帮手能够登记这份成果，你本人也可以代为登记。

若求助涉及算力，请注明**要跑的任务、大致资源开销、以及判定成功的标准**。手头暂时没有公开仓库也没关系，可以先借[交流帖](../../issues/new?template=community.yml)把题目边界商量清楚。

### 如果你愿意出力

1. **认领一条求助**：到 [help wanted 列表](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)找一条自己拿手的，或者继续跟进你本来就在参与的公开项目。
2. **先回帖打个招呼**：写明你打算接手哪部分，免得大家做重复功。
3. **公开交出成果**：重现故障、解读错误信息、评审 PR、完善 README、补齐测试，或依照原项目的规定递交修复 PR。做完以后把地址贴回讨论串，并交代 **动了哪些地方、如何确认有效、哪些尚未验证**。

### 哪些付出会被计入

| 贡献类型 | 例子 |
| --- | --- |
| Pull Request | 排除缺陷、增加功能、重构代码、修补依赖或安全漏洞 |
| 补丁（Patch） | 原项目不愿接收 PR 时，改在 Issue 里提供的修复内容 |
| 代码审查 | 逐项检查发布版本、PR 或设计方案，并指出具体毛病 |
| 重现与核验 | 用你的环境重现故障，或在自有设备上确认修复是否奏效 |
| 文档 | README、使用教程、故障排查手册、多语言版本 |
| 测试 | 回归用例、修复 CI、在不同平台上确认 |
| 算力支持 | 拿空闲设备完成一项范围明确的实验，把结果摊开公开 |

---

## 经查证的贡献

> 最新数字请查看[贡献总账](CONTRIBUTIONS.md)、[贡献者荣誉榜](HALL_OF_FAME.md) 与[在线看板](docs/index.html)。
> 上述页面均根据 [`data/contributions.json`](data/contributions.json) 与 [`data/volunteers.json`](data/volunteers.json) 自动产出，请勿手工改动。

### 数字怎么算

- **合并成功（Merged）**：该 PR 在 GitHub 上呈现为已合入原仓库。
- **维护者认可（Accepted manually）**：该 PR 虽未走合并流程，但维护者已表态认可，或能在原项目找到可查证的 commit。
- **仍在处理（Open）**：原 PR 至今仍处于开启状态。
- **关闭且未采纳（Closed, not accepted）**：该 PR 目前已关闭，也没找到任何采纳凭证。
- **采纳总数 = 合并成功 + 维护者认可**。测试是否通过、评审是否点头、代码是否真的合入，需要分开查证，不能互相替代。
- 判定重复看的是原仓库地址加 PR 编号；同一个 PR 即使有好几位伙伴分别署名，整站统计时也只算一份。
- 细则请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 及[维护者手册](docs/guides/maintainer-handbook.md)。

---

## 贡献者荣誉榜

所有经过查证的付出都会登上[贡献者荣誉榜](HALL_OF_FAME.md)，称号随被认可的工作逐步提升：

| 等级 | 条件 |
| --- | --- |
| **核心搭手 Core Hand** | 10 份及以上被认可的 PR 成果 |
| **熟练搭手 Skilled Hand** | 3 份及以上被认可的 PR 成果 |
| **搭手新星 Rising Hand** | 1 份及以上被认可的 PR 成果 |
| **新朋友 Newcomer** | 交付过经查证的评审、测试、文档、重现以及本地化成果 |
| **已登记志愿者** | 表达过帮忙意愿，首份成果正在路上 |

这里看重的是肯动手的人，而非关注量。一次较真的评审、一次利落的重现，与修好一个缺陷同等有价值。

---

## 多语言

本社区欢迎世界各地的开发者：

- README 提供 9 种语言：English、简体中文、日本語、한국어、Español、Deutsch、Français、Português (BR)、Русский。
- Issue 表单不限制语言，用你最顺手的文字填写即可。
- 也欢迎帮忙翻译 README 和各类文档，这类工作同样会记入贡献；细节见[翻译指南](docs/guides/translations.md)。

---

## 安全与基本约定

- **只分享公开地址**：切勿粘贴 API Key、口令、私聊记录或企业未公开代码，详见 [SECURITY.md](SECURITY.md)。
- **提到他人先问一声**：打算把谁列为协作者或写进公开故事前，务必取得对方同意。
- **这是自愿帮忙，并非接单**：我们无法保证何时做完，请尽量把请求拆小，也珍惜对方的时间。
- **保持基本的体面**：请花几分钟读一读[行为准则](CODE_OF_CONDUCT.md)。
- 本仓库的职责是登记成果、为双方牵线；实际代码始终留在原项目仓库，并按其自身规矩与授权条款处理。

---

## 接下来想做的事

- **学生算力互助**：为学生在做的项目寻找愿意帮忙的人，完成一项范围明确的实验，或者一起探索更节省算力的实现路径。该板块尚未开放，也欢迎去[交流区](../../issues/new?template=community.yml)简单介绍你的项目。
- **自动同步的求助看板**：[在线看板](docs/index.html)会自动收录仍处于开放状态的 `help wanted` 请求。
- **个人资料页**：[`profiles/`](profiles/) 中可随时更新自己的专长、所在时区与关注方向。
- **更多语言版本**：欢迎为社区补充翻译，译者也会被列上榜单。

---

## 如何支持我们

- **为仓库点亮 Star**：Star 有助于让更多受困的开源项目发现这里。
- **转告一位朋友或一个项目**：用你熟悉的语言写一段推荐，效果往往超出预期。
- **带来首个经确认的成果**：有了第一条查证无误的记录，整件事才算真正启动。

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>我要求助</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>我要出力</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>登记成果</b></a>
</p>
