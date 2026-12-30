#!/usr/bin/env bash
# Start a locally built nanomq broker and run the issue #2524 reproducer.
# Usage: run_repro.sh <nanomq-binary> <port> <repro-script> <out-prefix>
set -u
BIN="$1"
PORT="$2"
REPRO="$3"
OUT="$4"
CONF=/mnt/g/test/work/upstream/nanomq/.github/scripts/nanomq-topic-alias.conf

"$BIN" start --conf "$CONF" --url "nmq-tcp://127.0.0.1:${PORT}" --parallel 1 --log_level warn > "${OUT}-broker.log" 2>&1 &
BPID=$!
sleep 1.5
python3 "$REPRO" 127.0.0.1 "$PORT" > "${OUT}-repro.log" 2>&1
RC=$?
echo "repro rc=$RC"
kill "$BPID" 2>/dev/null
wait "$BPID" 2>/dev/null
tail -12 "${OUT}-repro.log"
echo "--- broker log ---"
tail -5 "${OUT}-broker.log"
exit 0
