# Test evidence — osa-t03 — modelcontextprotocol/python-sdk #4132

- Task: osa-t03 — "Validate tool output schema for tools beyond tools/list page 1 (#4132)"
- Developer: developer-3 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/modelcontextprotocol/python-sdk/issues/4132
- Branch: `osa/osa-t03` commit `beee5da` (base `528341b`)
- Date: 2026-12-30
- Environment: Windows 11, Python via `uv run --frozen` (workspace `.venv`, pytest 9.1.1)

## Change summary

`src/mcp/client/session.py`:
- `validate_tool_result()` on an output-schema cache miss now walks `tools/list` pages with the
  returned `next_cursor` until the tool is found or the listing ends, bounded by
  `_TOOL_LISTING_PAGE_CAP = 100` (same bound style as `Client._relist_tool`).
- `_absorb_tool_listing(complete=False)` semantics for cursor pages are unchanged; the schema is cached
  after the walk, so later calls do not re-list.

`tests/client/test_output_schema_validation.py`:
- `test_tool_listed_on_a_later_page_has_its_output_schema_validated` (page 1 -> empty page 2 -> page 3 with the tool;
  asserts the invalid structured content is rejected, cursors requested are `[None, "page-2", "page-3"]`,
  and a second call does not list again)
- `test_tool_missing_from_every_page_is_left_unvalidated`
- `test_tool_lookup_stops_at_the_page_cap` (monkeypatches the cap to 2)

## Reproduction before the fix

With `src/mcp/client/session.py` reverted to base:

```
$ uv run --frozen pytest tests/client/test_output_schema_validation.py -k "later_page or every_page or page_cap"
Failed: DID NOT RAISE RuntimeError   (the invalid result from the page-2 tool was accepted)
```

## After the fix

```
$ uv run --frozen pytest tests/client/test_output_schema_validation.py -q -p no:pretty --no-header
16 passed in 1.64s

$ uv run --frozen pytest tests/client/test_session_promotions.py tests/client/test_list_methods_cursor.py tests/client/test_client_caching.py tests/client/test_output_schema_validation.py -q
96 passed in 1.35s
```

Lint/format:

```
$ uv run --frozen ruff format --check src/mcp/client/session.py tests/client/test_output_schema_validation.py
2 files already formatted
$ uv run --frozen ruff check src/mcp/client/session.py tests/client/test_output_schema_validation.py
All checks passed!
```

Full suite: see the final "Full suite result" note appended after `scripts/test` completed.

## Upstream policy note

`CONTRIBUTING.md` / `AGENTS.md`: PRs not linked to an issue assigned to their author are closed
automatically; AI-assisted contributions are allowed when a person is accountable and discloses it.
Issue #4132 is currently unassigned, and the reporter has first call if they want to fix it, so the
owner must coordinate assignment before submitting. Coverage gate is 100% (branch coverage) in CI.

## Not verified

- Full suite result recorded separately below once `scripts/test` finished (needs 100% coverage check).
