## Summary

`recv(block=True, timeout=...)` returned `None` as soon as the timeout elapsed, even when a multi-frame ISO-TP message was still being received. With a timeout shorter than the transfer (for example a large UDS response during firmware flashing), callers lost the response.

Fixes #146

## Behavior

- On a started `TransportLayer` / `CanStack`, if the timeout expires while a multi-frame reception is in progress, `recv()` keeps waiting until that reception completes (payload returned), aborts (`None`), or is replaced by a new First Frame or an interrupting single frame (`None`; the new message is left for the next read).
- Queued payloads carry the id of the reception that produced them, so an expired read only consumes the payload of the reception it waited for.
- Manual mode (`TransportLayerLogic`, or `TransportLayer` without `start()`) keeps the original finite timeout behavior; `timeout=0` is unchanged and a negative blocking timeout raises `ValueError` as before.
- A read issued from the transport's own processing thread (for example inside an `error_handler`) stays finite so it cannot deadlock the processing thread.

## Tests

`test/test_transport_layer.py` (27 tests) and the full suite:

```
$ python -m unittest discover -s test -t .
Ran 182 tests in 35.355s
OK (skipped=31)
```

The 31 skips are the existing socketcan/platform tests on Windows (same as without the change). New regression tests cover: timeout expiring during an ongoing reception, aborted reception, completion followed back-to-back by a new reception, replacement transfer, interrupting single frame, manual mode with `timeout=0`/`0.01`, a timed read from the consecutive-frame timeout callback, negative blocking timeout, two competing readers, and concurrent `clear_rx_queue()`/dequeue.

## Notes

- Developed with AI assistance (Claude Code); I have reviewed and tested the change and will answer review comments.
- Not tested on physical CAN hardware or Linux socketcan; the tests use in-process transport layers.
