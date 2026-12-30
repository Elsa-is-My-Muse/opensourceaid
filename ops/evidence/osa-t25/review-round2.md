# osa-t25 round 2 — APPROVE

Reviewed 7cf344b8..3493375b and 4765f192..3493375b on osa/osa-t25. No blocking findings.

- source/FreeRTOS_TCP_State_Handling.c:530–536, 586–622 resolves the prior blocker. Empty passive ACK+FIN preserves RCV.NXT. The handler enters ESTABLISHED and requires SEG.SEQ plus payload length to equal RCV.NXT before checking queues. With RCV.NXT 1000, both 1020 and 1001 bypass FIN handling and yield ACK only, with neither FIN accepted nor sent. source/FreeRTOS_TCP_Transmission.c:437 encodes the unchanged 1000 as the ACK number.
- source/FreeRTOS_TCP_State_Handling.c:331–425, 471–478, 729–735 preserves established processing including its one-byte tolerance. Only passive ACK+FIN gains admission. Production declarations follow C90 block style.
- test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c:733,787,1770 covers both gaps directly and the larger gap through dispatch. All eight added fixtures use network-order ACKs matching ISS + 1. The dispatcher mocks transmission and line 628 seeds post-storage state, so wire encoding and payload delivery remain untested here. The developer reports three regressions failing on the prior commit and 65/65 tests plus 60/60 suites passing on the fix.
- Minor style issue in the same test file at lines 586,637,692,742,796,847,1718,1780. Pointer declarations follow executable assignments, matching nearby tests but incompatible with strict C90. Move declarations to block starts and assign after setup for strict compliance. The developer report overstates C90 compliance for tests.

Per the supplied report, describe partial #1440 coverage in the PR and squash message. Avoid carrying forward the first commit's closing keyword. Active SYN|ACK|FIN still resets (test line 838). Coordinate #1444 at source lines 471–478 to retain ACK-number validation for both accepted forms.

Static review only. No repository files changed. No builds, tests or probes generated or run. No upstream contact.
