# Approval checklist — osa-t01

**Status: AWAITING CODEX RE-REVIEW + OWNER APPROVAL — do NOT submit yet.**

| Field | Value |
| --- | --- |
| Upstream repo | pylessard/python-can-isotp |
| Upstream issue | https://github.com/pylessard/python-can-isotp/issues/146 |
| Task | osa-t01 — `recv()` timeout must not expire in the middle of an ISO-TP reception |
| Branch / commit | `osa/osa-t01` at `d35b180` (base `762a7ff`), local clone `G:\test\work\upstream\python-can-isotp` |
| Diff scope | `isotp/protocol.py` (+99/-19), `test/test_transport_layer.py` (+365) — 2 files, 464 insertions / 19 deletions |
| Developer | developer-1 (Claude, deepseek-flash[1m]) |
| Independent review | Codex `gpt-6.3-astra`: round 1 and round 2 REQUEST_CHANGES, all findings fixed; rounds 1–3: REQUEST_CHANGES (all findings addressed); round 4 re-review dispatched — see `ops/evidence/osa-t01/review.md` |
| Test evidence | `ops/evidence/osa-t01/tests.md`, `ops/evidence/osa-t01/resolution.md` |

## Proposed PR

- Title: `fix: keep recv() waiting while an IsoTP reception is in progress`
- Body (draft):
  - Links `Fixes #146`.
  - Problem: `recv(block=True, timeout=t)` returned `None` as soon as `t` elapsed, even when a multi-frame ISO-TP message was still being received (e.g. a large response taking longer than `t`). Callers polling with a short timeout lost the response.
  - Change: on a started `TransportLayer`/`CanStack`, if the timeout expires while a multi-frame reception is active, keep waiting until that reception completes (payload returned), aborts (`None`), or is replaced by another First Frame / interrupting single frame (return `None`, leave the new message for the next read). Payloads are tagged with the reception id that produced them so a wait only consumes its own reception's payload. Manual mode (no background thread) keeps the original finite timeout.
  - Tests: timeout does not abort an ongoing reception; abort returns `None`; normal completion followed back-to-back by a new reception returns A then B; replacement transfer and interrupting single frame are left for the next read; manual mode with `timeout=0` and `0.01` stays finite; reader threads have bounded joins.
  - Use case: firmware flashing over UDS/ISO-TP where a long response arrives in a 1.5 s transfer but the caller uses a 1 s `recv` timeout (see issue #146).
  - Disclosure: developed with AI assistance (Claude Code); a human owns and will answer review comments.

## Verification summary

- `python -m unittest test.test_transport_layer -v`: 24 tests OK (3 consecutive full runs).
- `python -m unittest discover -s test -t .`: 179 tests OK (skipped=31: pre-existing Windows/socketcan skips).
- New regression tests fail against the previous amended commits (`10dc1d7`, `63fcff4`) and against base `762a7ff`.
- Line endings: CRLF preserved on both sides; `git diff --check` clean with `core.whitespace=cr-at-eol`.

## AI / contribution policy check

- Repository has no `CONTRIBUTING.md`, `AGENTS.md` or PR template; README and workflows contain no assignment or AI rule. PRs are accepted directly from contributors.

## Prerequisite before submission (owner action)

1. Optional but recommended: post a short note in #146 saying the owner will submit a fix (this is an upstream comment — requires owner approval and must be sent by the owner).
2. Push the branch to the owner's fork and open the PR with the draft body; record as `open` in `data/contributions.json` only after submission.

## Residual risks / not verified

- No physical CAN hardware or Linux `vcan0` testing; tests use in-process stacks.
- Behaviour choice: a wait that was interrupted by a *replacement* transfer returns `None` rather than following the new transfer; documented in the docstring. Maintainer may prefer different semantics (e.g. an opt-in parameter); be ready to discuss in review.
- `isotp.socket` (kernel ISO-TP) path unchanged.
