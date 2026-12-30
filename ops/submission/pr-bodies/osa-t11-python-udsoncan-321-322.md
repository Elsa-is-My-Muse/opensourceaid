## Summary

Two response-code classification issues in `Response`:

- `Response(service, code)` treated every code missing from `ResponseCode` as positive, so vehicle-manufacturer-specific negative codes (for example `0xF1`) produced a positive payload (`0x54` for `ClearDiagnosticInformation`) instead of `7F 14 F1`. `Response.positive` is documented as "True if the response code is 0 (PositiveResponse)".
- `Response.from_payload()` accepted a negative response with code `0x00` (`7F xx 00`) as valid (`valid=True`, `positive=False`, `code_name=PositiveResponse`), so clients raised `NegativeResponseException` instead of `InvalidResponseException`.

Fixes #321
Fixes #322

## Changes

- `udsoncan/Response.py`
  - `Response.__init__`: `self.positive = code == Response.Code.PositiveResponse`.
  - `Response.from_payload`: a negative response whose code is `0x00` is marked invalid with an explanatory `invalid_reason`.

## Tests

- `test/test_response.py`: positivity only for code 0 across listed/unlisted codes, payload for an unknown negative code, parsing an unknown negative code, and `7F xx 00` invalid.
- `test/client/test_client.py`: `Client` raises `InvalidResponseException` for `7F 3E 00`; a server-side `Response(TesterPresent, 0xF1)` produces a negative response raising `NegativeResponseException` with code `0xF1`.

```
$ python -m unittest discover -s test
Ran 960 tests in 17.626s
OK (skipped=8)
```

The 8 skips are the same platform/optional-dependency skips as before the change.

## Notes

- Developed with AI assistance (Claude Code); I have reviewed and tested the change and will answer review comments.
- `ResponseCode.is_negative()` keeps its existing semantics for unlisted codes; callers should compare with `Response.Code.PositiveResponse` instead of negating it.
