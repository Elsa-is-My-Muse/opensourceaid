# osa-t28 EVerest/libocpp #3726 — PR material draft (for human review)

> **EVerest policy note:** `AGENTS.md` / `contributing.rst` require the contribution to
> be reviewed and verified by a human and the PR description to be written by the human
> contributor. This file is only a technical draft/summary for the human to rewrite and
> submit. Branch is pushed to `Elsa-is-My-Muse/everest-core:fix/supply-voltage-zero`
> (commit `9e490ddb`), not yet opened as a PR.

- Upstream: EVerest/EVerest (repo fork is `Elsa-is-My-Muse/everest-core`)
- Issue: https://github.com/EVerest/EVerest/issues/3726
- Branch: `fix/supply-voltage-zero` at `9e490ddb`, DCO `Signed-off-by` present
- Diff: see local clone `G:\test\work\upstream\EVerest` (v16 config backends/schemas +
  `lib/everest/ocpp/lib/ocpp/v16/profile.cpp` guard + focused tests)

## Technical summary (draft)

- Reject `SupplyVoltage <= 0` during OCPP 1.6 `ChangeConfiguration` in both configuration
  backends and profile schemas.
- Defensively guard `supply_voltage <= 0` in `convert_intermediate_into_schedule()` so
  power/current conversion cannot divide by zero and produce `FLT_MAX`/`0 W`.
- Tests fail on baseline with the reported symptoms and pass with the fix.

## Verification

- WSL Ubuntu 22.04, base+ocpp build:
  - focused tests 5/5
  - broader tests 368 passed / 3 skipped
  - composite tests 24 passed / 1 skipped
  - full `libocpp_unit_tests`: 2171 passed / 9 skipped / 0 failed
- Baseline parent source fails all 5 focused tests with exact issue symptoms.
- Independent review: Codex APPROVE (`ops/evidence/osa-t28/review.md`); tests PASS
  (`ops/evidence/osa-t28/tests.md`).

## Human checklist before opening PR

- [ ] Read and understand the diff and tests (`ops/evidence/osa-t28/dev-report.md`)
- [ ] Write the final PR description yourself per EVerest contributing/AI policy
- [ ] Confirm DCO sign-off and Git identity
- [ ] Check overlap with PR #3729 (touches two same v16 files, unrelated conformance)
- [ ] Open PR against `main`, then update `data/contributions.json`
