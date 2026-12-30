# Test evidence — osa-t11 — pylessard/python-udsoncan #321 + #322

- Task: osa-t11 — UDS `Response` code classification: unknown negative codes treated as positive (#321)
  and code 0x00 accepted in a negative response (#322)
- Developer: developer-1 (Claude, deepseek-flash[1m])
- Upstream issues:
  - https://github.com/pylessard/python-udsoncan/issues/321
  - https://github.com/pylessard/python-udsoncan/issues/322
- Branch: `osa/osa-t11` commit `589acb1` (base `2af93f3`), clone `G:\test\work\upstream\udsoncan`
- Date: 2026-12-30
- Environment: Windows 11, Python 3.13.7, python-can 4.6.1, stdlib `unittest` (no extra install needed)

## Change summary

`udsoncan/Response.py`:
- `Response.__init__`: `self.positive = code == Response.Code.PositiveResponse` (previously
  `not Response.Code.is_negative(code)`, which was True for every code not listed in `ResponseCode`,
  e.g. vehicle-manufacturer-specific negative codes 0x80–0xFE such as 0xF1). `get_payload()` now
  builds `7F <sid> <code>` for unknown negative codes instead of a positive response.
- `Response.from_payload`: a negative response whose code byte is 0x00 is marked invalid
  (`invalid_reason` mentions 0x00/PositiveResponse), so `Client` raises `InvalidResponseException`
  instead of `NegativeResponseException("PositiveResponse (0x0)")`.

Tests:
- `test/test_response.py`: `test_only_zero_code_is_positive` (9 codes), `test_make_payload_unknown_negative_code`,
  `test_from_payload_unknown_negative_code_is_valid_and_negative`,
  `test_from_payload_negative_with_positive_response_code_is_invalid`.
- `test/client/test_client.py`: `test_negative_response_with_positive_response_code_is_invalid`
  (client raises `InvalidResponseException`) and `test_unknown_negative_response_code_from_server`
  (server-side `Response(..., 0xF1)` produces a negative response raising `NegativeResponseException`).

## Reproduction before the fix

With `udsoncan/Response.py` checked out from base `2af93f3`:

```
Response(ClearDiagnosticInformation, 0xF1).positive  -> True   (expected False)
Response(ClearDiagnosticInformation, 0xF1).get_payload().hex() -> "54"  (expected "7f14f1")
Response.from_payload(bytes.fromhex("7f1400")).valid -> True   (expected False)

python -m unittest test.test_response
FAILED (failures=8)   # 3 new tests, 8 subtest failures

python -m unittest test.client.test_client.TestClient.test_negative_response_with_positive_response_code_is_invalid
ERROR: NegativeResponseException: ... PositiveResponse (0x0)  (expected InvalidResponseException)
```

## After the fix

```
$ python -m unittest discover -s test
Ran 960 tests in 17.626s
OK (skipped=8)

$ python -m unittest test.client.test_client
Ran 20 tests in 14.604s
OK
```

The 8 skips are the pre-existing platform/optional-dependency skips (same as base: 954 tests, 8 skipped).

## Upstream policy / status notes

- No CONTRIBUTING.md or AI policy file in the repository; PRs are accepted directly (recent community PRs
  #311–#319 were handled by the maintainer).
- Both issues were filed on 2026-12-30 by the same reporter with suggested fixes and no linked PR at the time
  of starting. Before submission the owner must re-check whether the reporter opened a PR in the meantime
  (de-duplication gate).

## Not verified

- `test_connection.py` ISO-TP socket tests are included in discovery only when a socket is available; they
  are skipped on this host as on base. No hardware/CAN bus testing.
