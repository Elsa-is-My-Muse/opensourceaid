# osa-t28 — EVerest/EVerest issue #3726 development report

- **Task:** osa-t28 — `[libocpp][OCPP 1.6] ChangeConfiguration accepts SupplyVoltage=0, causing FLT_MAX (W->A) and 0 W (A->W) in GetCompositeSchedule`
- **Repository:** https://github.com/EVerest/EVerest (Apache-2.0), default branch `main`
- **Clone:** `G:/test/work/upstream/EVerest` (shallow, `--depth 1 --branch main`) at `2e51a3fea400d441b2f2ab600f0e2932252d8f8d` (2026-12-27, the commit named in the issue)
- **Branch:** `osa/osa-t28` (local only, **not pushed**)
- **Commit:** `9e490ddbcb086a60cf34acf225d0e174e0452382` — `fix(ocpp): reject SupplyVoltage <= 0 and guard W/A conversion`
  - `Signed-off-by: elsa <chenkanghao001@outlook.com>` (DCO) and `Co-Authored-By: Claude Code <noreply@anthropic.com>`
- **Work completed (UTC):** 2026-12-30T18:44Z – 2026-12-30T20:16Z
- **Upstream writes:** none (no comments, labels, assignments, pushes, or PRs)
- **Deliverable:** this report; supporting logs in `G:/test/opensourceaid/ops/evidence/osa-t28/logs/`

## 1. Scout report and pre-flight verification

- Scout reference: `G:/test/opensourceaid/ops/evidence/scout-next-candidates-2.md` proposal #4 (EVerest/EVerest #3726).
- Issue: https://github.com/EVerest/EVerest/issues/3726 (author `andcaspe`, created 2026-12-29T16:03:54Z).
- **Issue state at task start and re-checked at 2026-12-30T19:57:43Z:**
  - `state=open`, `assignees=[]`, `comments=0`, `labels=[]`, `updated_at=2026-12-29T16:03:54Z`
  - Timeline events: only `added_to_project_v2` and `project_v2_item_status_changed` from `github-project-automation[bot]`; **no** `cross-referenced`, `assigned`, or `connected` events (queried count = 0).
- **Competing PR check (open PRs, GitHub search API):**
  - `repo:EVerest/EVerest is:pr is:open SupplyVoltage OR "composite schedule"` → `#3716` (carrollco, 2026-12-24, "fix(ocpp): keep composite schedule periods that differ only on phase L2 or L3"), `#3109` (oko256, Secondary OCPP connections), `#3402` (Fred-Ramos, EvseManager ISO 15118-20 pause). None validates `SupplyVoltage` or rejects `<= 0`.
  - `repo:EVerest/EVerest is:pr is:open charging_profile OR "charging profile"` → `#3402`, `#3686`, `#3716`. None addresses SupplyVoltage validation.
  - `repo:EVerest/EVerest is:pr is:open 3726` → `total_count=0`.
  - PR `#3716` files (`gh api repos/EVerest/EVerest/pulls/3716/files`): only `lib/everest/ocpp/lib/ocpp/v2/profile.cpp`, `tests/lib/ocpp/v2/test_profile.cpp`, and v2/v21 test fixtures — **no textual overlap** with the v1.6 `lib/everest/ocpp/lib/ocpp/v16/profile.cpp` change here.
- **Repo meta:** `archived=false`, default branch `main`, pushed 2026-12-30T17:53:44Z, 328 open issues, Apache-2.0.
- **Pre-flight result: clean (open, unassigned, 0 comments, no competing PR); proceeded.**

## 2. Policy verification (AGENTS.md, contributing.rst, PR template)

Read `AGENTS.md`, `CLAUDE.md`, `docs/source/project/contributing.rst`, `.github/pull_request_template.md`, `.github/workflows/job_dco-check.yaml`.

- **License/AI policy:** Apache-2.0; `contributing.rst` §"AI-generated Contributions" aligns with the Linux Foundation's generative-AI guidance: "Every contribution must be reviewed and verified by a human contributor prior to submission." "The contributions must be made by a human who is responsible for the quality and correctness of their submission. All submitted code must be fully understood by the contributor…"
- **DCO:** every commit must carry a `Signed-off-by` (enforced by `job_dco-check.yaml` via `dco-check --default-branch main`); done.
- **No CLA, no assignment gate.** Bugs do not require a `Ready`-status issue; feature PRs do. PRs auto-labelled from Conventional Commit title (`fix(ocpp): …` used).
- **Human review note (required before any upstream submission):**
  - This branch is local and unpushed. A human contributor must review, understand, and verify every change, write the PR description themselves (the PR template says AI-generated descriptions can be hard for humans to read; the checklist is the human submitter's statement and its boxes were **not** ticked anywhere here), and perform the push/PR. The template requires `Why`, `What`, `How was this tested`, `Checklist` in order.
  - Per `AGENTS.md`: new files would need `// SPDX-License-Identifier: Apache-2.0` / `// Copyright Pionix GmbH and Contributors to EVerest` (no new files were added; no copyright years touched); format changed C++ before proposing (done, see §5); PR description should link issue #3726 and mention the backport decision (author cannot set labels; say whether it affects a stable release).
  - No upstream comments, pushes or PRs were made.

## 3. Root cause and fix

Root cause confirmed on `2e51a3f`:
- `ocpp::is_positive_integer()` (`lib/everest/ocpp/lib/ocpp/common/utils.cpp:42`) rejects only `< 0`; `"0"` is valid. Both OCPP 1.6 configuration backends therefore accept `ChangeConfiguration SupplyVoltage=0`:
  - `ChargePointConfiguration::set("SupplyVoltage", ...)` (JSON config) — `lib/everest/ocpp/lib/ocpp/v16/charge_point_configuration.cpp:4227`.
  - `ChargePointConfigurationDeviceModel::setInternalSupplyVoltage()` (device-model config; this is what `modules/EVSE/OCPPmulti` OCPP 1.6 uses via `charge_point_config_factory_v16.cpp:201`) — `charge_point_configuration_devicemodel.cpp:760`.
  - Schemas declared `minimum: 0` (`config/v16/profile_schemas/Internal.json:245`, referenced by `Config.json`) and `minLimit: 0` (`config/common/component_config/standardized/SmartChargingCtrlr.json:237`).
- `convert_intermediate_into_schedule()` in `lib/everest/ocpp/lib/ocpp/v16/profile.cpp:666` computed `transform_value = supply_voltage * numberPhases`; with `0` (or negative) it divided power limits by `0`/negative (W→A: `inf` could not beat the `FLT_MAX` sentinel, so `limit = FLT_MAX`; negative voltage produced a negative converted limit overriding a valid current limit) and multiplied current limits by `0`/negative (A→W: `0 W`).

### Changed files (commit `9e490dd`, 7 files, +87/-6)

| File | Change |
|---|---|
| `lib/everest/ocpp/lib/ocpp/v16/charge_point_configuration.cpp` | `SupplyVoltage` branch of `set()` rejects `not valid or _value < 1` (`is_positive_integer` accepts 0; schema declares minimum 1). |
| `lib/everest/ocpp/lib/ocpp/v16/charge_point_configuration_devicemodel.cpp` | `setInternalSupplyVoltage()` returns `UnknownVariable` when the key is absent, `Rejected` when `not isPositiveInteger(value) or std::stoi(value) < 1` (mirrors existing `SwitchSecurityProfileConnectionTimeout` pattern), then `set_value_check` without a failing-value check that would map to `UnknownVariable`/`NotSupported`. |
| `lib/everest/ocpp/lib/ocpp/v16/profile.cpp` | `convert_intermediate_into_schedule()` logs a warning once when `supply_voltage <= 0.0F`; computes `transform_valid = transform_value > 0.0F` (also excludes `numberPhases <= 0` and NaN); only performs W↔A conversion when valid; if `period_out.limit` is still the `std::numeric_limits<float>::max()` sentinel after the branch, uses `default_limit` instead. Direct-unit limits (e.g. A limit in A output) are unaffected. |
| `lib/everest/ocpp/config/v16/profile_schemas/Internal.json` | `SupplyVoltage` `"minimum": 0` → `1` (default stays 230). A config JSON loaded by `ChargePointConfiguration` with `SupplyVoltage: 0` is now rejected at schema validation/load. |
| `lib/everest/ocpp/config/common/component_config/standardized/SmartChargingCtrlr.json` | `SupplyVoltage` `"minLimit": 0` → `1` (real `DeviceModel::check_write` enforces minLimit on `set_value`). |
| `lib/everest/ocpp/tests/lib/ocpp/v16/v2config/test_internal.cpp` | Extended `Config/Configuration.SupplyVoltage` (runs both `"sql"` device-model and `"json"` backends) with `"0"`, `"-1"`, `"not-a-number"` → `Rejected` and value unchanged, `"240"` → `Accepted`/stored; added `SupplyVoltageSchema.ZeroIsRejectedOnLoad` (constructing `ChargePointConfiguration` from test `config.json` with `Internal.SupplyVoltage = 0` throws). |
| `lib/everest/ocpp/tests/lib/ocpp/v16/profile_testsC.cpp` | Added `ConvertIntermediateIntoSchedule.NonPositiveSupplyVoltageUsesDefaultLimit` (11000 W → A at 0 V yields default 48 A not FLT_MAX; 16 A → W at 0 V yields default 33120 W not 0 W) and `ConvertIntermediateIntoSchedule.NegativeSupplyVoltageKeepsDirectUnitLimit` (-230 V: direct-unit limits 16 A / 11000 W kept, stack levels/periodTransformed unchanged). |

Minimal change: 3 source files, 2 schema files, 2 test files; no new files/headers, no secrets.

## 4. Build and test environment (WSL2 Ubuntu 22.04)

Host tools: GCC/G++ 11.4.0, CMake 3.22.1, Ninja 1.10.1, Python 3.10.12, 16 cores, 9.7 GiB RAM, OpenSSL 3.0.2 dev present. No sudo; no Boost/SQLite/Python dev headers preinstalled; WSL `git` to `github.com` timed out (Windows git has proxy `127.0.0.1:7890`; `codeload.github.com` and `api.github.com` are reachable from WSL).

Local, non-repo build preparation (all under `/home/elsa`, nothing installed system-wide):
1. Cloned pinned `everest-cmake` at `22049a66a67ced7863a94d8310dd27c31e12618b` (v0.9.0) to `G:/test/work/upstream/everest-cmake` (Windows git, fast).
2. Downloaded `.deb`s with `apt-get download` and extracted with `dpkg-deb -x` into `/home/elsa/local-t28`: `libsqlite3-dev` (+ `libsqlite3.so.0.8.6` copied), Boost 1.74 dev/runtime (`libboost-dev`, `libboost1.74-dev`, `log`, `log_setup`, `program-options`, `thread`, `regex`, `filesystem`, `chrono`, `date-time`, `atomic`, `system`, `serialization`), `libicu-dev`, `python3-dev`, `python3.10-dev`, `libpython3.10-dev`, `python3.10-venv` (24 packages, 28 MB).
3. `edm` 0.8.0 in `~/.local` was too old for the repo (`applications/dependency_manager/CMakeLists.txt` requires ≥0.9.0). Installed in-tree `applications/dependency_manager` 0.9.0: `python3 -m pip install --user --no-build-isolation --no-deps /mnt/g/test/work/upstream/EVerest/applications/dependency_manager`.
4. Downloaded the enabled dependencies at the exact `dependencies.yaml` versions from `codeload.github.com` into `/home/elsa/deps-t28` and passed them via `CPM_<name>_SOURCE` (avoids git clones to `github.com` from WSL): `ryml` v0.16.0, `nlohmann_json` v3.12.0, `nlohmann_json_schema_validator` 2.4.1, `date` v3.0.5, `libwebsockets` v5.0.0, `mosquitto` v2.0.23, `gtest` v1.18.0, `catch2` v3.16.1.

Exact configure command (run in WSL, `PATH=$HOME/.local/bin:$PATH`, `export CMAKE_PREFIX_PATH=$HOME/local-t28/usr`, `export CPM_SOURCE_CACHE=$HOME/.cache/CPM`):
```bash
cmake -S /mnt/g/test/work/upstream/EVerest -B ~/osa-t28-build -G Ninja \
  -Deverest-cmake_DIR=/mnt/g/test/work/upstream/everest-cmake \
  -DCMAKE_BUILD_TYPE=Debug -DCMAKE_PREFIX_PATH="$HOME/local-t28/usr" \
  -DBUILD_TESTING=ON \
  -DEVEREST_PACKAGES="base;ocpp" -DEVEREST_TEST_PACKAGES="ocpp" \
  -DEVEREST_BUILD_APPLICATIONS=OFF -DEVEREST_ENABLE_RUN_SCRIPT_GENERATION=OFF \
  -Deverest-core_USE_PYTHON_VENV=OFF \
  -DEVEREST_EXCLUDE_MODULES="EvseSlac;Evse15118D20" \
  -DCPM_ryml_SOURCE=$HOME/deps-t28/rapidyaml-0.16.0 \
  -DCPM_nlohmann_json_SOURCE=$HOME/deps-t28/json-3.12.0 \
  -DCPM_nlohmann_json_schema_validator_SOURCE=$HOME/deps-t28/json-schema-validator-2.4.1 \
  -DCPM_date_SOURCE=$HOME/deps-t28/date-3.0.5 \
  -DCPM_libwebsockets_SOURCE=$HOME/deps-t28/libwebsockets-5.0.0 \
  -DCPM_mosquitto_SOURCE=$HOME/deps-t28/mosquitto-2.0.23 \
  -DCPM_gtest_SOURCE=$HOME/deps-t28/googletest-1.18.0 \
  -DCPM_catch2_SOURCE=$HOME/deps-t28/Catch2-3.16.1
```
Result: `CONFIGURE OK`; `libocpp_unit_tests` and separate v2 tests registered (log: `logs/osa-t28-configure.log`). Notes: `-Deverest-core_USE_PYTHON_VENV=OFF` was needed because `python3.10-venv`'s `ensurepip` is not available system-wide; `EVEREST_PACKAGES="base;ocpp"` builds only the needed packages (`EVEREST_EXCLUDE_MODULES` unused in that mode, CMake warning only).

Build command:
```bash
cd ~/osa-t28-build && cmake --build . --target libocpp_unit_tests -j 12
```
Result: `BUILD_RC=0`, 468/468 steps (354 `Building CXX`), 0 errors, Debug executable `build/lib/everest/ocpp/tests/libocpp_unit_tests` (416 MB). Log: `logs/osa-t28-build.log`.

Test invocation (working directory is the tests build dir so `resources/...` resolve; `LD_LIBRARY_PATH=$HOME/local-t28/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH` so `libboost_*.so.1.74.0` resolve):
```bash
cd ~/osa-t28-build/lib/everest/ocpp/tests
./libocpp_unit_tests --gtest_filter='<filter>' --gtest_color=no
```

## 5. Test results (red → green, plus regressions)

1. **Red baseline (fix reverted, new tests kept).** Saved the 5 source/schema hunks to `G:/test/work/upstream/osa-t28-fix.patch`, ran `git checkout HEAD -- <those 5 files>`, rebuilt (`BUILD_RC=0`, 5 incremental steps).
   - `--gtest_filter='Config/Configuration.SupplyVoltage/*:SupplyVoltageSchema.*:ConvertIntermediateIntoSchedule.*'` → **5 tests, 0 passed, 5 failed** (log: `logs/osa-t28-red.log`).
   - Key failures reproduce the issue exactly:
     - `get()->set("SupplyVoltage", "0")` returned **`Accepted`** instead of `Rejected` in both `"sql"` and `"json"` backends.
     - W→A at 0 V: `amps_schedule.front().limit` = **`3.40282347e+38`** (FLT_MAX) vs expected default 48.
     - A→W at 0 V: limit = 0 / transformed flag true vs expected default 33120, `periodTransformed=false`.
     - Negative supply voltage (-230 V): A→W conversion produced **`-15.942029`** overriding a valid 16 A limit.
     - Schema load: config with `Internal.SupplyVoltage = 0` constructed without throwing.
   - Re-applied the fix with `git apply G:/test/work/upstream/osa-t28-fix.patch`, rebuilt (`BUILD_RC=0`, 5 incremental steps; log `logs/osa-t28-green-build.log`).
2. **Focused tests after fix:** `Config/Configuration.SupplyVoltage/*:SupplyVoltageSchema.*:ConvertIntermediateIntoSchedule.*` → **5 tests from 3 suites, 5 passed, 0 failed** (34 ms; log `logs/osa-t28-focused-final.log`). Includes both backends: `SupplyVoltage/0` (`sql`) and `SupplyVoltage/1` (`json`).
3. **Broader related suites:** `Config/Configuration.*:Config/ConfigurationFull.*:ProfileTestsA.*:ProfileTestsB.*:ProfileTestsC.*:ConvertIntermediateIntoSchedule.*:SupplyVoltageSchema.*` → **371 tests, 368 passed, 3 skipped (pre-existing GTEST_SKIP), 0 failed** (3.3 s; log `logs/osa-t28-broad-final.log`). Skipped: `Config/Configuration.CustomDisplayCostAndPriceSetAcceptedWhenWritable/1`, `Config/Configuration.AllowChargingProfileWithoutStartSchedule/0`, `/1`.
4. **Composite schedule suite:** `CompositeScheduleTestFixture.*` → **25 tests, 24 passed, 1 skipped (pre-existing `NoGapsWithSequentialProfiles`), 0 failed** (log `logs/osa-t28-composite-final.log`).
5. **Full `libocpp_unit_tests`:** **2180 tests from 159 suites ran, 2171 passed, 9 skipped, 0 failed** (309,780 ms; summary in `logs/full-suite-summary.txt`). This includes the v2 device-model tests that read the modified `SmartChargingCtrlr.json` (`test_init_device_model_db`, `test_device_model*`).
6. **Formatting:** `clang-format-14 --style=file <file> | diff -u <file> -` → 0 diff lines for all 5 changed C++ files (WSL clang-format 14; Windows LLVM clang-format 16 also present but not run on the diff). CI uses the `ghcr.io/everest/everest-ci/build-env-base:v1.6.0` container version (not available/run here).
7. **Lint / clang-tidy / Docker / build-kit:** not run (no Docker attempt; `run-clang-tidy` not run because no compile DB check against CI config was performed).

## 6. Gaps, caveats, and follow-ups

- **No OCPPmulti/SIL end-to-end run.** Verification is unit-level: the new tests directly exercise the exact paths named in the issue (`ChargePointConfiguration::set("SupplyVoltage", "0")`, the device-model backend `ChargePointConfigurationDeviceModel::set`, schema load, and `v16::convert_intermediate_into_schedule` in both directions). The issue's SIL WebSocket repro was not reproduced.
- **Partial build scope.** Only `EVEREST_PACKAGES="base;ocpp"` with `EVEREST_TEST_PACKAGES="ocpp"`, Debug, tests on; `core`, `runtime`, `iso15118`, modules (incl. `OCPPmulti`), EVerest build-kit container, Bazel, and CI lint/format container were not built. Local dependency sources came from GitHub codeload tarballs at pinned `dependencies.yaml` tags and locally extracted Ubuntu 22.04 dev packages, not from the pinned CI container (GCC 11.4 / CMake 3.22.1 vs CI's newer toolchain). EDM was upgraded locally from 0.8.0 to the in-tree 0.9.0 in `~/.local` (outside the repo).
- **Legacy persisted value.** An already-provisioned OCPP 1.6 device-model SQLite DB may retain `minLimit = 0` for `SmartChargingCtrlr.SupplyVoltage` until its characteristics are refreshed; the runtime check in `setInternalSupplyVoltage()` blocks new `<= 0` writes regardless, and `convert_intermediate_into_schedule()` safely falls back to the default limit for an existing non-positive stored value. Separately, `modules/EVSE/OCPPmulti/v16_chargepoint.cpp:806-819` multiplies current × phases × `SupplyVoltage` for `Power.Offered` and would still report `0 W` for a legacy persisted `0`; that path was **not** changed (out of scope of the issue's requested fix) and is a possible follow-up.
- **Fallback semantics chosen:** when a period only carries a cross-unit limit and the transform value is non-positive, the converter falls back to `default_limit` (and logs a warning) rather than emitting FLT_MAX/0/negative; direct-unit limits in the requested unit still win. A maintainer may prefer a different policy (e.g. reject the profile earlier); worth confirming in review.
- **Docs:** grepped `docs/`, `lib/everest/ocpp/doc/`, and `modules/EVSE/OCPPmulti/docs/` for `SupplyVoltage`; the only hit (`modules/EVSE/OCPPmulti/docs/index.rst:480-483`) describes the voltage source for `OfferedLimits` and states no minimum, so no documentation text was stale. No docs were changed.
- **Human review/verification required before submission** (LF GenAI guidance + `contributing.rst`); PR description must be human-written; DCO sign-off is present in the local commit. Nothing was pushed or posted upstream.
