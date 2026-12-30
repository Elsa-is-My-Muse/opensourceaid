# Classic ELB cookie stickiness review, round 3

**Verdict — APPROVE**

All three round-two findings are resolved. I found no blocking defect or regression in the four-file fix (`8699e68..43d4550`) or the ten-file feature diff (`0aee5cc..43d4550`). I reviewed branch `osa/osa-t12` at `43d455050b13ee4144c8f0efd65d2e1addff5b76` for osa-t12.

Java references use the `io/floci/aws/services/elb` source and test packages. Shared helpers are under `io/floci/aws/core/common`.

## Open findings by severity

No high or medium findings.

**Low, optional test coverage** — `ElbClassicQueryHandler.java:655-677`, `ElbClassicIntegrationTest.java:628-664,773-820`. The handler rejects a bare empty marker combined with a numbered member. The integration test exercises each form separately. A request combining `PolicyNames=` and `PolicyNames.member.1=sticky-lb` while `sticky-app` is active would exercise the mixed-form guard directly. Assert 400 `ValidationError` and read back `sticky-app`. The current implementation already handles this case.

## Round-two findings in severity order

1. **High, resolved — unintended listener clearing.** `ElbClassicQueryHandler.java:253-261,642-678` uses the same scalar pattern as `AwsQueryLists.java:37-40,48-61` for numbered keys. Omission, a nonempty bare value and nested fields fail before the service call. The bare empty marker and all-empty numbered members produce an empty list. Both `PolicyNames.member.N` and `PolicyNames.N` preserve nonempty values, including whitespace. `ElbClassicService.java:664-713` checks the names, listener and protocol before assigning and persisting. `ElbClassicIntegrationTest.java:57-69,607-664,761-848` verifies error codes and preservation, in-use deletion refusal, each clear after assignment, and successful deletion. `ElbClassicServiceTest.java:810-834` independently checks null and whitespace inputs against an enabled listener.
2. **Medium, resolved — malformed error XML.** `ElbClassicQueryHandler.java:138-139,721-728,748-759` routes the invalid duration and unknown policy errors through `XmlBuilder.cleaned` before ordinary XML escaping. `XmlBuilder.java:119-155` replaces XML-forbidden characters with U+FFFD. `ElbClassicIntegrationTest.java:719-759` parses the error code for U+0001 in the duration and in unknown names on both describe and set, checks HTTP 400 and absence of the raw control character, and reads back the association after the failed set.
3. **Low, resolved — post-rejection response checks.** `ElbClassicIntegrationTest.java:666-717` parses both successful describe responses after the rejected cookie. It checks the listener association, the application and duration policy names in their respective collections, and both names in the policy descriptions. A filtered lookup for the rejected name returns `PolicyNotFound`. These assertions would catch an unreadable response or lost state.

## Full-diff regression review

- `ElbClassicQueryHandler.java:60-73,129-139,207-261,463-502,739-759` retains Classic routing, namespace and response metadata. Empty collections remain present. The policy description writer preserves nested attributes. The unsupported-operation test now exercises the still-unsupported generic create action, and the v2 routing check remains in place (`ElbClassicIntegrationTest.java:884-948`).
- `ElbClassicService.java:361-394,536-732,783-788` keeps an existing listener on identical retries, checks all listeners before deleting a policy, and uses the existing regional persistence path. Creation shares the duplicate-name and 100-policy checks. Named balancers use their own policy maps. The unscoped sample catalog remains separate (`ClassicSamplePolicies.java:25-170`).
- `ElbClassicServiceTest.java:836-914` covers protocol rejection, HTTPS replacement, forbidden cookie characters, JSON round-trip and legacy defaults. The guide and matrix agree on 25 Classic actions and describe the control-plane scope.

## Verification limits

`dev-report.md` reports 77 passing focused tests (52 service, 23 integration, 2 account isolation), clean English-locale Checkstyle and passing documentation and partition checks. These results are supplied evidence. Full-suite, SDK, native, Docker and file-backed restart behavior remain unverified.

I changed no repository files and ran no builds, tests or probes. I wrote, generated and compiled no test or probe programs. I wrote only this report and made no commit, push, PR or upstream contact.
