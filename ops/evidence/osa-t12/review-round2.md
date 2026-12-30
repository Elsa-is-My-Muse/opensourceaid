# Classic ELB cookie stickiness review, round 2

**Verdict — REQUEST CHANGES**

Both required round-one cases are fixed for the specified inputs. A related parsing regression still lets a nonempty request disable stickiness, and two new error paths can return malformed XML.

Reviewed the five-file fix in `96faf05..8699e68` and all ten files in `0aee5cc..8699e68` on `osa/osa-t12`, ending at `8699e68c54f37d67960032f4baf8d3c180bbb265`. Java locations are relative to `src/main/java/io/floci/aws/services/elb/` or the corresponding test package. Shared helpers are under `src/main/java/io/floci/aws/core/common/`.

## Findings by severity

### 1. High — Nonempty policy input can silently clear and persist the listener

`ElbClassicQueryHandler.java:258-263,640-641`, `AwsQueryLists.java:37-44,53-61,88-96,204-206`, `ElbClassicService.java:672-683,712-713`

With an enabled policy, a numbered value of one space (`PolicyNames.member.1=%20`) now returns success and removes the association. The previous handler used `sentValues`, so the service looked up the supplied name, failed with `PolicyNotFound`, and left the listener intact. The new `values` drops every `isBlank()` value, including nonempty strings. This regression affects the normal numbered string format.

The presence check also accepts any bare value, such as `PolicyNames=sticky-app`, and nested keys such as `PolicyNames.member.1.Name=sticky-app`. Neither yields a scalar member in the value reader. In each case the service receives an empty list and persists a clear. The local model defines a list of strings in `src/main/aws-sdk-models/elasticloadbalancing.json:75,84`.

Use the same scalar-member rules for presence and extraction. Accept the bare empty marker and genuinely empty numbered values. Reject malformed nonempty forms before mutation and let nonempty numbered names reach validation or lookup. Add request-level assertions that these inputs fail and the original association survives. The concern is the unintended state change. No live AWS behavior is assumed for malformed requests.

### 2. Medium — Other policy errors can still contain forbidden XML characters

`ElbClassicQueryHandler.java:137-138,685-691,712-723`, `ElbClassicService.java:716-720`, `XmlBuilder.java:119-139,147-155,172-181`

An invalid `CookieExpirationPeriod` containing U+0001 is echoed by `longOrNull`. A requested unknown policy name containing that character is echoed by `policyNotFound` in describe and set operations. The Classic error writer passes the message directly to `elem`, which escapes markup but retains U+0001. Clients can therefore receive HTTP 400 and fail to parse the expected `ValidationError` or `PolicyNotFound`. This affects the individual error response only. The cookie-name storage fix remains effective.

Clean the message at the Classic XML error boundary with the existing `XmlBuilder.cleaned` helper or omit unsafe input from these messages. Assert the expected code through an XML path for both cases.

### 3. Low — Post-rejection describe checks only inspect HTTP status

`ElbClassicIntegrationTest.java:614-652`

The test parses the rejection and the later filtered `PolicyNotFound` error. The two intervening successful describes only assert HTTP 200. Those checks would accept an unreadable body. Reuse the XML path assertions for the existing listener association and policy names on both responses. The service's pre-storage check and the negative lookup already give strong evidence that the bad cookie cannot reach either document.

## Round-one fixes and coverage

- **Omission and explicit clearing.** `ElbClassicQueryHandler.java:252-263` rejects a missing list with HTTP 400 `ValidationError`. `ElbClassicService.java:664-671` rejects a null list before mutation. `ElbClassicIntegrationTest.java:593-612,654-742` checks preservation, in-use deletion refusal, clearing via `PolicyNames=`, reassignment, clearing via `PolicyNames.member.1=`, successful deletion and subsequent lookup failure. `ElbClassicServiceTest.java:810-821` checks the direct caller guard.
- **Cookie names.** `ElbClassicService.java:553-571` applies `XmlBuilder.isForbiddenAt` before adding a policy. The 400 message gives a hexadecimal value and position without interpolating the character. `ElbClassicServiceTest.java:858-871` checks U+0001, U+FFFF and a lone high surrogate, the error code and status, safe message text and an unchanged map. Both describe writers read the unchanged state.
- **Persistence and protocols.** `ElbClassicServiceTest.java:823-855,873-901` checks the exact HTTPS assignment before and after replacement, and both 409 and `InvalidConfigurationRequest` for TCP and SSL. The JSON test checks two keys, the duration type, both attribute values and the assigned listener on a newly deserialized object. The legacy case checks empty defaults on the balancer and its surviving listener. These are meaningful assertions. A file-backed restart remains unverified.

## Remaining review checks

The five actions use Classic routing, the 2012-06-01 namespace and response metadata. The describe writers retain the nested policy attributes, listener names and separate application, duration and other collections. Duplicate names, the 100-policy limit, missing resources, negative duration, multiple stickiness policies and deletion while enabled retain the reviewed error codes. The sample catalog is unchanged since round one, with nine security policies and two sample policies sharing 93 ordered attributes. Named balancers read their own policy maps. The service guide and matrix agree on 25 operations and document the control-plane scope.

`dev-report.md` and `tests-round2.md` report 76 passing focused tests, clean English-locale Checkstyle and passing documentation and partition checks. I relied on the supplied reports for execution results. The full suite and SDK interoperability remain unverified.

**Review constraints.** I changed no repository files. I ran no builds, tests or probes and wrote, generated or compiled no test or probe programs. I wrote only this report. I made no commit, push, PR or upstream contact.
