# osa-t01 · python-can-isotp #146 · amended review

**Verdict — REQUEST_CHANGES**

Reviewed `762a7ff..63fcff4` on `osa/osa-t01`. Manual waits are finite again, the reader tests now have bounded joins, and a first frame that directly interrupts another transfer is left for the next read. The new counter still cannot distinguish a successful completion from an interruption.

## Findings

1. **High — A completed message can produce a false timeout under normal traffic.** `isotp/protocol.py:790–801,1002–1003,1423–1425`. A finishes and is queued, then B starts during the reader's 5 ms sleep. B increments the counter. The expired reader returns `None` at lines 794–797 without taking A, even though A completed successfully. The next read gets stale A instead of B. In **10 of 10 runs** the three reads returned `None, A, B` with no transport errors. The first two should return `A, B`. A start counter indicates that another reception began, but says nothing about how A ended.
2. **Medium — An interrupting single frame can satisfy the expired read.** `isotp/protocol.py:794–802,975–981,1425`. A single frame aborts A, enqueues its own payload and sets the state idle without advancing the counter. In both runs the error handler received `ReceptionInterruptedWithSingleFrameError`, yet the expired reader returned the unrelated single frame and the next read got `None`. Treat this as an abort of A and leave the new payload for the next read.
3. **Low — The tests can miss a reader failure or hang in manual mode.** `test/test_transport_layer.py:174–182,490–508,530–542`. A missing result after a thread exception passes `assertIsNone(result.get("data"))`. Assert the result key exists or propagate reader exceptions. The manual test calls `recv()` directly, so its elapsed-time assertion cannot fire if the original deadlock returns. Run it under a bounded join and test behavior independently of the private helper.

**Requested fix.** Record the original transfer's completion or cancellation in sync with enqueueing and receive state transitions. Wake the timed reader on that outcome and consume only the payload belonging to that transfer. Add back-to-back success and single-frame interruption tests that coordinate the reader and producer explicitly. Reordering the counter check and blind dequeue alone would reintroduce the original replacement bug.

## Verification

- Used the new tests on separate implementations in temporary Git archives, Python 3.13.7 on Windows. With base code, `python -m unittest test.test_transport_layer -v` reported three failures and two subtest errors. The errors come from the absent private helper. On the amendment all 19 passed. Full discovery ran 174, with 31 platform skips and no failures.
- For the additional probes, used the new single-layer fixture and a real started layer. A reader trace signaled entry to the extended wait at line 792 after a 10 ms timeout. Sent the final consecutive frame of 13-byte A immediately followed by B's first frame, then completed 13-byte B after flow control. Separately interrupted A with a single frame or B's first frame. The first-frame-only interruption correctly returned `None` then B in both control runs. No hardware or Linux socket tests.
- The diff stays within the transport and its tests. The existing CRLF convention is preserved and `git diff --check` passes with `core.whitespace=cr-at-eol`. No repository-specific assignment or AI rule was found in the earlier policy review. The base and amended policy files are unchanged.
