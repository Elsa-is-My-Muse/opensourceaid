# Approval checklist — osa-t11

**Status: AWAITING OWNER APPROVAL — Codex APPROVE on `589acb1`. Do NOT submit until the owner approves.**

| Field | Value |
| --- | --- |
| Upstream repo | pylessard/python-udsoncan |
| Upstream issues | https://github.com/pylessard/python-udsoncan/issues/321 and https://github.com/pylessard/python-udsoncan/issues/322 |
| Task | osa-t11 — UDS `Response` code classification: unknown negative codes treated as positive (#321) and 0x00 accepted in a negative response (#322) |
| Branch / commit | `osa/osa-t11` at `589acb1` (base `2af93f3`), local clone `G:\test\work\upstream\udsoncan` |
| Diff scope | `udsoncan/Response.py` (+7/-2), `test/test_response.py` (+34), `test/client/test_client.py` (+16) — 3 files, 57 insertions / 2 deletions |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: **APPROVE** (`ops/evidence/osa-t11/review.md`) |
| Test evidence | `ops/evidence/osa-t11/tests.md` |

## Proposed PR

- Title: `fix: classify only 0x00 as positive and reject it in negative responses`
- Body (draft):
  - `Fixes #321`
  - `Fixes #322`
  - Problem 1 (#321): `Response(service, code)` set `positive = True` for every code not listed in
    `ResponseCode`, so vehicle-manufacturer-specific negative codes (e.g. 0xF1) produced a positive payload
    (`0x54`) instead of a negative response (`7F 14 F1`); a client/server built on `Response` reported success
    despite refusing a request. `Response.positive` is documented as "True if the response code is 0".
  - Problem 2 (#322): `Response.from_payload()` accepted `7F xx 00` as valid (`valid=True`, `positive=False`,
    `code_name=PositiveResponse`), so clients raised `NegativeResponseException` instead of
    `InvalidResponseException`.
  - Change: `Response.__init__` sets `positive = (code == Response.Code.PositiveResponse)`;
    `from_payload()` marks a negative response with code `0x00` invalid with a clear `invalid_reason`.
  - Tests: 9-code positivity matrix, unknown negative payload/parse, `7F xx 00` invalid, client raises
    `InvalidResponseException` for `7F 3E 00`, and server-side `Response(TesterPresent, 0xF1)` raises
    `NegativeResponseException` with code 0xF1 on the client.
  - Disclosure: developed with AI assistance (Claude Code) under human review; the owner is accountable for
    the change and will answer review comments.

## Verification summary

- `python -m unittest discover -s test`: 960 tests OK (skipped=8; same platform skips as base 954 tests).
- `python -m unittest test.client.test_client`: 20 tests OK.
- Base `2af93f3` with the new tests: 8 failures in `test_response.py` and 2 client test errors (wrong exception).
- Codex independently checked all 256 response-code bytes, 288 client combinations (standard versions,
  suppression modes, exception switches), pending 0x78 handling, wrong service IDs and malformed frames.

## AI / contribution policy check

- No `CONTRIBUTING.md`, `AGENTS.md` or PR template in the repository; no AI/assignment rule found.
- Recent community PRs (#311–#319) were reviewed/merged by the maintainer (`pylessard`).

## Prerequisite before submission (owner action)

1. Re-check that reporter `sbondorf` (filed both issues today with suggested fixes) has not opened a PR and that
   neither issue has been claimed/assigned — as of 2026-12-30 there is no linked PR. If the reporter opens a PR
   first, abandon this branch and record the task as cancelled (do not duplicate).
2. Confirm whether the owner prefers one PR with both `Fixes` lines or two separate PRs per issue; the single
   commit can be split if needed.
3. Push to the owner's fork and open the PR with the draft body; record as `open` in `data/contributions.json` only
   after submission.

## Residual risks / not verified

- No CAN hardware or ISO-TP socket testing (the skipped `test_connection.py` tests behave as on base).
- `ResponseCode.is_negative()` still returns False for unlisted codes (existing API semantics kept; reviewer's
  optional note suggests a clarifying comment). Callers should not infer positivity by negating it.
- Reviewer's optional follow-up: an explicit `clear_dtc()` regression test in addition to the TesterPresent
  client tests (the path was verified independently).
