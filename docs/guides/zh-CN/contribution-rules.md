> 简体中文译文；如有歧义以 [英文原文](../contribution-rules.md) 为准。

# 贡献规则与统计口径

OpenSourceAid 的存在是为了让帮助**可见、可信**。这些规则确保数据统计真实可靠。

## 哪些贡献可以登记

| 类型 | `kind` 取值 | 需要公开链接指向 |
| --- | --- | --- |
| Pull request | `pr` | 上游 PR |
| 补丁 | `patch` | 上游 issue 评论 / diff / commit |
| 代码审查 | `review` | 审查或讲解评论 |
| 复现 / 验证 | `repro` | 你的复现帖或验证评论 |
| 文档 | `docs` | 文档 PR、commit 或 issue 评论 |
| 测试 | `test` | 测试 PR 或验证结果 |
| 翻译 | `translation` | 翻译 PR 或已发布的译文 |
| 其他 | `other` | 说明交付内容的公开记录 |

私有或无法访问的证据无法核实，因此不会被记录。

## 状态规则

对于 `kind: "pr"`：

- `merged` —— 原仓库已显示该 PR 合入。
- `accepted_manually` —— 通过别的途径落地：维护者出面确认，或能在上游找到对应 commit。
- `open` —— 仍待上游完成检查、评审或修订。
- `closed_unaccepted` —— 已关闭，且没有迹象表明成果被采用。

其他所有类型统一记为：`delivered`。

**采纳总数**由合并成功与维护者认可两部分组成。测试全绿、评审放行、代码真正合入是三件独立的事，逐项记录。

## 去重

- 键：上游仓库 + PR 编号，即记录中的 `url` 去掉 `#fragment` 后转为小写并去掉末尾斜杠。
- 有共同作者的 PR 会出现在每位贡献者的记录和计数中，但在全站只统计**一次**（生成器会丢弃重复的 URL）。
- 非 PR 类交付有单独的表格，不会虚增 PR 统计数据。

## 贡献归属

- `contributor` 是主要被致谢的人；`co_contributors` 列出共同参与同一项工作的其他人。
- **先征得同意。** 未经对方同意，不要将某人添加为共同作者或公开其故事。
- 想用显示名而不是 GitHub 用户名上榜？把它写进 `data/volunteers.json` 的 `display_name`。
- 想移除自己的记录？请提交 issue 或联系维护者；我们会处理移除请求。

## 记录如何进入数据

1. 由帮助者或求助者经由[贡献登记页面](../../../../../issues/new?template=contribution.yml)登记贡献。
2. 维护者打开公开链接，确认状态和范围。
3. 将记录添加到 `data/contributions.json`（通过 PR，或由维护者使用 `scripts/add_contribution.py` 添加）。
4. 运行 `python scripts/build.py` 重新生成 `README.md` 中的统计、`CONTRIBUTIONS.md`、`HALL_OF_FAME.md`、`docs/data.json` 以及徽章 JSON。一旦生成结果落后于数据，CI 会拦下。

## 等级（名人堂）

| 等级 | 条件 |
| --- | --- |
| Core Hand（核心帮手） | 10 个以上已被接受的 PR |
| Skilled Hand（熟练帮手） | 3 个以上已被接受的 PR |
| Rising Hand（新锐帮手） | 1 个以上已被接受的 PR |
| Newcomer（新成员） | 任意已核实的非 PR 交付（审查、复现、文档、测试、翻译） |
| Registered volunteer（已登记志愿者） | 已登记在 `data/volunteers.json`，还没有经核验的成果 |

等级由 `data/contributions.json` 计算得出，不经过人工指定。
