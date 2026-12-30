# OSA task osa-t12 — independent test/verification report

Date: 2026-12-30
Repository: `G:/test/work/upstream/floci`
Branch: `osa/osa-t12`
Commit under verification: `96faf05d6fcb4754c690106f73bffd9020f652e0` (parent/base `0aee5cc`)
Verifier: independent testing worker (read-only; no code/test/doc edits)

## 1. Repository state

- `git status --short` (before and after all runs): empty output — clean.
- `git rev-parse HEAD`: `96faf05d6fcb4754c690106f73bffd9020f652e0` — matches the commit under verification.
- `git branch --show-current`: `osa/osa-t12`.
- `git log --oneline -3`: `96faf05 feat(elb): support Classic cookie stickiness policies`, `0aee5cc feat(autoscaling): cancel and roll back an instance refresh (#13067)`.
- Commit message has no AI attribution trailers; author/committer `Elsa-is-My-Muse <chenkanghao001@outlook.com>`.

## 2. Upstream issue check

Re-checked with `gh api`:

- `GET repos/floci-io/floci/issues/12888`
  - Title: `[FEAT] Classic ELB: cookie stickiness policies`
  - State: `open`
  - Assignees: none (`assignees: []`)
  - Comments: `0` (also `GET .../issues/12888/comments` returned count 0)
  - Labels: `enhancement`, `good first issue`, `elb`
  - `pull_request`: null
  - Created 2026-12-29T21:48:27Z, updated 2026-12-30T10:33:15Z, not closed.
- Timeline / events: only `labeled` events and one `cross-referenced` event pointing at sibling issue #12889 (itself `open`, no PR). No linked pull request.
- Competing PR search:
  - `gh search prs --repo floci-io/floci "12888" --state open` → `[]`
  - `gh search prs --repo floci-io/floci "stickiness" --state open` → `[]`
  - `gh search prs --repo floci-io/floci "Classic ELB" --state open` → `[]`
  - `gh search issues --repo floci-io/floci "12888"` → only issues #12888 and #12889 (both non-PR).
- Upstream was not modified in any way (no comments, labels, assignments, branches, or PRs created).

## 3. Maven build configuration

- Maven: `G:/test/work/tools/apache-maven-3.10.0/bin/mvn`
- `MAVEN_OPTS="-Duser.language=en -Duser.country=US"` set for all Maven invocations.

## 4. Commands run and results

| # | Command | Result | Counts / notes |
|---|---------|--------|----------------|
| 1 | `mvn -B test -Dtest=ElbClassicServiceTest,ElbClassicIntegrationTest,ElbClassicAccountIsolationTest -DfailIfNoTests=false` | **BUILD SUCCESS** | Combined run: Tests run 68, Failures 0, Errors 0, Skipped 0. Per class: `ElbClassicIntegrationTest` 23 tests / 0 fail / 17.92 s; `ElbClassicAccountIsolationTest` 2 tests / 0 fail / 3.185 s; `ElbClassicServiceTest` 43 tests / 0 fail / 0.304 s. Total wall time 01:16 min. |
| 2 | `mvn -B checkstyle:check` | **BUILD SUCCESS** | `You have 0 Checkstyle violations.` Total time 8.318 s. |
| 3 | `python tools/docs/regen_action_docs.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 4 | `python tools/docs/check_service_matrix.py --strict` | **PASS** (exit 0) | No output, no warnings. |
| 5 | `python tools/partition/partition_literals.py --check` | **PASS** (exit 0) | `partition literals match baseline.tsv (150 gated occurrence(s) remaining)`. |

Notes: the combined `-Dtest` run worked without needing the per-class fallback. Integration tests log harmless Docker-daemon-unreachable warnings (no Docker on this host) and still pass; the emulator started and stopped cleanly. The checkstyle run also prints a non-fatal `[WARNING] Could not transfer metadata ... from/to jvnet-nexus-releases` PKIX warning (remote repo network metadata only) and still reports BUILD SUCCESS with 0 violations.

## 5. Diff inspection (brief, read-only)

Reviewed `git diff 0aee5cc..HEAD` across all 10 changed files (953 insertions, 30 deletions): new `ClassicPolicy` model and `ClassicSamplePolicies` catalog; `policyNames` on `ClassicListener`; `policies` map on `ClassicLoadBalancer`; five new operations and validation in `ElbClassicService`; Query dispatch, parsing (`CookieExpirationPeriod` as Long, list parsing via `AwsQueryLists.sentValues`) and XML output in `ElbClassicQueryHandler`; docs updates; tests.

Findings:
- No obvious correctness defect found. Copy-on-write collections, error codes/statuses, duplicate-name limit (100), in-use delete refusal, HTTP/HTTPS-only enforcement, and single-stickiness-per-listener check all look consistent with the dev report and docs.
- Empty `PolicyNames` for disabling policies is handled correctly: `AwsQueryLists.sentValues` ignores a bare `PolicyNames=` parameter (no index), returning an empty list, and the SDK-style `PolicyNames.member.N` form is parsed in order.
- `DescribeLoadBalancers` emits `Listener.PolicyNames` and `Policies.{AppCookieStickinessPolicies,LBCookieStickinessPolicies,OtherPolicies}` inside each load balancer member; XML structure matches the integration test assertions.
- Minor, non-blocking observations (not defects): `deleteLoadBalancerPolicy` does not re-validate policy-name character format (only non-empty), and `describeLoadBalancerPolicies` with a sample-catalog name filter returns results in catalog order rather than request order. Neither affects the implemented behavior or the issue scope.

## 6. Gaps / not covered by this verification

- Full `mvn test` (all services) and Quarkus test suites outside ELB were not run (as in the dev report; heavy build).
- `compatibility-tests` (AWS SDK v2 client suite) was not run; integration tests use raw Query-protocol form POSTs.
- No restart/persistence round-trip test for `policies`/`policyNames` and no native-image or Docker-based tests were run.
- Issue #12888 is still `open`, unassigned, with no linked PR as of this verification; the local commit is not pushed anywhere.

## 7. Tracked-file integrity

The repository's tracked files were **not modified**. `git status --short` in `G:/test/work/upstream/floci` was empty both before and after all test/tool runs (only ignored Maven build outputs under `target/` were produced); no commits, branches, PRs, comments, or upstream issue changes were made. The only file written by this verification is this report, `G:/test/opensourceaid/ops/evidence/osa-t12/tests.md`.

## Verdict

**PASS** — all focused tests (68 run, 0 failures/errors/skips), checkstyle (0 violations), action-docs regeneration, service-matrix check, and partition-literals check pass on commit `96faf05d6fcb4754c690106f73bffd9020f652e0`; repository clean; issue #12888 still open with no assignees, comments, or competing PRs.
