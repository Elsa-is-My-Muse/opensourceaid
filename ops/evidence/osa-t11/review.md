# osa-t11 · python-udsoncan #321 and #322

**Verdict — APPROVE**

Reviewed `2af93f3..589acb1` on `osa/osa-t11`. Both reported failures are fixed. The diff changes only the response constructor, negative response parser and their tests. No blocking findings.

## Findings

- **Low, nonblocking — The helper still tests membership in the known negative codes.** `udsoncan/ResponseCode.py:176–186` returns false for an unlisted code such as `0xF1` on both revisions. Callers therefore cannot infer positivity by negating `is_negative()`. The constructor now implements the documented zero-only rule directly at `udsoncan/Response.py:110–123`. I found no remaining in-tree callers of the helper. Keeping its existing semantics avoids an unrelated API change. A short clarification in its comment would help future callers.
- **Optional test improvement.** `test/client/test_client.py:304–311` catches the wrong wire format through TesterPresent. Also consider the reporter's `clear_dtc()` case, where the old positive encoding was accepted as success because that service requires no response data. I verified this path independently.

## Correctness and compatibility

- **#321.** At `udsoncan/Response.py:119,143–152`, only zero selects the positive service ID. The reporter's `Response(ClearDiagnosticInformation, 0xF1)` produced `54` on base and `7F 14 F1` on the patch. In a queue-backed client, `clear_dtc()` changed from a false success to `NegativeResponseException` carrying code 241.
- **#322.** At `udsoncan/Response.py:195–224`, `7F 10 00` is invalid and nonpositive. The parser retains the original payload, service, code, name and reason. Valid positive responses, unknown nonzero negative codes, truncated frames and unknown service IDs retained their expected behavior.
- **Client behavior.** `udsoncan/client.py:178–195,2253–2257,2292–2345` checks validity before service matching and negative-response handling. Unknown nonzero codes follow the negative path. A malformed zero code follows the invalid path. Disabling the respective exception returns the flagged response. Suppression without waiting skips parsing. With `wait_nrc=True`, both exception paths remain active and positive results are suppressed. Pending code `0x78` still invokes its callback and waits for the final frame.

## Verification

- Ran `python -m unittest discover -s test` in temporary Git archives on Windows with Python 3.13.7. Original base ran 954 tests with 8 skips. The patch ran **960 tests, 952 passed and 8 skipped**. Neither suite had failures.
- With amended tests on base, `test/test_response.py:98–130` produced eight failures including subtests. Parsing an unknown nonzero negative already worked on base. Both new client tests at `test/client/test_client.py:297–311` errored on base with the wrong exception type. All 18 response tests and both targeted client tests passed on the patch.
- Checked every byte value for TesterPresent and ClearDiagnosticInformation, covering 512 construction and round-trip cases plus 512 direct negative frames. Exercised 288 client combinations across configured standard versions, suppression modes, both exception switches, four final responses and an optional pending frame. Also checked a wrong service ID, malformed zero with trailing data and suppression on a service without subfunctions.
- Tests follow the existing unittest and paired client/server conventions. Two files retain their committed CRLF endings, which default Git whitespace checking flags. The check passes with `core.whitespace=cr-at-eol`. No repository-specific contribution, assignment or AI rule was found. No upstream files were modified. Verification used simulated traffic and did not cover physical CAN hardware or the skipped tests.
