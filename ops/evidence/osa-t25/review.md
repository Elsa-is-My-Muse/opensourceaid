# osa-t25 review — REQUEST CHANGES

Reviewed 4765f192b0e69d3eec9996066187ac1358ff0432..7cf344b8e5ed580fec07ddc80575cb9a7ead1d80 on osa/osa-t25.

## Blocking finding

**High — source/FreeRTOS_TCP_State_Handling.c:530–532, 593–599, 363–394.** The newly admitted empty ACK+FIN passes through the existing zero-data handshake assignment. This replaces the expected receive sequence with the incoming sequence before the shared FIN check. With RCV.NXT 1000 and an in-window FIN at 1020 arriving ahead of 20 bytes, the computed distance is zero. With empty queues the stack accepts FIN, advances to 1021 (line 249) and enters LAST_ACK, acknowledging bytes never received. The established path would see distance 20 and defer closure. source/FreeRTOS_TCP_Reception.c:588 skips data processing for zero payload.

Preserve the prior receive position for passive ACK+FIN, leaving plain ACK handling intact. Add a zero-payload regression with a sequence gap and empty queues. Expect ESTABLISHED, an ACK for the unchanged receive position, and no accepted or sent FIN. Check the one-byte gap too because the inherited distance check permits 1.

## Other review observations

- source/FreeRTOS_TCP_State_Handling.c:471–478, 582–611, 717–723. Only masked ACK|FIN in eSYN_RECEIVED gains acceptance. The code enters ESTABLISHED before restoring flags and calling the extracted helper. The established logic is preserved and declarations follow C90 block style. The normal in-order path follows the requested handshake ordering and existing LAST_ACK convention.
- test/unit-test/FreeRTOS_TCP_State_Handling/FreeRTOS_TCP_State_Handling_utest.c:577,624,678,723,1592. The five cases meaningfully cover empty FIN, post-payload sequence accounting, incomplete Rx, active-open rejection and dispatcher metadata. The payload case seeds the post-storage state and the dispatcher mocks storage. Neither proves payload delivery or covers the gap above. The developer reports four baseline failures, 62/62 fixed tests, 60/60 suites and full changed-block coverage. Reported aggregate branch coverage 5286/5315 falls slightly below 99.5% before rounding.
- Per dev-report.md, issue #1440 also mentions active SYN|ACK|FIN. Its rejection remains intentional under this task. Clarify partial scope before using Fixes #1440. Coordinate with #1444 at lines 471–478 so both accepted ACK forms receive ACK-number validation and use network-order ACK fixtures (e.g. test line 643).
- .github/CONTRIBUTING.md:70 allows a CLA request for larger changes. No blanket CLA, DCO or AI clause found. The commit has no AI trailer.

Static review only. No repository files changed, no builds, tests or probes run or generated, and no upstream contact. Issue and PR details rely on the supplied developer report.
