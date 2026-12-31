# Upstream follow-up check — 2026-12-31

Checked `data/contributions.json` PR statuses via GitHub CLI and updated the ledger where
upstream state changed.

## Merged (accepted)

| Contribution | Repo | Status |
| --- | --- | --- |
| LocalDoc #19 | liuguowei4/LocalDoc | merged (approved 2026-12-30) |
| devrescue #65 | brunnojob/devrescue | **merged 2026-12-30T15:55:02Z** (landed in `main` through #66); ledger status updated to `merged` |

## Closed without acceptance

| PR | Repo | Reason / action |
| --- | --- | --- |
| python-udsoncan #323 | pylessard/python-udsoncan | closed 2026-12-30T18:23:21Z with no comment; ledger status set to `closed_unaccepted` |
| python-can-isotp #168 | pylessard/python-can-isotp | closed 2026-12-30T18:23:21Z with no comment; ledger status set to `closed_unaccepted` |
| cantools #1042 | cantools/cantools | maintainer andlaus closed 2026-12-30T15:59Z: "too much code churn for too little benefit" vs easily-updated reference files; ledger status set to `closed_unaccepted` |

## Actionable feedback / items needing follow-up

1. **FujiNetWIFI/fujinet-firmware #2969** — maintainer RichStephens requested changes:
   remove the "Developed with AI assistance" line from the PR description because
   CONTRIBUTING forbids naming an AI tool/vendor anywhere on GitHub. **Done:** PR body
   edited to remove the line; fix was confirmed working by reviewer. Optional suggestion:
   port upstream mongoose 7.22 (`cesanta/mongoose@60aad5b34`) approach for closer parity;
   awaiting re-review.
2. **contiki-ng/contiki-ng #3388** — maintainer `nvt` **APPROVED**; macOS jobs were
   cancelled during "install macOS software" (infra), not from this change; awaiting
   remaining CI/merge.
3. **crankyoldgit/IRremoteESP8266 #2320/#2321/#2322** — all open, mergeable; CI `Linters`
   fails at setup-python (`Version 3.9 not found in cache`) and example-build jobs are
   cancelled/failed at runner level (blob unavailable), unrelated to the diff. Should be
   re-run when upstream CI runners recover.
4. **open62541/open62541 #8912** — CLAassistant reports CLA not signed (human prerequisite).
5. **Unidata/MetPy #4264** — CLAassistant reports CLA not signed (human prerequisite);
   all other checks pass, mergeable.
6. **eclipse-paho/paho.mqtt.c #1786/#1788** — open/mergeable; Eclipse ECA, matching
   email and human review are prerequisites (not signed in this environment).
7. **pegainfer-project/pegainfer #1385** — open/mergeable; automated Codex review shows
   no findings.
8. **Other open PRs** (WAMR #5361, nanopb #1278, FreeRTOS-Plus-TCP #1446, drawsvg #160):
   open/mergeable, awaiting maintainer review.

## Repository queue / waiting on owner

- `ops/tasks.json`:
  - `osa-t02` (smolagents), `osa-t03` (MCP python-sdk): awaiting owner approval plus the
    upstream requirement that the issue be assigned by a maintainer before a PR.
  - `osa-t28` (EVerest #3726): code reviewed and tests pass, but EVerest policy requires a
    **human-written PR description** and human verification before submission.
  - `osa-t08` (Telegraf MQTT 5) and `osa-t26` (NanoMQ topic alias): blocked after repeated
    concurrency review findings; local branches retained, no PR submitted.
  - `osa-t14` (Apache Fluss): blocked, issue claimed by another contributor.
- Hub issues #4 and #5 are sample/placeholder posts ready to close or replace before launch;
  #6 is a contribution verification thread that could be updated with the new merged
  contributions; #2 is an open community recommendation thread.
- Secret scanning alerts on opensourceaid and devrescue: 0 open (resolved as synthetic test
  data on 2026-12-30); hq-website still had unrelated open alerts outside this repo.
