# hq-website secret-scanning alert review — 2026-12-31

Read-only review of the two open GitHub secret-scanning alerts on
`Elsa-is-My-Muse/hq-website` (separate from the opensourceaid/devrescue audit).

## Repository

- Public fork (`isFork: true`) of the archived upstream `HackQuarantine/hq-website`;
  created 2025-09-06; default branch `master`; secret scanning and push protection enabled.
- README says the HackQuarantine site is archived (no further changes requested); latest
  commit is 2023-01-21 and the key history comes from 2020 upstream commits.

## Alerts

| Alert | Type | State | Locations | Commits |
| --- | --- | --- | --- | --- |
| #1 | `google_api_key` | Open / Public leak / validity Unknown / created 2025-09-06 | `assets/js/calendar.js:4`, `assets/js/upcoming.js:4` | `11a3a0ed` (2020-03-15), `dc7eb211` (2020-03-20) |
| #2 | `google_api_key` | Open / Public leak / validity Unknown / created 2025-09-06 | `assets/js/calendar.js:4` | `f36fa09a` |

Current `master` still has the same 39-character `AIzaSyBz…ZaWk` value on line 4 of both
files (`const CALENDAR_KEY = ...`), used for the Google Calendar embed alongside a public
calendar ID.

## Classification

- **Likely a real third-party Google API key, not synthetic test data.** The value is a
  random-looking 39-character key, committed by upstream HackQuarantine authors in March
  2020 and present in the archived upstream repository; it predates this fork by five years.
- No other credential patterns were found in the working tree.
- Per audit rules, the key was **not called or validated**; the alerts were **not closed**
  because they are not false positives.

## Recommended action (owner / human)

1. This key belongs to the original HackQuarantine / Hackathons UK project, not to the
   fork owner. The fork owner cannot rotate it directly. If you have a contact at
   Hackathons UK / the upstream maintainers, ask them to revoke/rotate the key in Google
   Cloud Console and replace it with a restricted key; the upstream repository is archived
   but the key may still be usable.
2. If you control the Google Cloud project that owns it, revoke the key immediately, add
   an HTTP-referrer restriction for the site, and replace it using a placeholder/config
   injection instead of committing a literal.
3. Fork hygiene only: making this fork private or deleting it removes the fork's own
   alerts but does **not** remove the key from the upstream repository or its history.
   Changing the current file in the fork also leaves the historical commits intact.
4. Do not close the alerts as "used in tests" — they are real-looking third-party keys;
   if resolved, the accurate disposition would be "won't fix (upstream archived key)" only
   after the upstream owner is contacted.

No files in `hq-website` were modified and no alerts were resolved.
