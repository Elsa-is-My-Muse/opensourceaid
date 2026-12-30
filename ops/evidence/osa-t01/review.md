# osa-t01 · python-can-isotp #146 · fifth review

**Verdict — APPROVE**

Reviewed `762a7ff..dfaed7b` on `osa/osa-t01`. No blocking findings remain. A timed read on a started layer can now wait for a long transfer without consuming an unrelated replacement. Manual processing and finite reads on the processing thread retain bounded waits. The diff is limited to the transport and its tests.

## Findings

- **Low, nonblocking — Test scheduling.** `test/test_transport_layer.py:783–810` exercises two real readers and real frames. The 80 ms sleep and thread liveness checks do not guarantee that both 50 ms timeouts have expired under a heavily loaded scheduler. A bounded signal from each reader on entry to its extended wait would make this test more deterministic. Independent checks that explicitly synchronized both waiters passed.

## Previous findings resolved

- **Callback deadlock.** `isotp/protocol.py:816–823,1621–1624` excludes the processing thread from extended waits. The regression at `test/test_transport_layer.py:725–764` confirms a timed read in the consecutive-frame timeout handler returns `None` and processing continues through the next message.
- **Negative timeouts.** `isotp/protocol.py:787–795` validates a negative blocking timeout before removing a payload or tag. The test at `test/test_transport_layer.py:766–781` checks both queue states, preservation of the queued frame and zero-timeout behavior.
- **Delivery and synchronization.** The condition protects reception selection, queue and tag operations, clearing and state changes at `isotp/protocol.py:790–844,1016–1019,1043–1044,1429–1442,1465–1473`. The back-to-back test at `test/test_transport_layer.py:590–615` now waits for the relay to start B. The staged and real-reader tests cover competing consumers.

## Verification

- Used temporary Git archives with the amended tests on Windows and Python 3.13.7. Base `762a7ff` had eight failures and one error in 27 tests, including the original premature timeout. The staged two-reader error was a missing internal attribute on base. The callback and negative-timeout tests both failed on `d35b180` and passed on `dfaed7b`, including five repeat runs each.
- On `dfaed7b`, `python -m unittest test.test_transport_layer -v` passed **27 of 27**. Full discovery with `python -m unittest discover -s test -t .` ran **182 tests, 151 passed and 31 skipped**. No physical CAN hardware or Linux socket testing.
- Delayed B's first frame by 100 ms in the relay. All five runs passed. With two readers confirmed in the extended wait, completion delivered A exactly once and left B queued, replacement released both readers without consuming B, and shutdown released both readers. Each case passed 10 of 10 runs.
- Git whitespace checks passed with the existing CRLF convention. The prior policy review found no repository-specific assignment or AI rule. No upstream files were modified.
