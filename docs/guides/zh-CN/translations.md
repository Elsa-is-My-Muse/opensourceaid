> 简体中文译文；如有歧义以 [英文原文](../translations.md) 为准。

# 翻译

OpenSourceAid 希望在任何地方都能方便使用。翻译是一等贡献，会像其他交付一样记入贡献记录（`kind: "translation"`）。

## 当前覆盖情况

| 文件 | 语言 | 状态 |
| --- | --- | --- |
| `README.md` | English | 基准版本 |
| `README.zh-CN.md` | 简体中文 | 已完成 |
| `README.ja.md` | 日本語 | 已完成 |
| `README.ko.md` | 한국어 | 已完成 |
| `README.es.md` | Español | 已完成 |
| `README.de.md` | Deutsch | 已完成 |
| `README.fr.md` | Français | 已完成 |
| `README.pt-BR.md` | Português (Brasil) | 已完成 |
| `README.ru.md` | Русский | 已完成 |
| 数据面板界面（`docs/assets/i18n.js`） | 9 种语言 | 欢迎社区协助完善 |
| `docs/guides/` 中的指南 | English | 欢迎翻译——新增 `docs/guides/<lang>/` 并在此处链接 |

## 如何新增或改进翻译

1. 提交一个带 `translation` 标签的 issue（或在已有翻译 issue 下评论），避免重复劳动。
2. 复制源文件，例如 `README.md` → `README.pt-BR.md`，或在 `docs/guides/<lang>/` 下新增指南译文。
3. 翻译正文文字，同时保留：
   - Markdown 结构和标题层级
   - 所有链接、URL、模板名、文件名和徽章图片 URL 不变
   - 语言切换行使用各语言的本名
4. 在翻译后的 README 中，保留品牌名“OpenSourceAid”，并让等级名称易于理解；在括号中保留英文等级名也可以。
5. 提交 PR。如果可能，会有母语或流利的审阅者给出意见；译文读起来自然时维护者会合并。
6. 通过[贡献登记页面](../../../../../issues/new?template=contribution.yml)登记翻译——它会计为一项已核实的交付（`kind: "translation"`）。

## 说明

- 机器翻译可作为初稿，但需要自行检查措辞是否自然、术语是否准确。
- 过时的翻译也比没有强；如果无法立即更新，请注明对应的原文日期。
- 想新增 README 语言时，请添加文件并更新每个 README 中的语言切换链接。目前共 9 种语言，欢迎继续增加。
