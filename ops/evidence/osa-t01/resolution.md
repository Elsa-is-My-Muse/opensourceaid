# osa-t01 — resolution of Codex review findings

Upstream: pylessard/python-can-isotp #146 · branch `osa/osa-t01` · amended commit `dfaed7b` (base `762a7ff`)

## Round 1 findings (first review)

1. **High — finite timeout could block forever in manual mode.** Fixed: `TransportLayerLogic._receives_in_background()`
   returns `False`; `TransportLayer` returns `self.started`. Only a started threaded layer extends the wait.
2. **Medium — wait could follow a replacement transfer.** Fixed via per-reception payload tagging (see round 2/3).
3. **Medium — abort test never exercised the extended wait; no bounded cleanup.** Fixed: reader threads with
   bounded joins; abort test waits past the timeout and asserts the reader is still alive.

## Round 2 findings (amended review)

1. **High — a completed A followed immediately by B returned `None, A, B`.** Fixed: payloads carry the id of the
   reception that produced them and the expired read consumes only its own reception's payload (see round 3 for
   the synchronization).
2. **Medium — an interrupting single frame satisfied the expired read.** Fixed: single frames are tagged `None`,
   so the wait for reception `N` returns `None` and leaves the single-frame payload for the next read.
3. **Low — tests could miss a reader failure or hang in manual mode.** Fixed: `spawn_reader()` captures result
   or exception; tests assert the `data` key and re-raise reader errors; manual-mode test uses bounded joins.

## Round 3 findings (third review)

1. **High — a concurrent clear/stop could make `recv()` raise `IndexError`.** Fixed: all accesses to
   `rx_queue` and `_rx_receptions` happen under one `threading.Condition` (`_rx_cond`, RLock-based): the normal
   dequeue removes the payload and its tag in the same critical section, `_enqueue_rx_frame()` appends both and
   notifies, and `clear_rx_queue()` drains both under the same lock. A blocking wait uses
   `Condition.wait()` / `wait(timeout)`, so the lock is released while waiting (no producer blocking on a held lock).
2. **High — two readers could deliver B to the expired reader for A.** Fixed: a normal read removes payload and
   tag atomically under `_rx_cond`; the expired reader only consumes the front payload when the front tag equals
   the reception id it waited for. Once another reader has taken A (payload and tag together), the front tag is
   B's (or the queue is empty), so the expired reader returns `None` and B stays queued.
3. **Medium — the timeout decision and reception ID were separate reads.** Fixed: the active check, the capture
   of `rx_reception_count` and the wait loop all run inside the same `_rx_cond` critical section, and reception
   state transitions publish under the same lock and notify: `_start_reception_after_first_frame_if_valid()`
   (start, FrameTooLong cancel), `_stop_receiving()` (abort/completion idle transition and single-frame
   interrupt), and `_enqueue_rx_frame()` (completion). A replacement cannot slip between the active check and
   the id capture.

## Regression tests added in round 3 (all event-coordinated)

- `test_clear_during_dequeue_is_serialized` — a `PausingQueue` pauses the reader after the payload is removed;
  a concurrent `clear_rx_queue()` must wait for the lock (no half-removed payload/tag pair), then the reader
  returns the payload and the clear completes without `IndexError`. Fails on `10dc1d7` (clear completes while
  the reader is between payload and tag).
- `test_two_readers_do_not_deliver_a_later_payload_to_the_expired_reader` — while reader A waits for reception A,
  A completes, B starts and completes, and a second reader takes A under the same lock; reader A must return
  `None` and B must remain for the next read.
- `test_timeout_decision_and_reception_id_are_atomic` — the reader is paused inside `is_rx_active()` right at
  the timeout decision via a thread-specific instance hook; B's First Frame is delivered while paused and B's
  CF after resume. The expired read must return `None` (B is not adopted) and the next read returns B. Fails
  on `10dc1d7` (returns B's payload from the expired read).

Earlier round-1/2 tests remain: back-to-back completions, interrupting single frame, replacement transfer,
manual mode bounded (`timeout=0` and `0.01`), abort, and success tests.

## Verification (commit `d35b180`)

```
$ python -m unittest test.test_transport_layer -v
Ran 24 tests in 10.558s — OK   (3 consecutive full runs OK)

$ python -m unittest discover -s test -t .
Ran 179 tests in 38.151s — OK (skipped=31: pre-existing Windows/socketcan skips)
```

Against `10dc1d7`: the clear race test fails (clearer is not serialized), the two-reader test errors
(`_rx_cond` missing on old lock model), and the timeout-decision test fails (returns B's payload from the
expired read). Line endings: CRLF preserved; `git diff --check` clean with `core.whitespace=cr-at-eol`.


## Round 4 findings (fourth review)

1. **High — a timed read called from the transport's own error callback deadlocked.** Fixed:
   `TransportLayer._receives_in_background()` now returns `self.started and threading.current_thread() is not self.main_thread`.
   A `recv(block=True, timeout=...)` issued on the processing thread (for example inside an `error_handler`
   for `ConsecutiveFrameTimeoutError`, which fires before `_stop_receiving()`) no longer extends its wait; it
   times out normally and the processing thread continues.
   Test: `test_recv_from_error_handler_does_not_deadlock` — 40 ms CF timeout, handler calls
   `recv(block=True, timeout=0.01)`, bounded wait for the callback to finish, result `None`, and the next
   transfer is still delivered. Fails on `d35b180` (callback still blocked after 2 s).
2. **Medium — negative blocking timeouts consumed queued frames.** Fixed: `recv()` raises
   `ValueError("'timeout' must be a non-negative number")` when `block=True` and `timeout < 0`, before any
   dequeue, matching `queue.Queue.get`. Non-blocking and zero timeout behavior unchanged.
   Test: `test_negative_blocking_timeout_raises_and_keeps_queued_frame` (empty and populated queue; frame
   remains available afterward). Fails on `d35b180` (no `ValueError`).
3. **Low — back-to-back test assumed B had already started; two-reader coverage used private state.**
   Fixed: the back-to-back test now waits with `_wait_active(layer)` (bounded) for B's start after A is
   delivered. Added `test_two_expired_readers_share_one_completed_message`: two real expired readers on the
   same started layer, real A and B frames, exactly one reader receives A, the other `None`, B stays for the
   next read. The staged two-reader test is kept as an additional deterministic interleaving check.

## Verification (commit `dfaed7b`)

```
$ python -m unittest test.test_transport_layer -v
Ran 27 tests in 10.729s — OK   (3 consecutive full runs OK)

$ python -m unittest discover -s test -t .
Ran 182 tests in 35.355s — OK (skipped=31: pre-existing Windows/socketcan skips)
```

Against `d35b180`: the error-handler deadlock test and the negative-timeout test fail as expected. Line
endings: CRLF preserved; `git diff --check` clean with `core.whitespace=cr-at-eol`.
