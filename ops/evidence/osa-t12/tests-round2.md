# OSA task osa-t12 — independent re-test/verification report (round 2, after review fixes)

Date: 2026-12-30
Repository: `G:/test/work/upstream/floci`
Branch: `osa/osa-t12`
Commit verified: `8699e68c54f37d67960032f4baf8d3c180bbb265` (`fix(elb): require listener policy list and reject XML-unsafe cookie names`)
Previous commit: `96faf05d6fcb4754c690106f73bffd9020f652e0` (`feat(elb): support Classic cookie stickiness policies`); base `0aee5cc`
Verifier: independent re-testing worker (read-only on tracked files; no commits, branches, pushes, PRs, or upstream mutations)

## 1. Repository state

- `git status --short`: empty (clean) both before and after all runs.
- `git rev-parse HEAD`: `8699e68c54f37d67960032f4baf8d3c180bbb265` — matches the commit under verification.
- `git branch --show-current`: `osa/osa-t12`.
- `git log --oneline -4`: `8699e68 fix(elb): require listener policy list and reject XML-unsafe cookie names`, `96faf05 feat(elb): support Classic cookie stickiness policies`, `0aee5cc feat(autoscaling): cancel and roll back an instance refresh (#13067)`.
- `git show -s --format='%H%n%an <%ae>%n%s%n%b' HEAD`: author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`, no AI attribution trailers.
- `git diff --stat 96faf05..HEAD`: 5 files changed, 222 insertions(+), 13 deletions(-) — `docs/services/elb-classic.md`, `ElbClassicQueryHandler.java`, `ElbClassicService.java`, `ElbClassicIntegrationTest.java`, `ElbClassicServiceTest.java`.
- `git diff --stat 0aee5cc..HEAD`: 10 files changed, 1162 insertions(+), 30 deletions(-) (full feature plus review fixes).
- `git diff --stat` (working tree): empty.

## 2. Upstream issue check (via `gh api`)

`GET repos/floci-io/floci/issues/12888`:

- Title: `[FEAT] Classic ELB: cookie stickiness policies`
- State: `open`
- Assignees: none (`[]`)
- Labels: `enhancement`, `good first issue`, `elb`
- Comments: `0` (`GET .../issues/12888/comments` → `0`)
- `pull_request`: null
- Updated: `2026-12-30T10:33:15Z`

Timeline (`GET repos/floci-io/floci/issues/12888/timeline`): `labeled`, `labeled`, `cross-referenced` (source issue #12889, sibling feature request, itself `open`, not a PR), `labeled`. No linked pull request.

Competing/linked PR searches:

- `GET search/issues q='repo:floci-io/floci is:pr 12888'` → total 0.
- `gh search prs --repo floci-io/floci "12888" --state open` → `[]`.
- `gh search prs --repo floci-io/floci "stickiness" --state open` → `[]` (all-state search returns only unrelated closed ELBv2 stickiness PRs).
- `gh search prs --repo floci-io/floci "cookie stickiness" --state open` → `[]`.
- `gh search issues --repo floci-io/floci "12888"` → only issues #12888 and #12889, both non-PR, both `open`.

Upstream was not modified in any way (no comments, labels, assignments, branches, commits, pushes, or PRs).

## 3. Tooling

- Maven: `G:/test/work/tools/apache-maven-3.10.0/bin/mvn`
- `MAVEN_OPTS="-Duser.language=en -Duser.country=US"` for all Maven invocations.
- Java: OpenJDK 25.0.5 (Microsoft build 25.0.5.0.2+1-LTS), Windows 11, Git Bash.

## 4. Commands run and results

| # | Command (cwd `G:/test/work/upstream/floci`) | Result | Counts / notes |
|---|----------------------------------------------|--------|----------------|
| 1 | `MAVEN_OPTS="-Duser.language=en -Duser.country=US" G:/test/work/tools/apache-maven-3.10.0/bin/mvn -B test -Dtest=ElbClassicServiceTest,ElbClassicIntegrationTest,ElbClassicAccountIsolationTest -DfailIfNoTests=false` | **BUILD SUCCESS** (exit 0) | Total: Tests run 76, Failures 0, Errors 0, Skipped 0. Per class: `ElbClassicServiceTest` 51 / 0 / 0 / 0 (0.596 s); `ElbClassicIntegrationTest` 23 / 0 / 0 / 0 (16.62 s); `ElbClassicAccountIsolationTest` 2 / 0 / 0 / 0 (3.692 s). Wall time 01:32 min. |
| 2 | `MAVEN_OPTS="-Duser.language=en -Duser.country=US" G:/test/work/tools/apache-maven-3.10.0/bin/mvn -B checkstyle:check` | **BUILD SUCCESS** (exit 0) | `You have 0 Checkstyle violations.` 13.028 s. (One non-fatal PKIX warning for remote `jvnet-nexus-releases` metadata.) |
| 3 | `python tools/docs/regen_action_docs.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 4 | `python tools/docs/check_service_matrix.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 5 | `python tools/partition/partition_literals.py --check` | **PASS** (exit 0) | `partition literals match baseline.tsv (150 gated occurrence(s) remaining)`. |

Notes: the combined `-Dtest` selection matched all three classes (76 tests vs round-1's 68; the 8 added tests are the review-fix regressions). Integration tests log harmless Docker-daemon-unreachable warnings (no Docker on this host, `\\.\pipe\docker_engine` absent) and the emulator starts/stops cleanly; all tests pass.

## 5. Diff review (`git diff 96faf05..HEAD`) and regression-test coverage

Diff inspected in full (5 files, +222/-13):

- `ElbClassicQueryHandler.java`: `SetLoadBalancerPoliciesOfListener` now checks `listSupplied(p, "PolicyNames")` (bare `PolicyNames` key present, or any indexed member key, via `AwsQueryLists.members`), returning 400 `ValidationError` `"PolicyNames is required."` when omitted, and passes `AwsQueryLists.values(p, "PolicyNames", null)` (non-blank member values) to the service. An explicit `PolicyNames=` (bare key, empty value) or `PolicyNames.member.1=` yields an empty list; omitted field is rejected before the service call.
- `ElbClassicService.java`: `setLoadBalancerPoliciesOfListener` rejects `null` policy list with 400 `ValidationError` before mutating the listener (direct-caller guard). `createAppCookieStickinessPolicy` loops `XmlBuilder.isForbiddenAt` over `CookieName` and rejects with 400 `ValidationError` naming the code point as `0xXXXX` and position, never embedding the character; runs before `requireLoadBalancer` and before any store. Invalid policy-name message no longer echoes the raw name.
- `docs/services/elb-classic.md`: documents required `PolicyNames`, explicit-empty clearing, and the XML-safe cookie-name rule.
- Tests: 8 new/updated cases (51 service vs 43; 23 integration unchanged in count but same test expanded).

Coverage check against the four required behaviors:

1. **Omitted PolicyNames preserves the existing policy association (400)** — COVERED.
   - Unit: `setListenerPoliciesRejectsAnOmittedPolicyListAndKeepsTheEnabledOne` enables `app-sticky`, calls service with `null`, asserts `ValidationError`, HTTP 400, and listener `policyNames` still `["app-sticky"]`.
   - Integration: with `sticky-app` enabled on port 80, `SetLoadBalancerPoliciesOfListener` sent without `PolicyNames` returns 400 `ErrorResponse.Error.Code = ValidationError` (XML parsed by RestAssured body matcher); the following `DescribeLoadBalancers` body still contains `<PolicyNames><member>sticky-app</member></PolicyNames>`.
   - Handler path verified: `listSupplied` false only when neither bare key nor indexed member exists.

2. **Explicit empty PolicyNames clears** — COVERED.
   - Integration sends `.formParam("PolicyNames", "")` → 200 and asserts `<PolicyNames></PolicyNames>` in `DescribeLoadBalancers`; also sends `PolicyNames.member.1=` (after re-enabling `sticky-app`) → 200 and asserts `<PolicyNames></PolicyNames>`.
   - Unit test `setListenerPoliciesClearsAndDeletes` (from round 1, retained) covers empty-list clearing at the service layer; the integration test was fixed to actually transmit `PolicyNames=` (it previously omitted the parameter).

3. **Forbidden XML cookie character rejected without storing and describes remain parseable** — COVERED (with one minor observation).
   - Unit: parameterized `createAppCookieStickinessPolicyRejectsXmlForbiddenCharacters` with `bad\u0001cookie`, `bad\uFFFFcookie`, `bad\uD800cookie`: asserts 400 `ValidationError`, `lb.getPolicies().isEmpty()` (nothing stored), and every char of the exception message passes `XmlBuilder.isForbiddenAt` (message never embeds a forbidden character).
   - Integration: `CreateAppCookieStickinessPolicy` with `CookieName=bad\u0001cookie` returns 400 `ValidationError`; the error XML is parsed by `.body("ErrorResponse.Error.Code", equalTo("ValidationError"))` and the raw body is asserted not to contain `\u0001`. `DescribeLoadBalancers` and `DescribeLoadBalancerPolicies` (all policies) then both return 200; `DescribeLoadBalancerPolicies` with `PolicyNames.member.1=bad-cookie` returns 400 `PolicyNotFound` (body matcher), proving the policy was not stored. The earlier successful `DescribeLoadBalancerPolicies`/`DescribeLoadBalancers` in the same test are parsed via body path matchers and cover the same state.
   - Minor observation (non-blocking): the two 200 describe calls right after the rejected create assert only `statusCode(200)` and do not invoke a body matcher on the describe document itself; XML parseability after the rejection is guaranteed structurally by the policy not being stored (asserted via `PolicyNotFound` and unit-test empty-policy check) and by the parsed describe assertions before/elsewhere in the test. Not a defect, but a stricter test would add a `.body(...)` assertion on those two responses.

4. **Persistence round-trip still works** — COVERED.
   - Unit: `policiesAndListenerAssociationsSurviveTheJsonRoundTrip` creates both policy types (`duration` LB cookie with `CookieExpirationPeriod=60`, `app-sticky` app cookie with `CookieName=JSESSIONID`), enables `app-sticky` on the HTTP listener, round-trips the `ClassicLoadBalancer` through `JacksonConfig.jsonMapper()` (the storage JSON mapper), and asserts both policy keys, type name, attribute values, and listener `policyNames=["app-sticky"]`.
   - Unit: `aRecordStoredBeforePoliciesExistedReadsWithEmptyPolicyDefaults` deserializes a legacy record lacking `policies` and `policyNames` and asserts empty defaults (backward compatibility).
   - Note: this is a Jackson round-trip, not a full service restart over a storage file; no persistence defect was found.

Additional fixes in the diff verified by tests: HTTPS listener accepts stickiness and one stickiness policy can replace another; both `TCP` and `SSL` listeners are rejected (409 `InvalidConfigurationRequest`).

## 6. Gaps / not covered

- Full `mvn test` across all services and Quarkus suites outside ELB were not run (heavy build; same scope as round 1).
- `compatibility-tests` AWS SDK v2 suite was not run; integration tests use raw Query-protocol form POSTs.
- No restart-level persistence test over the storage file (Jackson round-trip used instead); no native-image or Docker-based tests.
- Issue #12888 remains `open`, unassigned, with 0 comments and no linked/competing PR; local commit is not pushed.

## 7. Tracked-file integrity

The repository's tracked files were **not modified**. `git status --short` in `G:/test/work/upstream/floci` was empty before and after every command, and `git diff --stat` was empty; only build outputs under ignored `target/` were produced (ignored `tools/__pycache__` directories pre-date this round, mtime 21:52, from round-1 Python runs). No commits, branches, pushes, PRs, comments, or upstream issue changes were made. The only file written by this verification is this report, `G:/test/opensourceaid/ops/evidence/osa-t12/tests-round2.md`.

## Verdict

**PASS** — commit `8699e68c54f37d67960032f4baf8d3c180bbb265` verified clean on branch `osa/osa-t12`; 76 focused tests pass (0 failures/errors/skips: 51 service, 23 integration, 2 account isolation), Checkstyle 0 violations, all three Python doc/partition checks exit 0; all four requested regression behaviors are covered by the new tests (one minor non-blocking note on describe-response parsing in the integration test); issue #12888 remains open with no assignees, comments, or competing PRs; tracked files untouched.
