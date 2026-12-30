# OSA task osa-t12 — independent re-test/verification report (round 3, after round-2 review fixes)

Date: 2026-12-30
Repository: `G:/test/work/upstream/floci`
Branch: `osa/osa-t12`
Commit verified: `43d455050b13ee4144c8f0efd65d2e1addff5b76` (`fix(elb): reject malformed listener policy lists and sanitize error XML`)
Previous commit: `8699e68c54f37d67960032f4baf8d3c180bbb265` (`fix(elb): require listener policy list and reject XML-unsafe cookie names`); base `0aee5cc`
Verifier: independent re-testing worker (read-only on tracked files; no commits, branches, pushes, PRs, comments, or upstream mutations)

## 1. Repository state

- `git status --porcelain=v1`: empty (clean) before and after all runs.
- `git rev-parse HEAD`: `43d455050b13ee4144c8f0efd65d2e1addff5b76` — matches the commit under verification.
- `git branch --show-current`: `osa/osa-t12`.
- `git log --oneline -5`: `43d4550 fix(elb): reject malformed listener policy lists and sanitize error XML`, `8699e68 fix(elb): require listener policy list and reject XML-unsafe cookie names`, `96faf05 feat(elb): support Classic cookie stickiness policies`, `0aee5cc feat(autoscaling): cancel and roll back an instance refresh (#13067)`.
- `git show -s --format='%H%n%an <%ae>%n%cn <%ce>%n%s%n%b' HEAD`: author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`, no AI attribution trailers.
- `git diff --stat 8699e68..HEAD`: 4 files changed, 172 insertions(+), 13 deletions(-) — `docs/services/elb-classic.md`, `ElbClassicQueryHandler.java`, `ElbClassicIntegrationTest.java`, `ElbClassicServiceTest.java`.
- `git diff --stat 0aee5cc..HEAD`: 10 files changed, 1322 insertions(+), 31 deletions(-) (full feature plus review fixes).
- `git diff --stat` (working tree): empty.

## 2. Upstream issue check (via `gh api`)

`GET repos/floci-io/floci/issues/12888`:

- Title: `[FEAT] Classic ELB: cookie stickiness policies`
- State: `open` (closed_at null)
- Assignees: none (`[]`)
- Labels: `enhancement`, `good first issue`, `elb`
- Comments: `0` (`GET .../issues/12888/comments` → `[]`)
- `pull_request`: null
- Updated: `2026-12-30T10:33:15Z`

Timeline (`GET repos/floci-io/floci/issues/12888/timeline`): three `labeled` events (2026-12-29T21:48:28Z x2, 2026-12-30T10:33:15Z), `cross-referenced` source issue #12889 (sibling feature request, open, not a PR, 2026-12-29T21:48:29Z), and **new** `cross-referenced` source #13086 by `matheusandre1` at `2026-12-30T14:48:10Z`.

Competing PR check — **a competing PR now exists**:

- `GET repos/floci-io/floci/pulls/13086`: number 13086, title `feat(elb): store the cookie stickiness policies of a Classic load balancer`, author `matheusandre1`, state `open`, `draft: true`, `merged: false`, `mergeable_state: blocked`, created/updated `2026-12-30T14:48:09Z`, head `feat/12888-classic-elb-stickiness-policies` -> base `main`, 1 commit, 12 files changed, +1054/-28, 0 comments, 0 review comments. Its body says `Closes #12888`; changed files include `ElbClassicQueryHandler.java`, `ElbClassicService.java`, `ClassicListener.java`, `ClassicLoadBalancer.java`, new `ClassicPolicy.java`, new `ElbClassicPolicyIntegrationTest.java`, `ElbClassicServiceTest.java`, `ElbClassicIntegrationTest.java`, docs, `README.md`, and `compatibility-tests/sdk-test-python/tests/test_elb_classic_stickiness_policies.py`.
- `gh search prs --repo floci-io/floci "12888" --state open` → only #13086.
- `gh search prs --repo floci-io/floci "stickiness" --state open` → only #13086.
- `gh search issues --repo floci-io/floci "12888"` → issues #12888 and #12889, both non-PR, both `open`.
- Issue #12888 remains unassigned with no comments; #13086 is a draft open PR opened after round 2 (which had reported no competing PRs). The task's local branch/commit is not pushed and has no PR of its own.
- Upstream was not modified in any way (no comments, labels, assignments, branches, commits, pushes, or PRs).

## 3. Tooling

- Maven: `G:/test/work/tools/apache-maven-3.10.0/bin/mvn`
- `MAVEN_OPTS="-Duser.language=en -Duser.country=US"` for all Maven invocations.
- Java: OpenJDK 25.0.5 (Microsoft), Windows 11, Git Bash.

## 4. Commands run and results

| # | Command (cwd `G:/test/work/upstream/floci`) | Result | Counts / notes |
|---|----------------------------------------------|--------|----------------|
| 1 | `MAVEN_OPTS="-Duser.language=en -Duser.country=US" G:/test/work/tools/apache-maven-3.10.0/bin/mvn -B test -Dtest=ElbClassicServiceTest,ElbClassicIntegrationTest,ElbClassicAccountIsolationTest -DfailIfNoTests=false` | **BUILD SUCCESS** (exit 0) | Total: Tests run 77, Failures 0, Errors 0, Skipped 0. Per class: `ElbClassicServiceTest` 52 / 0 / 0 / 0 (0.467 s); `ElbClassicIntegrationTest` 23 / 0 / 0 / 0 (17.48 s); `ElbClassicAccountIsolationTest` 2 / 0 / 0 / 0 (3.026 s). Total time 01:21 min. |
| 2 | `MAVEN_OPTS="-Duser.language=en -Duser.country=US" G:/test/work/tools/apache-maven-3.10.0/bin/mvn -B checkstyle:check` | **BUILD SUCCESS** (exit 0) | `You have 0 Checkstyle violations.` Total time 8.498 s. |
| 3 | `python tools/docs/regen_action_docs.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 4 | `python tools/docs/check_service_matrix.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 5 | `python tools/partition/partition_literals.py --check` | **PASS** (exit 0) | `partition literals match baseline.tsv (150 gated occurrence(s) remaining)`. |

Notes: the combined `-Dtest` selection matched all three classes (77 tests = 52 + 23 + 2). Integration tests log harmless Docker-daemon-unreachable warnings and Quarkus startup/shadowing warnings; the emulator starts and stops cleanly and all tests pass.

## 5. Diff review (`git diff 8699e68..HEAD`) and coverage check

Diff inspected in full (4 files, +172/-13).

### Production changes

- `ElbClassicQueryHandler.java`: `SetLoadBalancerPoliciesOfListener` now calls `policyNamesParam(p)` instead of `listSupplied` + `AwsQueryLists.values`. `policyNamesParam`:
  - rejects a request with neither the bare `PolicyNames` key nor any key starting `PolicyNames.` with 400 `ValidationError` `"PolicyNames is required."`;
  - marks as malformed (400 `ValidationError` `"PolicyNames must be a list of policy names."`, before any service call/mutation) a nonempty bare `PolicyNames` value, any `PolicyNames.*` key that is not a scalar member key (`PolicyNames.member.N` or `PolicyNames.N`), and any bare `PolicyNames` marker combined with any numbered scalar member key;
  - extracts scalar member values with `AwsQueryLists.sentValues`, drops empty strings, and returns the remaining values unchanged (so `" "` and other nonempty values reach lookup, where they yield 400 `PolicyNotFound` and leave the listener intact);
  - bare `PolicyNames=` alone and empty numbered members alone (e.g. `PolicyNames.member.1=`) produce an empty list, which clears the listener.
  - `xmlError` now writes `.elem("Message", XmlBuilder.cleaned(message))`; `XmlBuilder.elem` then XML-escapes the cleaned string, so forbidden characters (e.g. U+0001) become U+FFFD and the error document stays parseable with its error code.
- `docs/services/elb-classic.md`: documents explicit-empty clearing via bare or empty numbered members and rejection of malformed nonempty forms.

`ElbClassicService.java` was not changed in this commit; `setLoadBalancerPoliciesOfListener` still rejects a null list before mutation, and policy names are restricted to `[A-Za-z0-9-]+`, so stored policy names cannot carry forbidden XML characters into success responses.

### New tests in the diff and coverage against the three required areas

1. **Malformed `PolicyNames` forms — COVERED (representative forms; two handler branches untested).**
   - Integration (`ElbClassicIntegrationTest`): with `sticky-app` enabled on port 80:
     - `PolicyNames.member.1=" "` (whitespace) → 400 `PolicyNotFound`, followed by parsed `DescribeLoadBalancers` assertion that `PolicyNames.member` is still `sticky-app` (via new `assertListenerPolicyIs` helper, an XML-path body matcher).
     - bare nonempty `PolicyNames=sticky-app` → 400 `ValidationError`, followed by `assertListenerPolicyIs("sticky-app")`.
     - nested `PolicyNames.member.1.Name=sticky-app` → 400 `ValidationError`, followed by `assertListenerPolicyIs("sticky-app")`.
     - Existing assertions in the same test still cover omitted `PolicyNames` → 400 `ValidationError` with preserved association, explicit `PolicyNames=` clearing, and `PolicyNames.member.1=` clearing.
   - Unit (`ElbClassicServiceTest`): new `setListenerPoliciesTreatsAWhitespaceNameAsUnknownAndKeepsTheEnabledOne` asserts 400 `PolicyNotFound`, preserves `["app-sticky"]`.
   - Gap (non-blocking): the handler's `bare && !values.isEmpty()` branch (e.g. `PolicyNames=` mixed with `PolicyNames.member.1=sticky-app` or with an empty numbered member) and other non-scalar `PolicyNames.*` keys (e.g. `PolicyNames.foo=...`) are implemented but not exercised by request-level tests. The three main malformed forms named in the round-2 review (bare value, nested member field, whitespace value) are covered. Also note that bare `PolicyNames=` combined with an empty `PolicyNames.member.1=` is treated as malformed even though each alone means explicit-empty; the docs describe the two empty forms as alternatives, so rejecting the mixture is defensible but not documented explicitly.

2. **XML-safe error responses — COVERED.**
   - Integration: `CookieExpirationPeriod=U+0001` on `CreateLBCookieStickinessPolicy` → 400 parsed through RestAssured XML path as `ErrorResponse.Error.Code = ValidationError`, raw body asserted free of `\u0001`. Unknown policy name `bad\u0001policy` on `DescribeLoadBalancerPolicies` and on `SetLoadBalancerPoliciesOfListener` → 400 parsed as `PolicyNotFound`, raw bodies asserted free of `\u0001`; after the failed set, `assertListenerPolicyIs("sticky-app")` confirms the association survived.
   - RestAssured's `.body(...)` path matchers parse the response XML, so parseability is genuinely asserted (the old `statusCode(200)`-only describe checks from round 2 were replaced). The tests assert absence of U+0001 and the error code; they do not additionally assert presence of U+FFFD, which is optional.
   - Earlier unit test coverage for U+0001/U+FFFF/unpaired surrogate cookie-name rejection and safe message text is unchanged and still passes.

3. **Parsed post-rejection describe responses — COVERED.**
   - After the rejected `CreateAppCookieStickinessPolicy` (bad cookie name), `DescribeLoadBalancers` is now parsed with body matchers asserting `ListenerDescriptions.member.PolicyNames.member = sticky-app`, `Policies.AppCookieStickinessPolicies.member.PolicyName = sticky-app`, and `Policies.LBCookieStickinessPolicies.member.PolicyName = sticky-lb`. `DescribeLoadBalancerPolicies` is parsed asserting `PolicyDescriptions.member.PolicyName` contains `sticky-lb` and `sticky-app`. The previously round-2-noted status-only checks are replaced by parsed XML-path assertions.
   - Existing check that `DescribeLoadBalancerPolicies` with `PolicyNames.member.1=bad-cookie` still returns 400 `PolicyNotFound` (proving the bad policy was not stored) is retained.

Tests are meaningful against the pre-fix commit `8699e68`: each malformed form would previously have returned 200 and cleared the association; the U+0001 error cases would previously emit unparseable XML; and the post-rejection describes would previously have shown an empty association and no policies.

## 6. Gaps / not covered

- Full `mvn test` across all services and Quarkus suites outside ELB were not run.
- `compatibility-tests` AWS SDK v2/Python suites were not run; integration tests use raw Query-protocol form POSTs.
- No restart-level persistence test over a storage file (unchanged from earlier rounds); no native-image or Docker-based tests.
- Two malformed-list branches of `policyNamesParam` (mixed bare + numbered keys; other `PolicyNames.*` keys) lack request-level tests, as noted above.
- Issue #12888 remains `open`, unassigned, 0 comments; a new draft competing PR #13086 (`Closes #12888`, author `matheusandre1`, opened 2026-12-30T14:48:09Z) now exists. Local commit is not pushed and there is no PR from this work.

## 7. Tracked-file integrity

The repository's tracked files were **not modified**. `git status --porcelain=v1` in `G:/test/work/upstream/floci` was empty before and after every command, and `git diff --stat` was empty; only ignored build outputs under `target/` were produced. No commits, branches, pushes, PRs, comments, or upstream issue changes were made. The only file written by this verification is this report, `G:/test/opensourceaid/ops/evidence/osa-t12/tests-round3.md`.

## Verdict

**PASS** — commit `43d455050b13ee4144c8f0efd65d2e1addff5b76` verified clean on branch `osa/osa-t12`; 77 focused tests pass (0 failures/errors/skips: 52 service, 23 integration, 2 account isolation), Checkstyle 0 violations, all three Python doc/partition checks exit 0; the diff's new tests cover malformed `PolicyNames` forms (with two minor untested handler branches noted), XML-safe error responses, and parsed post-rejection describe responses; issue #12888 remains open, unassigned, with 0 comments, and now has one draft competing PR #13086; tracked files untouched.
