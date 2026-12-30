# Test evidence — osa-t01 — pylessard/python-can-isotp #146

- Task: osa-t01 — "ISO-TP recv timeout should not expire mid-reception (#146)"
- Developer: developer-1 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/pylessard/python-can-isotp/issues/146
- Branch: `osa/osa-t01` commit `43c47ab` (base `762a7ff`)
- Date: 2026-12-30
- Environment: Windows 11, Python 3.13.7, Git Bash (no CAN hardware required; tests use the in-process TransportLayer pair)

## Change summary

`isotp/protocol.py` — `TransportLayerLogic.recv()`: when a blocking `recv(timeout=...)`
times out while the reception state machine is not idle (`is_rx_active()`), keep waiting
until the message is queued or the reception aborts, instead of returning `None` in the
middle of an ISO-TP message. Non-blocking calls and timeouts while idle are unchanged.

`test/test_transport_layer.py` — 3 new tests:
- `test_recv_blocking_timeout_when_idle`
- `test_recv_timeout_does_not_abort_ongoing_reception` (100-byte payload, receiver stmin=50 ms, recv timeout 50 ms)
- `test_recv_timeout_returns_none_when_reception_aborted`

## Reproduction before the fix

With `isotp/protocol.py` reverted to base (test file kept):

```
$ python -m unittest test.test_transport_layer.TestTransportLayerStackAgainstStack.test_recv_timeout_does_not_abort_ongoing_reception -v
FAIL: test_recv_timeout_does_not_abort_ongoing_reception
AssertionError: None != bytearray(b'\x00\x01\x02...abc')
Ran 1 test — FAILED (failures=1)
```

The receiver returned `None` at 50 ms even though the 100-byte frame was still arriving (~650 ms total).

## After the fix

Targeted class:

```
$ python -m unittest test.test_transport_layer -v
Ran 17 tests in 9.677s
OK
```

Full suite:

```
$ python -m unittest discover -s test -t .
Ran 172 tests in 34.260s
OK (skipped=31)
```

The 31 skips are the pre-existing hardware/socketcan/Windows tests (socketcan bind not available on this platform).

## Not verified

- No test on real CAN hardware or on Linux `vcan0` (not available on this Windows host); the change is in the transport-layer state logic, which these in-process tests exercise directly.
- No `isotp.socket` (kernel ISO-TP) tests were affected; that path has its own `recv`.

## Review round 2 (commit `63fcff4`)

Codex review (ops/evidence/osa-t01/review.md) requested changes; see resolution.md. Amended commit
`63fcff4`: extension only on a started threaded layer, tied to the originating reception via
`rx_reception_count`, replacement transfers left for the next read, manual-mode and replacement tests
added. Re-verified: `test.test_transport_layer` 19 tests OK; full suite 174 tests OK (skipped=31).

## Review round 3 (commit `10dc1d7`)

Second amended review (ops/evidence/osa-t01/review.md) still requested changes (completed A followed by B
returned `None, A, B`; interrupting single frame satisfied the expired read; tests could mask reader
errors). Amended commit `10dc1d7`: payloads are tagged with their originating reception
(`_rx_receptions` + `_rx_lock`), the expired read consumes only a payload tagged with the reception it
waited for, and tests use a `spawn_reader()` helper with bounded joins. Re-verified:
`test.test_transport_layer` 21 tests OK (repeat runs 5/5 and 3/3), full suite 176 tests OK (skipped=31).

## Review round 4 (commit `d35b180`)

Third review (ops/evidence/osa-t01/review.md) requested changes on three concurrency interleavings
(clear/stop during dequeue -> IndexError; two readers misdelivering B to the expired reader for A;
timeout-decision vs reception-id race). Amended commit `d35b180`: all rx_queue/_rx_receptions access and
reception state transitions now happen under one `threading.Condition` (RLock) with `wait()` releasing the
lock while blocking; payload and tag are always added/removed together. Added three event-coordinated
regression tests (`test_clear_during_dequeue_is_serialized`,
`test_two_readers_do_not_deliver_a_later_payload_to_the_expired_reader`,
`test_timeout_decision_and_reception_id_are_atomic`). Re-verified: `test.test_transport_layer` 24 tests OK
(3 repeats), full suite 179 tests OK (skipped=31).

## Review round 5 (commit `dfaed7b`)

Fourth review (ops/evidence/osa-t01/review.md) requested changes: error-handler recv deadlock on the
processing thread, negative blocking timeout consuming queued data, and a timing assumption in the
back-to-back test. Amended commit `dfaed7b`: `_receives_in_background()` excludes `self.main_thread`;
`recv()` raises `ValueError` for `block=True, timeout<0` before dequeue; back-to-back test waits for B's
start; added error-handler deadlock test, negative-timeout test, and a real-frame two-expired-readers test.
Re-verified: `test.test_transport_layer` 27 tests OK (3 repeats), full suite 182 tests OK (skipped=31).

## Review round 5 outcome

Codex fifth review: **APPROVE** on `dfaed7b` (27/27 transport tests, 182 discovery tests with 31 platform
skips; independent delayed-relay and competing-reader checks passed 5/5 and 10/10). One nonblocking note:
the real two-reader test's 80 ms sleep could be replaced by an explicit in-wait signal for determinism.
