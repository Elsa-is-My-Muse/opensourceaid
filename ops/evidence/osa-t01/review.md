# osa-t01 · python-can-isotp #146 · third review

**Verdict — REQUEST_CHANGES**

Reviewed `762a7ff..10dc1d7` on `osa/osa-t01`. The two failures from the previous review are fixed. The new payload and tag queues can still get out of sync, and a timed reader can capture a replacement transfer's ID.

## Findings

1. **High — A concurrent clear or shutdown can make recv raise IndexError.** At `isotp/protocol.py:815–819`, the ordinary reader removes the payload before acquiring `_rx_lock`. If `clear_rx_queue()` runs in that gap, it empties the tag deque at lines 1419–1423. The reader then calls `popleft()` on an empty deque. I queued a completed message on a started layer, paused the reader at line 817, called `clear_rx_queue()` and resumed it. All five trials raised `IndexError: pop from an empty deque`. Calling `stop()` instead produced the same exception in five more trials through the reset path at lines 1476, 1661 and 1714.
2. **High — Two readers can deliver B to the expired reader for A.** At `isotp/protocol.py:816–829`, the tag check and payload removal in `_take_rx_frame_of()` share a lock, but ordinary `rx_queue.get()` bypasses it. With an expired reader waiting for A, I completed A and B, let another reader take A and paused it before line 817. The expired reader saw A's stale tag, removed B and returned it in all five trials. Once another reader claims A, the expired reader should return `None` and leave B queued. Guarding an empty deque alone would still allow this misdelivery.
3. **Medium — The timeout decision and reception ID are separate reads.** At `isotp/protocol.py:790–799,1448–1450`, the reader can observe active A, lose its turn and then sample B's ID. Pausing at line 796 after the active check, replacing A with B and completing B before resuming returned B from the expired read in all five trials. The error handler reported `ReceptionInterruptedWithFirstFrameError` each time. This also affects a single reader.

**Requested fix.** Use one synchronization boundary for selecting the active reception at timeout and for publishing its completion or cancellation. Store each payload and tag as one entry or remove them together under the same lock in every path, including normal reads and clearing. A condition variable can release that lock while waiting so producers can make progress. Add event-coordinated regression tests covering the three interleavings above. Avoid holding the producer lock across a blocking queue read.

## Verification

- Ran the amended tests with each implementation in a temporary Git archive on Windows with Python 3.13.7. Base `762a7ff` failed five of 21 transport tests. Both new regressions at `test/test_transport_layer.py:570–619` failed on `63fcff4` and passed on `10dc1d7`. All 21 transport tests passed on the amendment. Full discovery ran 176 with 31 platform skips and no failures. No physical CAN or Linux socket testing.
- Additional probes used the started single-layer fixture, 13-byte messages and bounded events with Python line tracing to control scheduling. They did not modify transport state. The counts above describe forced interleavings, not their frequency in production. Control trials after the reader captured A's ID returned A then B, or `None` then the interrupting single frame or replacement B, five times each. The revised reader tests capture errors and bound manual waits.
- Scope remains limited to the transport and its tests. Git whitespace checks passed with the existing CRLF convention. The prior policy review found no repository-specific assignment or AI requirement. Upstream files were unchanged.
