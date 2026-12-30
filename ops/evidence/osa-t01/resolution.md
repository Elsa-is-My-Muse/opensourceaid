# osa-t01 — resolution of Codex review findings

Upstream: pylessard/python-can-isotp #146 · branch `osa/osa-t01` · amended commit `10dc1d7` (base `762a7ff`)

## Round 1 findings (first review)

1. **High — finite timeout could block forever in manual mode.** Fixed: `TransportLayerLogic._receives_in_background()`
   returns `False`; `TransportLayer` returns `self.started`. Only a started threaded layer extends the wait.
2. **Medium — wait could follow a replacement transfer.** Fixed: payloads are now tagged with the reception that
   produced them (see round 2), so an interrupted reception never consumes another transfer's payload.
3. **Medium — abort test never exercised the extended wait; no bounded cleanup.** Fixed: reader threads with
   bounded joins; the abort test waits past the timeout, asserts the reader is still alive, aborts, and asserts
   `None` is returned. Reader exceptions are captured and re-raised on the test thread.

## Round 2 findings (amended review)

1. **High — a completed A followed immediately by B returned `None, A, B`.** Fixed: every queued payload is
   recorded with the reception id that produced it (`_rx_receptions` deque, updated under `_rx_lock` together
   with `rx_queue.put`). Multi-frame completion enqueues `(payload, rx_reception_count)`; single frames enqueue
   `(payload, None)`. When the timeout expires during reception `N`, `recv()` waits until that reception is no
   longer active or has been replaced, then takes the front payload **only if its tag is `N`**
   (`_take_rx_frame_of`). A completed A is therefore returned even when B has already started or completed; B
   stays queued for the next read.
2. **Medium — an interrupting single frame satisfied the expired read.** Fixed by the same tagging: the
   interrupting single frame is tagged `None`, so the wait for reception `N` returns `None` and the single-frame
   payload stays for the next read.
3. **Low — tests could miss a reader failure or hang in manual mode.** Fixed: `spawn_reader()` captures
   exceptions and results; tests assert the `data` key exists and re-raise reader errors; the manual-mode test
   runs each `recv()` in a bounded-join thread (no private-helper dependency, no unbounded direct call).

## Regression tests added

- `test_back_to_back_completions_return_both_messages` — A's final CF and B's First Frame are sent back-to-back
  while the reader is in the extended wait; reads must return A then B with no errors.
- `test_interrupting_single_frame_is_left_for_next_read` — a single frame aborts A; the expired read returns
  `None`, `ReceptionInterruptedWithSingleFrameError` is raised, and the single frame is returned by the next read.
- `test_recv_timeout_does_not_follow_replacement_transfer` — replacement First Frame + CFs: expired read returns
  `None`, the replacement is returned by the next read.
- `test_recv_timeout_in_manual_mode_stays_finite` — `TransportLayerLogic` and unstarted `TransportLayer`,
  `timeout=0` and `0.01`, bounded join.
- Stack tests: success (`recv` returns the full payload after a short timeout) and abort (reader alive after
  timeout, then `None`) both use `spawn_reader` with bounded joins.

## Verification (commit `10dc1d7`)

```
$ python -m unittest test.test_transport_layer -v
Ran 21 tests in 10.241s — OK

$ python -m unittest discover -s test -t .
Ran 176 tests in 34.761s — OK (skipped=31: pre-existing Windows/socketcan skips)
```

Repeat runs: `TestRecvTimeoutSingleLayer` passed 5/5 times; the two threaded stack tests passed 3/3 times.
Against the previous amended commit (`63fcff4`) both new regression tests fail as expected:
`test_back_to_back_completions_return_both_messages` returns `None` instead of A, and
`test_interrupting_single_frame_is_left_for_next_read` returns the single frame from the expired read.

Line endings: CRLF on both base and branch; `git diff --check` clean with `core.whitespace=cr-at-eol`.
