# Upstream follow-up check — 2027-01-02

Refreshed all upstream PRs recorded in `data/contributions.json`.

## Newly merged since 2026-12-31

| Contribution | Repo | Result |
| --- | --- | --- |
| FujiNetWIFI/fujinet-firmware #2969 | FujiNetWIFI/fujinet-firmware | **merged 2026-12-31T04:43:56Z** after removing the AI-assistance line from the PR description; reviewer approved |
| pegainfer-project/pegainfer #1385 | pegainfer-project/pegainfer | **merged 2027-01-01T00:47:35Z** (approved by FeathBow) |

Ledger statuses updated to `merged` and generated files rebuilt.

## Closed as superseded

- **nanopb/nanopb #1278**: maintainer PetteriAimonen implemented the fix differently in merged PR
  #1280 and asked whether our new `mem_release` cases add coverage. Replied with the specific new
  cases (nested callback NOINIT failure, limited-depth fallback, defaults-failure no-release,
  unknown-field callback tag/type), noting they can be cherry-picked from commit `cfc6186`, and
  closed the PR as superseded. Ledger status set to `closed_unaccepted`.

## Current ledger totals

- 19 upstream PRs across 16 projects
- **4 merged**: LocalDoc #19, devrescue #65, FujiNet #2969, pegainfer #1385
- **4 closed without acceptance**: python-udsoncan #323, python-can-isotp #168, cantools #1042,
  nanopb #1278
- **11 open**: WAMR #5361, paho.mqtt.c #1786/#1788, open62541 #8912, MetPy #4264,
  IRremote #2320/#2321/#2322, FreeRTOS-Plus-TCP #1446, drawsvg #160, contiki-ng #3388

## Remaining feedback / waits

- **contiki-ng #3388**: maintainer `nvt` approved; macOS CI jobs are infrastructure failures/cancelled.
- **IRremote #2320/#2321/#2322**: mergeable; upstream CI `Linters` fails at setup-python 3.9 cache
  and example-build jobs are cancelled at runner level, unrelated to the diffs.
- **open62541 #8912**, **MetPy #4264**: CLA signatures pending (human action).
- **paho.mqtt.c #1786/#1788**: Eclipse ECA/email/human review prerequisites pending.
- **WAMR #5361, FreeRTOS-Plus-TCP #1446, drawsvg #160**: awaiting maintainer review.
- **osa-t28** EVerest #3726: branch pushed to fork and PR material prepared; waiting for the
  human-written PR description required by EVerest policy.
- **hq-website**: two open `google_api_key` alerts are a likely real third-party HackQuarantine
  key from 2020 upstream commits (report in `ops/reports/hq-website-alert-review-2026-12-31.md`);
  needs upstream/Google Cloud owner action, not a synthetic false positive.
