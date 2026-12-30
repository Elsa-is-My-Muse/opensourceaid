# Classic ELB cookie stickiness review

**Verdict — REQUEST CHANGES**

Reviewed all ten files in `0aee5cc..96faf05d6fcb4754c690106f73bffd9020f652e0` on `osa/osa-t12` for osa-t12, plus the surrounding Query, XML, listener and storage code and the supplied `dev-report.md`. Java locations below are relative to `src/main/java/io/floci/aws/services/elb/` or its corresponding test package.

## Findings by severity

### 1. High — Missing required policy list silently disables stickiness

`ElbClassicQueryHandler.java:252-259`, `ElbClassicService.java:662,700-701`, `ElbClassicIntegrationTest.java:605-613`

With a policy already enabled, a request containing only the load balancer name and port reaches `memberList` with no numbered members. The handler passes an empty list to the service, which clears and persists the listener's policies and returns success. The integration test labels this request an empty list but omits the field entirely.

The AWS Classic API reference for `SetLoadBalancerPoliciesOfListener` marks `PolicyNames` required. Botocore's `QuerySerializer._serialize_type_list` in `botocore/serialize.py:350-354` represents an explicitly empty list as `PolicyNames=`. Floci's `QueryForm` preserves that distinction, but `core/common/AwsQueryLists.java:53-61` only reads indexed keys.

Require a supplied list before mutating the listener. Keep numbered members and the explicit empty form working. Cover both cases with a policy already enabled. Omission should return a 400 validation error and preserve the association, while an explicit empty list should succeed and permit deletion. This recommendation follows the published contract and serializer. No live AWS request was made.

### 2. Medium — Stored application cookie names can produce invalid XML

`ElbClassicService.java:554-562`, `ElbClassicQueryHandler.java:239,485`, `core/common/XmlBuilder.java:141-155,172-181` under `src/main/java/io/floci/aws/`

The create path accepts any nonempty cookie name. A name containing an XML 1.0 forbidden character such as U+0001 survives form decoding and is persisted. Both `DescribeLoadBalancerPolicies` and the existing `DescribeLoadBalancers` then include it verbatim in a text node. The XML builder escapes markup but leaves these characters unchanged. An SDK cannot parse the resulting document, including an unfiltered list containing this balancer. The policy need never be attached.

Reject forbidden characters before storage with a parseable validation error. Cover the invalid input and confirm that both describe responses remain parseable. The existing `XmlBuilder.isForbiddenAt` documents the relevant character rule from XML 1.0 section 2.2.

### 3. Low — Persistence coverage gap

`ElbClassicServiceTest.java:77-80,633-645,769-780`, `model/ClassicLoadBalancer.java:54,123-126`, `model/ClassicListener.java:25,53-56`

The new tests check live in-memory objects. The account isolation tests do not exercise the new policy fields. A storage round trip with both policy types, one assigned listener and an older record missing both fields would cover restart behavior and backward compatibility. This is a coverage recommendation. I found no serialization defect in the model changes.

## Other review results

- All five actions use the existing Classic dispatch and 2012-06-01 namespace. The success wrappers, metadata, indexed policy descriptions and attributes, listener `PolicyNames`, and separate application, duration and other policy collections have the expected structure. Empty collections remain present. Classic routing and ELB v2 selection are unchanged.
- Both create actions share the duplicate-name check and 100-policy limit per balancer. An omitted duration becomes zero. Negative durations and missing cookie names are rejected. The service uses 400 for missing load balancers, policies and listeners, duplicate names and quota errors. Enabled deletion, multiple distinct stickiness policies and non-HTTP/HTTPS front ends return 409. Deletion checks all listeners and tolerates an absent policy. Identical listener retries retain the original listener and its bindings.
- The sample catalog matches the AWS Emulator Evaluation Suite recording in `wire/elb/describe-load-balancer-policies.json` on inspection. It contains nine `ELBSecurityPolicy-` and two `ELBSample-` entries with 93 ordered attributes each. I compared the attribute list and enabled sets visually. Named balancer queries use their own policy map.
- Policy writes call the existing account- and region-scoped persistence path. The reflection annotations, constructors, typed accessors and empty defaults support older records. The service documentation and matrix agree on 25 actions and retain the control-plane limitation.
- The developer reported 43 service, 23 integration and two isolation tests passing. The report leaves SDK interoperability and restart behavior unverified. The new tests also leave HTTPS acceptance, SSL rejection and replacement of one enabled policy with another uncovered.

**Review constraints respected.** No repository files were changed. No builds, tests or probes were run, written, generated or compiled. Only this review report was written. No upstream contact, commit, push or PR was made.
