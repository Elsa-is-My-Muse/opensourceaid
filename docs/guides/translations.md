# Translations

OpenSourceAid is meant to be usable from anywhere. Translations are first-class contributions and are recorded in the ledger like any other delivery (`kind: "translation"`).

## Current coverage

| File | Language | Status |
| --- | --- | --- |
| `README.md` | English | Source of truth |
| `README.zh-CN.md` | 简体中文 | Complete |
| `README.ja.md` | 日本語 | Complete |
| `README.ko.md` | 한국어 | Complete |
| `README.es.md` | Español | Complete |
| `README.de.md` | Deutsch | Complete |
| `README.fr.md` | Français | Complete |
| `README.pt-BR.md` | Português (Brasil) | Complete |
| `README.ru.md` | Русский | Complete |
| Dashboard UI (`docs/assets/i18n.js`) | 9 languages | Community help welcome |
| Guides in `docs/guides/` | English | Source of truth |
| `docs/guides/zh-CN/` | 简体中文 | Complete (4 guides + index) — [open](zh-CN/README.md) |
| Other guide languages | — | Translations welcome — add `docs/guides/<lang>/` and link it here |

## How to add or improve a translation

1. Open an issue with the `translation` label (or comment on an existing translation issue) so nobody duplicates the work.
2. Copy the source file, e.g. `README.md` → `README.pt-BR.md`, or add a guide translation under `docs/guides/<lang>/`.
3. Translate the human text, keep:
   - Markdown structure and heading hierarchy
   - all links, URLs, template names, filenames, and badge image URLs unchanged
   - the language switcher row in native names
4. In translated READMEs, keep the brand name “OpenSourceAid” and the tier names understandable; parenthesized English tier names are fine.
5. Open a PR. A native or fluent reviewer will comment if possible; the maintainer merges when it reads naturally.
6. Register the translation with the [contribution form](../../../../issues/new?template=contribution.yml) — it counts as a verified delivery (`kind: "translation"`).

## Notes

- Machine translation is acceptable as a first draft if you review it for natural phrasing and correct terminology.
- Outdated translations are still better than none; note the source date if you cannot update immediately.
- To propose a new README language, add the file and update the language switcher in every README. Nine languages are the current set; adding more is welcome.
