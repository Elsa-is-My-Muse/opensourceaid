# osa-t18 round-three review of Paho C #1677

**Verdict — APPROVE**

Both round-two findings are resolved for successfully decoded PUBLISH commands. I found no new blocking regression, leak or double free in the changed paths. The distinction between freeing a saved key and deleting an unreadable record matters on persistence failures, as noted below.

I reviewed all 12 files in `d9771238c54d300e5d6e66ab73467f711ccc295c..dd2a88937ddc5464dd39fed437e4f86e600f2f8e` and compared the amendment with `333855aa45f7cc0fff9217f7683d009740b5d993`. Line references use `dd2a8893` unless marked otherwise.

## Round-two findings

1. **Resolved — cross-version command removal.** At `src/MQTTAsyncUtils.c:734-775,1445-1498`, restoration sorts by sequence number and saves the actual key. Processing detaches that key and clears the command's pointer before reading. The prefix selects the decoder. Every successfully decoded command with a saved key reaches `premove(phandle, key)` before wildcard rejection. A command without a saved key still uses `MQTTAsync_unpersistCommand` (lines 316-335, 1490-1491). The local key has one free site at lines 1493-1494, also reached after a read, decode or removal failure. The command destructor cannot free it again (lines 1248-1257).

   The fixtures at `test/test_issue1677.c:448-479,526-527,561-568,686-715` match the field order in `src/MQTTAsyncUtils.c:426-455,470-487`. Test 5 writes a 3.1.1 wildcard `c-1` without a properties byte, then a valid MQTT 5 `c5-2` with a zero properties length. Tests 3 and 4 still use matching MQTT 5 and 3.1.1 formats respectively. An independent subscriber checks delivery on the unique topic before the test checks both command prefixes (lines 570-613). This catches a silent removal of the wrong key even when the store returns success for an absent key (`test/mem_persistence.c:104-112,214-224`).

2. **Resolved — session resumption and record clearance.** At `test/test_issue1677.c:203-209,231-241,282-324`, each connect resets the flag to -1 and both success callbacks copy CONNACK `sessionPresent` before signaling connection. The library supplies the flag at `src/MQTTAsyncUtils.c:2490,2505`. The second persistent connect requires 1 before checking connection health and a new round trip (`test/test_issue1677.c:624-636`). This excludes a fresh session that would clear in-flight state at `src/MQTTAsyncUtils.c:2340-2359,2936-2947`. Both polling loops end in assertions before disconnect, covering `c-`, `c5-`, `s-` and `s5-` (`test/test_issue1677.c:608-622`). A timeout with records left increments the failure count and affects the exit status (lines 174-189, 719-749). Static and shared registrations include all three restore cases (`test/CMakeLists.txt:4329-4360`).

## Other review observations

- **Queue ownership.** At `src/MQTTAsyncUtils.c:1445-1449,1498-1537,1669,1852-1856,2118-2125`, rejection follows dequeue and release of the command mutex. It precedes protocol ownership, calls the applicable failure callback if present, frees the command including topic, payload and properties once (lines 1238-1257), and reports progress. The next command can run without a disconnect or retry of the rejected publish.
- **Packet handling and APIs.** At `src/MQTTPacket.c:395-410,575-579,602-617,947-964`, the parser checks the declared topic bytes, frees both allocations on rejection and leaves properties and payload outside the scan. The serializer rejects before allocating or writing. The existing factory error and bad persisted packet removal paths apply (`src/MQTTPacket.c:161-181`, `src/MQTTPersistence.c:242-243,334-335,398-402`). The synchronous and asynchronous entry points return their documented `BAD_STRUCTURE` before sending or queueing (`src/MQTTClient.c:2457-2471,2582-2586`, `src/MQTTAsync.c:1385-1426,1473-1476`). Subscription filters and empty MQTT 5 alias topics remain unaffected.
- **Test coverage.** Both API harnesses check multiple wildcard positions and a valid round trip (`test/test_issue1677.c:382-443`, `test/test_issue1677_sync.c:287-356`). Packet tests cover both versions and wildcards, heap balance when enabled, multibyte topics with binary payloads, zero writes and the exact eight-byte alias packet (`test/test_malformed_packets.c:169-176,188-204,246-289`, `test/test_unit_coverage.c:1362-1448,1551-1605`). The restore tests check final wire counts. They do not seed a malformed wire record.

## Existing limitations outside the two fixes

- **Failed restoration.** At `src/MQTTAsyncUtils.c:1467-1494`, a failed `pget`, failed `afterRead` or NULL decoder result skips record deletion. The saved key is freed. A failed `premove` is logged and can leave the record in storage. The read-error branch also loses the detached command allocation at line 1478. A zero-length second read can do likewise (lines 524-527), and a failed properties decode can leak previously allocated topic and payload (lines 645-665, 682-692). These command cleanup issues already exist at `d9771238:src/MQTTAsyncUtils.c:524-527,645-692,1448-1478`. They merit separate error-path work. Deleting unreadable records on transient failures could lose valid messages.
- **Buffer eviction.** The unchanged delete-oldest path at `src/MQTTAsyncUtils.c:1016-1026` still derives the key from the client version (lines 316-335). A mixed-version command evicted before processing can remain in storage. The exact-key fix covers the reviewed `MQTTAsync_processCommand` path.

## Evidence and submission

The supplied `dev-report.md` reports 31/31 focused checks and 14/14 parallel issue checks passing. Test 5 reportedly left one `c-` record on `333855aa` and passed all 42 assertions after amendment. I did not reproduce these runs. The full suite, native Windows and TLS remain unverified.

Local `osa/osa-t18` points to the reviewed commit with sole parent `d9771238`, matching local `origin/develop`. The diff whitespace check was clean. Commit message lines 30-33 retain `Fixes #1677`, `Assisted-by` and a `Signed-off-by` matching the author and committer. There is no `Co-Authored-By` trailer. Both new harnesses retain attribution and AI disclosure (lines 2-22 in each file).

Before submission, the human contributor must review and verify the code, confirm the disclosure and sign-off, sign the Eclipse ECA, link their GitHub username and confirm that `chenkanghao001@outlook.com` matches their Eclipse account (`CONTRIBUTING.md:13-19,23-32`, `PULL_REQUEST_TEMPLATE.md:6-11`). Those human prerequisites remain unverified.

**Scope statement.** I changed no repository files. I ran no builds or tests and wrote, generated, compiled or ran no probes or test programs. I did not contact upstream, push, commit or open a PR. The only file I wrote was `G:/test/opensourceaid/ops/evidence/osa-t18/review-round3.md`.
