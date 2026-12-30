# Approval checklist — osa-t16

**Status: SUBMITTED — PR https://github.com/cduck/drawsvg/pull/160 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | cduck/drawsvg |
| Upstream issue | https://github.com/cduck/drawsvg/issues/16 |
| Task | osa-t16 — Transparent gifs: opt-in `gif_transparency` / `gif_alpha_threshold` for `save_video` |
| Branch / commit | `osa/osa-t16` at `97e33dd` (base `eadf725`), local clone `G:\test\work\upstream\drawsvg`; fork branch `Elsa-is-My-Muse:feat/transparent-gif` |
| Diff scope | `drawsvg/video.py` (+204/-4), `setup.py` (+3), `test/test_gif_transparency.py` (+340) — 3 files, 543 insertions / 4 deletions |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: rounds 1–2 REQUEST_CHANGES (all fixed); round 3: **APPROVE** (`ops/evidence/osa-t16/review.md`) |
| Upstream PR | https://github.com/cduck/drawsvg/pull/160 (OPEN) |
| Test evidence | `ops/evidence/osa-t16/tests.md`, `ops/evidence/osa-t16/dev-report.md` |

## Summary of the patch

- `save_video` accepts `gif_transparency=False` and `gif_alpha_threshold=None`; transparent mode converts frames to a 255-color adaptive palette, maps transparent pixels (alpha == 0, or alpha < threshold when set) to index 255, pads the RGB palette to 256 entries, assigns distinct unused sentinel colors at index 255, saves with `disposal=2`, `optimize=False`, background index 255 and duration converted from seconds to milliseconds.
- Non-GIF targets and overrides of reserved Pillow options (`transparency`, `palette`, `background`) raise `ValueError`; default non-transparent path still uses ImageIO unchanged.
- `setup.py` adds `Pillow>=8.3.2` to `raster` and `all` extras; base install is unchanged.
- Tests cover array/file-like frames, strict 127/128 boundary, ImageIO dispatch spy, palette padding, single-header opaque→blank→opaque sequence, background index 255, reserved options, and CairoSVG drawing integration.

## Verification

- Python 3.13 / Pillow 13.0.0: 11 passed; Python 3.10 / Pillow 8.3.2: 11 passed; `git diff --check` clean.
- Windows 11 only; browser/third-party decoder playback and Pillow <8.3.2 were not tested (8.3.2 is the new minimum).

## AI / contribution policy check

- Repository has no CONTRIBUTING/AI policy or PR template; maintainer comments on #16 say the approach is a good starting point and welcome a contribution. PR discloses AI assistance and human ownership.

## Follow-up

- Track https://github.com/cduck/drawsvg/pull/160 for maintainer feedback; update `data/contributions.json` status when merged/closed.
