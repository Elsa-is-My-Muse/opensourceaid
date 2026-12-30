# Approval checklist — osa-t10

**Status: SUBMITTED — PR https://github.com/cantools/cantools/pull/1042 opened 2026-12-30 (owner approved all operations).**

| Field | Value |
| --- | --- |
| Upstream repo | cantools/cantools |
| Upstream issue | https://github.com/cantools/cantools/issues/782 |
| Task | osa-t10 — Decouple CAN C-source generator tests from full-file comparison |
| Branch / commit | `osa/osa-t10` at `aa919c1` (base `3e8712d`), local clone `G:\test\work\upstream\cantools`; fork branch `Elsa-is-My-Muse:test/decouple-c-source-tests` |
| Diff scope | `tests/test_command_line.py` (+1282/-109) — 1 file |
| Developer | developer-2 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 REQUEST CHANGES (6 findings), round 2 REQUEST CHANGES (3 medium + 1 low), round 3: **APPROVE** on `aa919c1` (`ops/evidence/osa-t10/review-round3.md`) |
| Upstream PR | https://github.com/cantools/cantools/pull/1042 (OPEN) |
| Test evidence | `ops/evidence/osa-t10/tests.md`, `tests-round2.md`, `tests-round3.md`, `dev-report.md` |

## Summary of the patch

- Replaced all 20 `assert_files_equal` full-file comparisons across nine `generate_c_source` tests with structural assertions over normalized generated C: guard pairing/bounds, includes, frame/length/type/cycle-time/message/signal macros with exact values, struct members and raw types (bit-fields, excluded messages), pack/unpack/init and per-signal functions with types, short-buffer `-EINVAL` control flow, option combinations (`--no-floating-point-numbers`, `--use-float`, `--no-exact-integers`, `--node`, `--use-round`), and fuzzer entry/helpers/makefile/sanitizer checks.
- Working-directory test uses an isolated temp directory with `contextlib.chdir` and omits `-o` to test default destination safely; kept `tests/files/c_source/*` because `README.rst` links them as docs.

## Verification

- Final commit `aa919c1`: targeted 63 passed; full pytest 899 passed, 27 skipped; ruff clean; `git diff --check` clean (round-3 independent tester).
- Not run locally: `tox -e codegen`, mypy, non-Windows; CI will run them.

## AI / contribution policy check

- Repository has no CONTRIBUTING/AI policy or PR template; issue #782 is open, unassigned, with no competing PR. PR discloses AI assistance and human ownership.

## Follow-up

- Track https://github.com/cantools/cantools/pull/1042 for maintainer feedback; update `data/contributions.json` status when merged/closed.
