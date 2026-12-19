# Phase LE1: link a phone with company code + email + PIN (server)

- Version: phase-le1. Builder: web_app_dev (backend + website Owner-app card + docs). It ships in a gated **12.2.4**. Starts now; main = 12.2.3 + docs (live = 12.2.3 since 2026-12-19 19:06 UTC).
- Owner decision (2026-12-20): a new phone links with **company code + email + PIN**, not phone + PIN. The app (pocket AP-UL) will show only the email form.
- PIN = the person's own website staff PIN, the one the website already checks for the Staff (phone) sign-in, with the same hash, the same 5-wrong → 15-minute lock and the same rate limits. The app keeps no PIN.

## Rules
- `POST /api/owner-app/v1/link` accepts `{company_code, email, pin, device_name…}` (the same other fields as today).
  - Email match is case-insensitive and trimmed, inside that company only.
  - The old `{company_code, phone, pin}` body keeps working, so the installed APK (versionCode 2) and the tests don't break.
  - Exactly one identifier: both or neither → 422.
- Refusal: a wrong code, an unknown email, an email with no PIN set, a wrong PIN, a role without Owner-app access, an inactive person or a suspended company all get the SAME refusal (same status, same body, similar timing). No account enumeration.
- PIN lock: the email path counts against the same per-person lock as the phone path (5 wrong → 15 min). A phone attempt and an email attempt must not each get 5 tries for the same person.
- Pending request on the website (Settings → Owner app (हिंदू) → Pending requests): show the person's name + the identifier used (email or phone) + the device name, as now.
- Global history: the link request records how the person identified (email/phone). Never record the PIN.
- Docs: /app/docs/owner-app/README.md §4 (link flow) and the contract/samples updated; `owner_app_docs --check` matches; /api/openapi.json shows the new body.
- Not in scope: email+PIN for the website sign-in (the website keeps email+password and company code+phone+PIN); any change to unlock, panic, lock-state or reports.

## Release 12.2.4 (gated, like 12.2.2/12.2.3)
- branch le1 → cand1224: version 12.2.4, openapi, owner_app_docs --check, full suite sa + rs, the SEC2 attack matrix rows for /link (enumeration, lock sharing, cross-company), merge_check, release note + owner deploy note, tag, OB2.
- Main moves only after the orchestrator says MERGE GO: the next Publish ships main.

## Functional requirements
- REQ-1805 [event] When a link request carries company code + email + PIN of a person with Owner-app access, the system shall create the same pending request the phone path creates.
- REQ-1806 [always] The email match shall be case-insensitive and limited to the given company.
- REQ-1807 [unwanted] If any part of an email link request is wrong, then the system shall answer exactly the refusal the phone path gives.
- REQ-1808 [unwanted] If a person has 5 wrong PINs across email and phone link attempts, then the system shall lock that person's PIN for 15 minutes.
- REQ-1809 [always] The phone link body shall keep working unchanged.
- REQ-1810 [unwanted] If a link request carries both email and phone, or neither, then the system shall answer 422.
- REQ-1811 [event] When an email link request is pending, the website Owner-app card shall show the person, the email used and the device name.

## Quality requirements
```
Q-1709  Tag: Link.NoEnumeration
        Scale: distinguishable responses (status/body/timing bucket ±150 ms) between unknown email, no-PIN email, wrong PIN, wrong company, no-right role
        Meter: SEC2-style matrix, 20 tries each
        Must: 0
        Plan: 0
Q-1710  Tag: Suite.Release
        Scale: failures in the 12.2.4 full suite (sa + rs)
        Meter: the standard harness
        Must: 0
        Plan: 0
```
