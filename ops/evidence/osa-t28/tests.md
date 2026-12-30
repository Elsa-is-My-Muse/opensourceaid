# osa-t28 — independent testing/verification (EVerest/EVerest issue #3726)

- **Repository:** `G:/test/work/upstream/EVerest`, branch `osa/osa-t28`
- **Verified commit:** `9e490ddbcb086a60cf34acf225d0e174e0452382` (`fix(ocpp): reject SupplyVoltage <= 0 and guard W/A conversion`), parent `2e51a3fea400d441b2f2ab600f0e2932252d8f8d`
- **Verifier run (UTC):** 2026-12-30T20:17Z – 2026-12-30T20:47Z (local 2026-12-31 04:17–04:47 +0800)
- **Verdict: PASS**

## 1. Repository and issue pre-checks

- `git status --porcelain` → empty (clean tree) before and after verification.
- `git rev-parse HEAD` → `9e490ddbcb086a60cf34acf225d0e174e0452382` (matches). Parent commit `2e51a3f` matches dev report.
- Issue #3726 via `gh api repos/EVerest/EVerest/issues/3726`: `state=open`, `assignees=[]`, `comments=0`, `labels=[]`, `updated_at=2026-12-29T16:03:54Z` — unchanged since dev report.
- Competing PR check:
  - `search/issues q='repo:EVerest/EVerest is:pr is:open 3726'` → `total_count=0`.
  - `search/issues q='repo:EVerest/EVerest is:pr is:open SupplyVoltage'` → no results.
  - Open PR list (100 recent open PRs) reviewed: no PR addresses `SupplyVoltage` validation or #3726.
  - Note: PR **#3729** ("fix(ocpp): correct findings of the OCPP conformance test cases", opened 2026-12-30T15:53:29Z, i.e. before the dev report's last check but after its list) touches `v16/charge_point_configuration.cpp` and `v16/charge_point_configuration_devicemodel.cpp`, but its 13 findings (AuthorizationKey hex, network profile password, monitoring reports, reservation, display message, etc.) do **not** cover SupplyVoltage / #3726. Not a competing PR; only a review-time rebase/merge-conflict consideration.

## 2. Diff / commit message inspection

- Commit `9e490dd`, 7 files, +87/-6, no new files:
  - `lib/everest/ocpp/config/common/component_config/standardized/SmartChargingCtrlr.json`: `minLimit` 0 → 1.
  - `lib/everest/ocpp/config/v16/profile_schemas/Internal.json`: `SupplyVoltage` `minimum` 0 → 1.
  - `lib/everest/ocpp/lib/ocpp/v16/charge_point_configuration.cpp`: `set("SupplyVoltage", ...)` rejects `not valid or _value < 1`.
  - `lib/everest/ocpp/lib/ocpp/v16/charge_point_configuration_devicemodel.cpp`: `setInternalSupplyVoltage()` returns `UnknownVariable` when variable absent, `Rejected` when not a positive integer or `< 1`; delegates to existing `set_value_check`.
  - `lib/everest/ocpp/lib/ocpp/v16/profile.cpp`: `convert_intermediate_into_schedule()` warns on `supply_voltage <= 0`, computes `transform_valid = transform_value > 0.0F`, guards both W→A and A→W conversions with it, and substitutes `default_limit` when the `FLT_MAX` sentinel survives; direct-unit paths unchanged.
  - `tests/lib/ocpp/v16/v2config/test_internal.cpp`: extends `Config/Configuration.SupplyVoltage` (sql + json backends) with `"0"`, `"-1"`, `"not-a-number"` → `Rejected` and value unchanged, `"240"` → `Accepted`; adds `SupplyVoltageSchema.ZeroIsRejectedOnLoad`.
  - `tests/lib/ocpp/v16/profile_testsC.cpp`: adds `NonPositiveSupplyVoltageUsesDefaultLimit` (W→A 11000 W @ 0 V → 48 A default; A→W 16 A @ 0 V → 33120 W default; `periodTransformed=false`) and `NegativeSupplyVoltageKeepsDirectUnitLimit` (-230 V keeps direct-unit 16 A / 11000 W with stack levels unchanged).
- Commit message follows Conventional Commits style, explains root cause and fix, lists tests, and carries `Signed-off-by` (DCO) and `Co-Authored-By: Claude Code`. No secrets in diff.
- Test assertions are meaningful (they check the exact issue symptoms, not tautologies).

## 3. Build and test environment (WSL2 Ubuntu 22.04)

Reused the dev report's prepared environment (no sudo, local deps under `~/local-t28`, `~/deps-t28`, `~/osa-t28-build`, `everest-cmake` at `G:/test/work/upstream/everest-cmake`). `CMakeCache.txt` confirms `CMAKE_HOME_DIRECTORY=/mnt/g/test/work/upstream/EVerest`, `EVEREST_PACKAGES=base;ocpp`, `CMAKE_BUILD_TYPE=Debug`.

- `cmake --build ~/osa-t28-build --target libocpp_unit_tests -j 12` → `ninja: no work to do` (build is up to date with commit `9e490dd`).
- Run from `~/osa-t28-build/lib/everest/ocpp/tests` with `LD_LIBRARY_PATH=$HOME/local-t28/usr/lib/x86_64-linux-gnu`.

## 4. Test results on HEAD (`9e490dd`)

| Suite | Filter | Result |
|---|---|---|
| Focused | `Config/Configuration.SupplyVoltage/*:SupplyVoltageSchema.*:ConvertIntermediateIntoSchedule.*` | **5 tests from 3 suites: 5 passed, 0 failed** (32–39 ms, exit 0) |
| Broader | `Config/Configuration.*:Config/ConfigurationFull.*:ProfileTestsA.*:ProfileTestsB.*:ProfileTestsC.*:ConvertIntermediateIntoSchedule.*:SupplyVoltageSchema.*` | **371 ran: 368 passed, 3 skipped, 0 failed** (3.1 s, exit 0) |
| Composite | `CompositeScheduleTestFixture.*` | **25 ran: 24 passed, 1 skipped, 0 failed** (0.24 s, exit 0) |
| Full | `libocpp_unit_tests` (all) | **2180 tests from 159 suites: 2171 passed, 9 skipped, 0 failed** (306.5 s, exit 0) |

Numbers match the dev report exactly. Skipped tests are pre-existing `GTEST_SKIP()`:
`Config/Configuration.CustomDisplayCostAndPriceSetAcceptedWhenWritable/1`, `Config/Configuration.AllowChargingProfileWithoutStartSchedule/0` and `/1`, `CompositeScheduleTestFixture.NoGapsWithSequentialProfiles`, `ChargepointTestFixture.ClearAllProfilesWithFilter__AllOptionalsEmpty__ReturnsFalse`, `DatabaseTest.test_insert_and_get_profiles`, `ChargePointFunctionalityTestFixtureV2.K05FR05_...`, `K05FR04_...`, `K02FR05_...` (full-suite log).

## 5. Red-baseline verification (independent, temp copy — repo untouched)

- Created `~/osa-t28-baseline-src` from `git archive HEAD` (so it includes the **new tests**) and overwrote the 5 source/schema files with `git show 2e51a3f:<path>` (parent baseline sources; verified `profile.cpp` differs). The repository itself was not modified.
- Configured a separate `~/osa-t28-baseline-build` with the exact dev-report configure command (`EVEREST_PACKAGES=base;ocpp`, `EVEREST_TEST_PACKAGES=ocpp`, Debug, same CPM sources). Configure OK. Build was started with `-j 12` but the WSL VM became unresponsive near step 453/468 (9.7 GiB RAM; a `wsl --shutdown` was needed); resumed from the same build dir with `-j 4` → `[15/15] Linking CXX executable` and `BUILD_RC=0`.
- Focused filter on baseline binary: **5 tests from 3 suites: 0 passed, 5 failed** (exit 1). Observed failures reproduce issue #3726 exactly:
  - `SupplyVoltageSchema.ZeroIsRejectedOnLoad`: constructor "throws nothing" (schema accepted `SupplyVoltage=0`).
  - `ConvertIntermediateIntoSchedule.NonPositiveSupplyVoltageUsesDefaultLimit`: W→A limit **`3.40282347e+38` (FLT_MAX)** vs 48; A→W limit **`0`** vs 33120, `periodTransformed=true` vs false.
  - `ConvertIntermediateIntoSchedule.NegativeSupplyVoltageKeepsDirectUnitLimit`: limit **`-15.942029`** vs 16 (W→A) and **`-11040`** vs 11000 (A→W), `periodTransformed=true` vs false, wrong stack levels.
  - `Config/Configuration.SupplyVoltage/0` ("sql") and `/1` ("json"): `set("SupplyVoltage","0")` returned **`Accepted`** (and stored 0) instead of `Rejected`; `"-1"`/`"not-a-number"` also not rejected as expected.
- Re-ran the focused filter on the HEAD binary afterwards: **5/5 passed**.

## 6. Cleanup and constraints

- Removed `~/osa-t28-baseline-src`, `~/osa-t28-baseline-build` and `/tmp/osa-t28-*.log` created during verification. The dev's `~/osa-t28-build` was left in place.
- No tracked edits, commits, pushes, PRs, comments, labels or assignments were made. `git status --porcelain` is empty and HEAD is still `9e490dd`.
- Only file written: `G:/test/opensourceaid/ops/evidence/osa-t28/tests.md`.

## 7. Notes / residual risks

- Verification is unit-level in a partial build (`base;ocpp`, Debug, local Ubuntu 22.04 toolchain and codeload dependency sources), consistent with the dev report; no OCPPmulti/SIL end-to-end run and no CI-container/clang-tidy/format check was attempted here.
- WSL transient unresponsiveness during a `-j 12` Debug build was an environment/resource issue, not a code issue; recovery was clean and all HEAD results were re-confirmed after restart.
- PR #3729 (open, unrelated scope) modifies two of the same v16 source files; merge-conflict/rebase may need attention when this fix becomes a PR.
