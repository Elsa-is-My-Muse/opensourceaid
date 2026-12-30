# osa-t23 independent review of Paho MQTT C issue #1776

**Verdict — REQUEST CHANGES**

I reviewed `d9771238c54d300e5d6e66ab73467f711ccc295c..f1d13743bb24b8727d368dcc6dbc014a383b9ff0` on `osa/osa-t23`. The base matches the local `origin/develop` and is the commit's sole parent. Line numbers below refer to the reviewed commit unless marked otherwise.

## Findings

1. **The calculated wait can outlive the earliest deadline across clients.** `src/MQTTAsyncUtils.c:1936–1952,2033–2036,2106–2107` takes the minimum of remaining durations sampled at different times. The rest of the scan can close other sessions and run application callbacks inline (`1092–1123,2817–2825,2916–2927`). Suppose client A has 800 ms left when visited and client B is due now. If B's cleanup and callbacks take 600 ms, A has 200 ms left when the scan ends. With no further event, the thread still sleeps 800 ms and finishes A about 600 ms late. This delay is avoidable even though B finishes before A's deadline. Track the earliest deadline against a common monotonic reference and recompute the remaining wait just before sleeping, clamped to zero and the usual wait cap. Cover two clients with staggered deadlines and time spent completing the later entry in the list.

2. **Both cases accept a premature disconnect.** `test/test_issue1776.c:318–325,395–396,476–480,503–527` checks only upper bounds. A client that closes immediately, sends DISCONNECT and calls success once passes all three timing checks with negative lateness. In case 2 the server can already have set `conn_fd` to -1, so `send_puback()` silently does nothing. Check the lower bound for all three observations against the 3500 ms deadline or the actual time immediately before sending PUBACK, allowing a small clock tolerance. Require a successful four-byte PUBACK send and keep the upper bounds. This protects the in-flight wait described in `src/MQTTAsync.h:1531–1543`.

3. **The new test has C11 data races.** `test/test_issue1776.c:208–212,252–277,328–336,369–375,448–464,484–527` shares ordinary volatile fields between the server, callbacks and test thread. Volatile access and sleeps provide no inter-thread synchronization. The success counter is even incremented before its timestamp is stored. Use a pthread mutex or C11 atomics with the timestamp published before the completion flag. Coordinate socket close with the PUBACK send and protect the shared log buffer at `111–145` when logging concurrently. Similar patterns in #1541 do not make these accesses safe.

## Other checks

- `src/MQTTAsyncUtils.c:909–911,1711–1726,1922–1956,2081–2109` preserves the command start time and checks disconnects on each normal scan. The default waits are 10 ms initially and 1000 ms thereafter. Subtraction is guarded and narrowing occurs only below the cap. A deadline crossed between elapsed-time reads can cause a single zero wait. The next check closes on empty outbound messages or elapsed time at least equal to the timeout (`1092`). Closing clears the state (`2810–2812`). I found no sustained spin or new lock inversion.
- `src/MQTTAsyncUtils.c:1931–1935,1955–1979,2027–2036,2094–2109,3453–3465` retains the 3000 ms gate, connect-state exclusion, connect timeout comparison and retry conditions. The command mutex is released before the scan and the async mutex before the event wait. PUBACK and PUBCOMP signal the event. The event retains a signal arriving before the wait (`src/Thread.c:272–276,299–346`). One scheduling caveat is that the old post-wait check (`d9771238:src/MQTTAsyncUtils.c:2074–2077`) ran before draining new commands. Now an unbounded stream of processable commands can defer the check after a wake. Consider checking between bounded batches under sustained load.
- `test/test_issue1776.c:242–303,404–407,454–480` uses an ephemeral loopback server, waits for a QoS 1 packet ID, then withholds PUBACK or attempts it at 500 ms with a 10 s timeout. The Windows branch skips execution. `test/CMakeLists.txt:4348–4364` registers both cases for each enabled shared/static async library with 60 s limits. `test/test_issue1541.c:493` correctly updates only the comment. The production declarations and formatting follow the surrounding C style. The diff whitespace check was clean.

## Evidence and submission

The supplied `dev-report.md` records baseline failures around 6002–6003 ms and 2500 ms, patched shared/static runs around 3501 ms and 501 ms, and 295 selected CTest passes in WSL. Those results demonstrate the reported single-client improvement. Windows, SSL and WebSocket coverage was outside those runs. The report's December 31, 2026 UTC+8 snapshot lists #1776 as open, unassigned, with no comments, labels or competing PR found.

The commit has `Fixes #1776`, an `Assisted-by` trailer for Claude Code and a `Signed-off-by` matching the author and committer, with no AI `Co-Authored-By` trailer. Before submission the human contributor must confirm the Eclipse ECA, linked GitHub username and matching account email (`CONTRIBUTING.md:13–19`), and complete the human verification stated in `test/test_issue1776.c:13–18`.

This was a read-only static review. I changed no repository files, wrote only this report, generated or compiled no probes or test programs, ran no builds or tests, and made no upstream contact.
