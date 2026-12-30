<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — 给需要帮助的开源项目搭把手" width="100%">
</p>

# OpenSourceAid · 开源互助

**给需要帮助的开源项目搭把手——出时间、出经验，或者出一点闲置算力。**

OpenSourceAid 是一个面向全球的开源志愿互助社区。有些开源项目一放就是几年：一个没人有空追的 bug、一套没人跑得起来的测试、一份没人写清楚的文档；也有些学生和维护者手里有明确的实验要做，却缺一台能跑的机器。另一边，很多开发者有半小时、有一门手艺，或者有一台闲着的电脑。

这个仓库让两边找到彼此，也把每一份贡献记录下来、核实清楚、认真致谢。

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
| **为卡住的项目求助** | [提交项目求助](../../issues/new?template=project-help.yml) |
| **搭把手**——修代码、审查、测试、文档、翻译 | [浏览求助列表](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **登记我已经完成的贡献** | [登记贡献](../../issues/new?template=contribution.yml) |
| **登记成为志愿者**，方便别人找到我 | [加入志愿者名单](../../issues/new?template=join-volunteer.yml) |
| **推荐项目、分享经验、找搭档** | [发起交流帖](../../issues/new?template=community.yml) |

帮忙不需要付费、不需要承诺长期投入，也不需要交出任何账号。花十分钟复现一个报错，就是一份实打实的贡献。

---

## 怎么运作

### 如果你的项目卡住了

1. **提交求助**：用[项目求助表单](../../issues/new?template=project-help.yml)，附上公开仓库（或最小复现），说清楚卡在哪、试过什么、希望做到哪一步算解决。
2. **在帖子里和志愿者沟通**：回答疑问、提供你手头的材料，把问题范围尽量缩小。
3. **闭环**：问题修复或审查完成后，在帖子里说明结果并附上 commit / PR 链接。志愿者可以登记贡献，你也可以自己登记。

涉及算力的求助，请写明**任务是什么、预计用多少资源、什么结果算跑通**。暂时没有公开仓库也可以，先用[交流帖](../../issues/new?template=community.yml)把范围圈清楚。

### 如果你想搭把手

1. **挑一条求助**：在 [help wanted 列表](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)里挑一条你熟悉的，或者任何你已经在帮的公开项目。
2. **在原帖说一声「我来看看」**：说明你准备看哪一块，避免和别人重复做。
3. **公开交付**：复现问题、解释报错、审查 PR、补充 README、添加测试，或者按上游项目自己的规则提交修复 PR。完成后把链接贴回原帖，并写清楚 **改了什么、怎么验证的、还有什么没验证**。

### 哪些事情算贡献

| 贡献类型 | 例子 |
| --- | --- |
| Pull Request | 修 bug、补功能、重构、依赖/安全修复 |
| 补丁（Patch） | 上游不收 PR 时，通过 Issue 交付的修复 |
| 代码审查 | 对版本、PR 或设计做走查并给出具体问题 |
| 复现与验证 | 在你的系统上复现问题，或在自己的设备上验证修复 |
| 文档 | README、教程、排错指南、翻译 |
| 测试 | 回归测试、CI 修复、跨平台验证 |
| 算力支持 | 用闲置设备跑一次边界清晰的实验，并公开结果 |

---

## 已核实的贡献

> 实时数据见[贡献成果汇总](CONTRIBUTIONS.md)、[志愿者荣誉墙](HALL_OF_FAME.md) 和[在线看板](docs/index.html)。
> 这些页面由 [`data/contributions.json`](data/contributions.json) 和 [`data/volunteers.json`](data/volunteers.json) 自动生成，不手改。

### 统计口径

- **已合并（Merged）**：GitHub 显示上游 PR 已合并。
- **手动采纳（Accepted manually）**：PR 没有直接合并，但有维护者确认或可追溯的上游 commit。
- **开放中（Open）**：上游 PR 仍然开放。
- **已关闭未采纳（Closed, not accepted）**：PR 已关闭，且没有采纳依据。
- **采纳数 = 已合并 + 手动采纳**。测试通过、审查通过、实际合并分别核实，不混为一谈。
- 按上游仓库和 PR 编号去重；一份 PR 多位协作者各自署名，全站只计一次。
- 完整规则见 [CONTRIBUTING.md](CONTRIBUTING.md) 和[维护者手册](docs/guides/maintainer-handbook.md)。

---

## 荣誉墙

每一份核实过的贡献都会出现在[志愿者荣誉墙](HALL_OF_FAME.md)上，等级随被采纳的工作成长：

| 等级 | 条件 |
| --- | --- |
| **核心搭手 Core Hand** | 10 份及以上被采纳的上游 PR |
| **熟练搭手 Skilled Hand** | 3 份及以上被采纳的上游 PR |
| **搭手新星 Rising Hand** | 1 份及以上被采纳的上游 PR |
| **新朋友 Newcomer** | 有经核实的审查、复现、文档、测试或翻译交付 |
| **已登记志愿者** | 已登记愿意帮忙，第一份贡献在路上 |

这里认的是愿意上手的人，不是粉丝数。认真的一次代码审查、干净的一次复现，和修一个 bug 一样算数。

---

## 多语言

这个社区面向全世界的开发者：

- README 提供 9 种语言：English、简体中文、日本語、한국어、Español、Deutsch、Français、Português (BR)、Русский。
- Issue 表单可以用任何语言填写，写你最舒服的语言就好。
- 欢迎参与文档和 README 的翻译，翻译同样计入贡献；详见[翻译指南](docs/guides/translations.md)。

---

## 安全与底线

- **只贴公开链接**：不要贴 API Key、密码、私人聊天记录或公司内部代码，详见 [SECURITY.md](SECURITY.md)。
- **署名先征得同意**：要把别人写进协作者或公开故事之前，先问一句。
- **志愿互助，不是接单**：这里不承诺完成时间，请把求助范围切小，也体谅彼此的时间。
- **做一个体面的人**：请阅读[行为准则](CODE_OF_CONDUCT.md)。
- 这里负责记录贡献、撮合两边；项目代码仍在各自的上游仓库，遵循各自的规则和许可证。

---

## 路线图

- **学生算力互助**：为学生主导的项目撮合志愿者，跑一次边界清晰的实验，或者一起把方案做得更省算力。尚未正式开放，欢迎先在[交流区](../../issues/new?template=community.yml)说说你在做什么。
- **自动求助看板**：[在线看板](docs/index.html)自动同步开放的 `help wanted` 求助。
- **志愿者档案**：[`profiles/`](profiles/) 里可以维护自己的技能、时区和兴趣。
- **更多语言**：欢迎社区翻译，署名上墙。

---

## 支持这个社区

- **给仓库点个 Star**：Star 能让更多卡住的开源项目找到这里。
- **分享给一个人或一个项目**：用你的语言发一条帖子，比想象中更有用。
- **带来第一份贡献**：第一份被核实的记录，让这件事真正开始。

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>我要求助</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>我来搭把手</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>登记贡献</b></a>
</p>
