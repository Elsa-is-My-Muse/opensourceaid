# OSA task osa-t12 dev report

## Target and issue check

- Repository: `floci-io/floci` (local clone at `G:/test/work/upstream/floci`, shallow depth 1 of `main`, local only; nothing pushed).
- Issue: https://github.com/floci-io/floci/issues/12888, "[FEAT] Classic ELB: cookie stickiness policies".
- Re-verified with `gh api repos/floci-io/floci/issues/12888`: state `open`, no assignees, 0 comments, labels `enhancement`, `good first issue`, `elb`. Timeline has no linked pull request: only three `labeled` events and one `cross-referenced` event to sibling issue #12889 (itself open, no PR). Proceeded with implementation.

## Branch and commit

- Branch: `osa/osa-t12`
- Commit: `96faf05d6fcb4754c690106f73bffd9020f652e0`
- Message: `feat(elb): support Classic cookie stickiness policies`
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (no AI attribution trailers).

## Changed files

| File | Change |
|------|--------|
| `src/main/java/io/floci/aws/services/elb/model/ClassicPolicy.java` (new) | Policy model (`policyName`, `policyTypeName`, ordered `attributes` map) plus type-name constants for the three Classic policy types. |
| `src/main/java/io/floci/aws/services/elb/model/ClassicListener.java` | Added `policyNames` list (copy-on-write on set) for the policies enabled on a listener. |
| `src/main/java/io/floci/aws/services/elb/model/ClassicLoadBalancer.java` | Added `policies` map (name to `ClassicPolicy`), copy-on-write on set, persisted with the load balancer record. |
| `src/main/java/io/floci/aws/services/elb/ClassicSamplePolicies.java` (new) | Predefined catalog returned by `DescribeLoadBalancerPolicies` without a load balancer name: 11 SSL negotiation policies (9 `ELBSecurityPolicy-*`, 2 `ELBSample-*`), each described over the 93 attributes in AWS's reported order, enabled attributes `"true"`, the rest `"false"`. Data taken from the AWS Classic ELB predefined SSL security policies documentation and the recorded AWS `DescribeLoadBalancerPolicies` catalog fixture (`aws/aws-emulator-evaluation-suite`, public). |
| `src/main/java/io/floci/aws/services/elb/ElbClassicService.java` | `createLBCookieStickinessPolicy`, `createAppCookieStickinessPolicy`, `deleteLoadBalancerPolicy`, `describeLoadBalancerPolicies` (load balancer or sample catalog), `setLoadBalancerPoliciesOfListener`. Validation and error codes: `LoadBalancerNotFound` (400), `DuplicatePolicyName` (400), `TooManyPolicies` (400, limit 100), `PolicyNotFound` (400), `ListenerNotFound` (400), `ValidationError` (400 for missing/invalid policy name, negative expiration, missing cookie name), `InvalidConfigurationRequest` (409 for deleting an enabled policy, more than one stickiness policy on a listener, stickiness on a non HTTP/HTTPS listener). Deleting an absent policy succeeds. |
| `src/main/java/io/floci/aws/services/elb/ElbClassicQueryHandler.java` | Added the five actions to the dispatch switch; parse `CookieExpirationPeriod` as Long; write `DescribeLoadBalancerPolicies` XML; fill listener `PolicyNames` and the `Policies` (`AppCookieStickinessPolicies`, `LBCookieStickinessPolicies`, `OtherPolicies`) elements of `DescribeLoadBalancers`. Updated the class Javadoc scope note. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicServiceTest.java` | 15 focused unit tests: create default/custom expiration, app cookie, cross-type duplicate name, unknown load balancer, invalid name/negative period, missing cookie name, 100-policy limit, describe/filter/not-found, sample catalog (11 policies, 93 attributes, exact first attribute order), set/clear listener policies, unknown listener/policy, two stickiness policies refused, TCP listener refused, delete in-use refused / unused and absent delete succeed. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicIntegrationTest.java` | Added Query-protocol integration tests for the stickiness create/describe/set/describe-load-balancers/delete-in-use flow, and for the no-load-balancer sample catalog; changed the existing "unimplemented policy operation" test to use still-unimplemented `CreateLoadBalancerPolicy` (was `CreateLBCookieStickinessPolicy`) and renumbered later `@Order` values. |
| `docs/services/elb-classic.md` | Added the five actions to Supported Actions, removed them from Not implemented, documented policy behavior notes. |
| `docs/services/index.md` | Updated the ELB Classic supported operation count from 20 to 25 (required by `tools/docs/check_service_matrix.py`). |

## Commands run and outcomes

Environment: Java 25.0.5 (Microsoft), Windows 11, Git Bash. `./mvnw` could not run because Git Bash has no `unzip` (wrapper refused with "unzip is required to install Maven"). Downloaded Apache Maven 3.10.0 zip from Maven Central, verified its SHA-256 against `.mvn/wrapper/maven-wrapper.properties` (`1f6d9909266510f039f59aa0e13dcd2c66da85f043e56276e41f2918f8bddaff`), extracted to `G:/test/work/tools/apache-maven-3.10.0`, and used that Maven.

1. `mvn -B test -Dtest=ElbClassicServiceTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 43, Failures: 0, Errors: 0, Skipped: 0 (first run also downloaded dependencies).
2. `mvn -B checkstyle:check` (default Chinese locale)
   - Result: BUILD FAILURE, 161 violations, all `ImportOrder: 'java.*' should be separated from previous imports` across unrelated pre-existing files. Cause: the Chinese-localized Checkstyle message does not match the English-message suppression regex in `tools/checkstyle/checkstyle.xml`; none of the violations are in `services/elb/` files.
3. `MAVEN_OPTS="-Duser.language=en -Duser.country=US" mvn -B checkstyle:check`
   - Result: BUILD SUCCESS. 0 Checkstyle violations across all four source roots.
4. `MAVEN_OPTS="-Duser.language=en -Duser.country=US" mvn -B test -Dtest=ElbClassicIntegrationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 23, Failures: 0, Errors: 0, Skipped: 0.
5. `MAVEN_OPTS="-Duser.language=en -Duser.country=US" mvn -B test -Dtest=ElbClassicAccountIsolationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 2, Failures: 0, Errors: 0, Skipped: 0.
6. `python tools/docs/regen_action_docs.py --strict`
   - Result: exit 0, no warnings.
7. `python tools/docs/check_service_matrix.py --strict`
   - First run: warning that `elb-classic` documents 20 operations while the handler has 25 (exit 0 with warning). Updated `docs/services/index.md` count to 25; second run: exit 0, no warning.
8. `python tools/partition/partition_literals.py --check`
   - Result: exit 0, "partition literals match baseline.tsv (150 gated occurrence(s) remaining)".

## Not verified / notes

- Full `mvn test` suite and Quarkus `@QuarkusTest` suites outside ELB were not run (very large; first-time build took about 28 minutes on this connection).
- `compatibility-tests` SDK suite was not run; integration tests use raw Query-protocol form POSTs (RestAssured), matching the existing ELB Classic integration test style. An AWS SDK v2 client call for these five actions was not exercised.
- Persistence across a restart (Jackson JSON round-trip of `policies` and listener `policyNames`) was not explicitly tested, though the new fields follow the existing model/POJO pattern already persisted in `elb-load-balancers.json`.
- Native image build, Docker-based tests, `make docs-test` (pytest) and `make` targets were not run (`make` is not installed on this machine; the underlying Python checks were run directly).
- The no-load-balancer sample catalog uses the 11 AWS-published predefined SSL policies (9 named `ELBSecurityPolicy-*` and 2 named `ELBSample-*`, e.g. `ELBSecurityPolicy-2016-08`, `ELBSample-ELBDefaultCipherPolicy`, `ELBSample-OpenSSLDefaultCipherPolicy`), matching the recorded AWS response and the Classic ELB user guide, rather than prefixing all eleven names with `ELBSample-`.
- The lazy full clone was replaced by a depth-1 shallow clone (`--depth 1 --single-branch --branch main`) because the full pack was downloading too slowly; the commit exists only in the local clone.
- No secrets or private data are included.

## Review fixes (second commit)

Review: `G:/test/opensourceaid/ops/evidence/osa-t12/review.md` returned REQUEST CHANGES with two required findings and one low-severity coverage request.

- New commit: `8699e68c54f37d67960032f4baf8d3c180bbb265` on `osa/osa-t12` (on top of `96faf05d6fcb4754c690106f73bffd9020f652e0`, history not amended).
- Message: `fix(elb): require listener policy list and reject XML-unsafe cookie names`
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (no AI attribution trailers).

### Changes in the review-fix commit

| File | Change |
|------|--------|
| `src/main/java/io/floci/aws/services/elb/ElbClassicQueryHandler.java` | Added `listSupplied` (bare `PolicyNames` key or any indexed member key). `SetLoadBalancerPoliciesOfListener` now returns 400 `ValidationError` when `PolicyNames` is omitted, and passes the non-blank member values (`AwsQueryLists.values`) so an explicitly empty `PolicyNames=` or `PolicyNames.member.1=` parses as an empty list. |
| `src/main/java/io/floci/aws/services/elb/ElbClassicService.java` | `setLoadBalancerPoliciesOfListener` rejects a null policy list with 400 `ValidationError` before mutating the listener (direct-caller guard). `createAppCookieStickinessPolicy` rejects `CookieName` values containing characters forbidden by XML 1.0 (`XmlBuilder.isForbiddenAt`: control characters other than tab/LF/CR, U+FFFE, U+FFFF, unpaired surrogates) with 400 `ValidationError` whose message spells the code point as `0xXXXX` and never embeds the character. Invalid policy name message no longer echoes the raw name. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicServiceTest.java` | Added tests: omitted policy list keeps the enabled association; explicit empty list clears (existing); HTTPS accepts stickiness and replacing one stickiness policy with another works; TCP and SSL listeners both rejected; XML-forbidden cookie names (`\u0001`, `\uFFFF`, unpaired `\uD800`) rejected without storing a policy and with a message free of forbidden characters; JSON round trip with both policy types and listener association; legacy record missing `policies` and `policyNames` reads with empty defaults. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicIntegrationTest.java` | Fixed the empty-list request to actually send `PolicyNames=`. Added checks: omitted `PolicyNames` returns 400 and preserves the enabled policy; forbidden cookie name returns parseable 400 `ValidationError` without the control character, both describe responses stay parseable, and the policy is not stored (`PolicyNotFound`); explicit `PolicyNames=` clears the listener (`<PolicyNames></PolicyNames>`); empty numbered list `PolicyNames.member.1=` clears it as well; deletion then succeeds. |
| `docs/services/elb-classic.md` | Documented the required `PolicyNames` parameter, explicit-empty clearing, and the XML-safe cookie name rule. |

### Commands run and outcomes (review fixes)

All Maven commands used `G:/test/work/tools/apache-maven-3.10.0/bin/mvn` with `MAVEN_OPTS="-Duser.language=en -Duser.country=US"` (English locale avoids the pre-existing localized-Checkstyle suppression bug noted above).

1. `mvn -B checkstyle:check test -Dtest=ElbClassicServiceTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Checkstyle: 0 violations. Tests run: 51, Failures: 0, Errors: 0, Skipped: 0.
2. `mvn -B test -Dtest=ElbClassicIntegrationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 23, Failures: 0, Errors: 0, Skipped: 0.
3. `mvn -B test -Dtest=ElbClassicAccountIsolationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 2, Failures: 0, Errors: 0, Skipped: 0.
4. `python tools/docs/regen_action_docs.py --strict`
   - Result: exit 0, no warnings.
5. `python tools/docs/check_service_matrix.py --strict`
   - Result: exit 0, no warnings.
6. `python tools/partition/partition_literals.py --check`
   - Result: exit 0, "partition literals match baseline.tsv (150 gated occurrence(s) remaining)".

### Still not verified

Same gaps as above: full `mvn test` suite, AWS SDK compatibility suite, native build, Docker tests, and a real storage-file restart (the persistence round trip uses `JacksonConfig.jsonMapper()`, the storage JSON mapper, rather than a new `ClassicLoadBalancer` service instance over a persistent file). The default-locale `checkstyle:check` still reports the same 161 pre-existing ImportOrder false positives across unrelated files; English-locale checkstyle is clean.

## Round-2 review fixes (third commit)

Review: `G:/test/opensourceaid/ops/evidence/osa-t12/review-round2.md` returned REQUEST CHANGES; independent round-2 tests: `G:/test/opensourceaid/ops/evidence/osa-t12/tests-round2.md`.

- New commit: `43d455050b13ee4144c8f0efd65d2e1addff5b76` on `osa/osa-t12`, on top of `8699e68c54f37d67960032f4baf8d3c180bbb265` (history not amended).
- Message: `fix(elb): reject malformed listener policy lists and sanitize error XML`
- Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (no AI attribution trailers).

### Changes in the round-2 fix commit

| File | Change |
|------|--------|
| `src/main/java/io/floci/aws/services/elb/ElbClassicQueryHandler.java` | Replaced `listSupplied` + `AwsQueryLists.values` with `policyNamesParam`: presence and extraction now use the scalar-member rules. The bare `PolicyNames=` marker (empty value) and numbered members with empty values (`PolicyNames.member.1=` / `PolicyNames.1=`) yield an explicit empty list (clear). Numbered nonempty values, including whitespace `" "`, reach policy lookup unchanged (so `%20` yields 400 `PolicyNotFound` and leaves the listener intact). Malformed nonempty forms (bare nonempty `PolicyNames=name`, nested member fields such as `PolicyNames.member.1.Name=...`, other `PolicyNames.*` keys, or bare marker mixed with numbered members) return 400 `ValidationError` before mutation. `xmlError` now passes the message through `XmlBuilder.cleaned`, so echoed forbidden characters (e.g. U+0001 in `CookieExpirationPeriod` or unknown policy names) are replaced by U+FFFD and the error XML stays parseable with its error code. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicIntegrationTest.java` | Added request-level assertions for `PolicyNames.member.1=" "` (400 `PolicyNotFound`), bare nonempty `PolicyNames=sticky-app` (400 `ValidationError`), and nested `PolicyNames.member.1.Name=sticky-app` (400 `ValidationError`), each followed by an XML-path check that the listener still enables `sticky-app`. Added parsed checks for the two post-rejection describe responses (listener policy, both policy collections, both policy descriptions). Added error-boundary tests with U+0001 in `CookieExpirationPeriod` (`ValidationError`) and in unknown policy names for both describe and set (`PolicyNotFound`), asserting the error body parses via the XML path, contains no U+0001, and that the listener association survives the failed set. Added `assertListenerPolicyIs` helper. |
| `src/test/java/io/floci/aws/services/elb/ElbClassicServiceTest.java` | Added `setListenerPoliciesTreatsAWhitespaceNameAsUnknownAndKeepsTheEnabledOne` (400 `PolicyNotFound`, association preserved). |
| `docs/services/elb-classic.md` | Documented explicit-empty clearing via `PolicyNames=` or empty numbered members and rejection of malformed nonempty forms. |

### Commands run and outcomes (round-2 fixes)

All Maven commands used `G:/test/work/tools/apache-maven-3.10.0/bin/mvn` with `MAVEN_OPTS="-Duser.language=en -Duser.country=US"`.

1. `mvn -B checkstyle:check test -Dtest=ElbClassicServiceTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Checkstyle: 0 violations. Tests run: 52, Failures: 0, Errors: 0, Skipped: 0.
2. `mvn -B test -Dtest=ElbClassicIntegrationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 23, Failures: 0, Errors: 0, Skipped: 0.
3. `mvn -B test -Dtest=ElbClassicAccountIsolationTest -DfailIfNoTests=false`
   - Result: BUILD SUCCESS. Tests run: 2, Failures: 0, Errors: 0, Skipped: 0.
4. `python tools/docs/regen_action_docs.py --strict`
   - Result: exit 0, no warnings.
5. `python tools/docs/check_service_matrix.py --strict`
   - Result: exit 0, no warnings.
6. `python tools/partition/partition_literals.py --check`
   - Result: exit 0, "partition literals match baseline.tsv (150 gated occurrence(s) remaining)".

Focused total after round-2 fixes: 77 tests (52 service + 23 integration + 2 account isolation), all passing.

### Still not verified

Same gaps as above: full `mvn test` suite, AWS SDK compatibility suite, native build, Docker tests, and a real storage-file restart.
