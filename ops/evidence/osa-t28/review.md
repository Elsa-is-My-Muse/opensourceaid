# osa-t28 review — APPROVE

Reviewed 9e490ddbcb086a60cf34acf225d0e174e0452382 against verified parent 2e51a3fea400d441b2f2ab600f0e2932252d8f8d. No blocking findings for #3726 as described in dev-report.md. Issue status and competing PR checks come from that report. No upstream contact.

## Findings

Paths below are relative to lib/everest/ocpp.

- lib/ocpp/v16/charge_point_configuration.cpp:4232–4237 and lib/ocpp/v16/charge_point_configuration_devicemodel.cpp:760–768 reject nonpositive input before writing. The latter preserves UnknownVariable for absent keys. Positive integers retain the existing write paths.
- config/v16/profile_schemas/Internal.json:250 and config/common/component_config/standardized/SmartChargingCtrlr.json:241 both set the lower bound to 1. Existing SQLite metadata may still allow zero, so runtime validation matters.
- lib/ocpp/v16/profile.cpp:671–719 skips both conversions at zero voltage and at negative voltage with valid phase counts. Direct limits retain precedence when conversion is unavailable. Otherwise the caller's default replaces the sentinel, preventing spurious FLT_MAX or zero watts. Valid positive conversions retain their comparisons and metadata. The default can relax a cross-unit constraint, so the human reviewer should confirm that fallback policy.
- Minor hardening opportunity at profile.cpp:686. Two negative inputs (voltage and phase count) produce a positive product despite the warning. Checking each operand independently would also cover this malformed combination. This does not affect zero voltage or valid phase counts.
- tests/lib/ocpp/v16/v2config/test_internal.cpp:925–936,1214–1221 and tests/lib/ocpp/v16/profile_testsC.cpp:1534–1571 check rejection, unchanged storage, positive writes, JSON loading, both conversion directions and direct-limit metadata. Supplied red and focused-final logs show all five failed on baseline and passed after the fix. The device-model test exercises the setter without independently proving minLimit enforcement. The report records 2171 passes and nine skips overall, with no SIL run. C++ conventions match surrounding code.

## Submission

Signed-off-by matches the commit author. docs/source/project/contributing.rst:77–80,120–121 requires human responsibility, understanding and verification before submission. This review cannot satisfy that requirement. The report overstates .github/pull_request_template.md:1–2, which permits a human to edit a generated description. Follow the template, link #3726 and address backport applicability.

Read-only static review. No repository files changed. No builds or tests run. No probes created, compiled or run.
