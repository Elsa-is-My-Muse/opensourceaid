# Approval checklist — osa-t15

**Status: SUBMITTED — PR https://github.com/Unidata/MetPy/pull/4264 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | Unidata/MetPy |
| Upstream issue | https://github.com/Unidata/MetPy/issues/2463 |
| Task | osa-t15 — Add linear path_type option to cross_section |
| Branch / commit | `osa/osa-t15` at `a91b4b1` (parent `a218f52`; base `db46823`), local clone `G:\test\work\upstream\MetPy`; fork branch `Elsa-is-My-Muse:feat/linear-cross-section-path` |
| Diff scope | `src/metpy/interpolate/slices.py` (+107/-23), `tests/interpolate/test_slices.py` (+181) — 2 files, 288 insertions / 23 deletions |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (inferred linear steps=1 dropped endpoint), round 2: **APPROVE** on `a91b4b1` (`ops/evidence/osa-t15/review-round2.md`) |
| Upstream PR | https://github.com/Unidata/MetPy/pull/4264 (OPEN) |
| Test evidence | `ops/evidence/osa-t15/tests.md`, `ops/evidence/osa-t15/dev-report.md` |

## Summary of the patch

- Adds `path_type` to `cross_section()`: default `'geodesic'` unchanged; new `'linear'` samples a straight line in native `(x, y)` / `(lon, lat)` coordinates without requiring a CRS.
- `steps=None` default: geodesic still resolves to 100; linear infers count from grid coordinates, clamped to at least 2 for distinct endpoints (fix from review), with 100 fallback when no grid coordinate is spanned; explicit steps honored.
- Invalid `path_type` validated before `Dataset` mapping; docstring documents endpoint/unit semantics.

## Verification

- `pytest tests/interpolate/test_slices.py -q`: 26 passed.
- `pytest tests/interpolate -q` (before round-2 clamp): 123 passed; after clamp: 127 passed (dev report).
- `tests/calc/test_cross_sections.py` + thermo cross-section: 12 passed, 2 pre-existing xarray/pint attrs failures reproduced unchanged on base.
- `ruff check` clean; `git diff --check` clean. Windows 11 / Python 3.13 only; full suite not run locally.

## AI / contribution policy check

- MetPy CONTRIBUTING encourages tackling `good first issue` work and has no AI prohibition; CLA is handled automatically on PR submission. PR discloses AI assistance and human ownership.

## Follow-up

- Track https://github.com/Unidata/MetPy/pull/4264 for maintainer feedback/CLA; update `data/contributions.json` status when merged/closed.
