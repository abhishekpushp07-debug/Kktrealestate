# Phase AP-DOC (MASTER_PLAN P27): documents + customer share in the app

- Phase version: phase-apdoc. Builder: e1_expo_frontend_dev. /app/mobile only. On main (12.0.x: the BKA5b routes).
- Already built in AP-BL / AP-W1: the per-booking document list (allotment, cost sheet, statement, demand letters, receipts, register), opening it through request → file, and the private cache + wipe.
- Read first: MASTER_PLAN P27, phaseBKA5b requirement/journeys + its report, phaseAPBL, phaseAPW1.
- No server change.

## What this pocket adds
- **Customer share link:** "Send to customer" on a document uses the owner-app share route.
  - It is the website's own docgen link, valid 900 s, with an Idempotency-Key and no PIN.
  - The app shows the link's expiry time and opens the system share sheet with the link text only (never the file).
  - Repeating it for the same document within the same action reuses the key.
  - It is shown only when the server allows `documents.document.share` (a refusal means it's hidden or explained).
- **Size before opening:** show the server's size. A 413 TOO_LARGE shows "This document is too large for the phone. Open it on the website."
- **Expired:** an expired file link or share link shows a friendly message and a one-tap "Get a fresh copy".
- **Register:** the docgen register list for the booking (already listed). Check that it equals the website.
- **Store-variant check:** the store build (EXPO_PUBLIC_APP_VARIANT=store) shows the same document screens, with no private-cover wording.

## Requirements
- REQ-1700 [event] When a person with the right taps "Send to customer", the app shall create the website's share link and open the share sheet with it.
- REQ-1701 [unwanted] If a file or share link has expired, then the app shall say so and offer a fresh copy.
- REQ-1702 [unwanted] If a document is too large, then the app shall say so plainly.

## Quality
```
Q-1650  Tag: Trust.Files
        Scale: documents whose app file differs from the server's (text, ignoring generated-at)
        Meter: 10 bookings × 5 kinds, as the Owner
        Must: 0
        Plan: 0
Q-1651  Tag: Money.NoDouble (share)
        Scale: extra share links from double taps / retries
        Meter: 10 tries with forced drops
        Must: 0
        Plan: 0
```
- Test data: at most 5 share links in KKT preview (they expire in 15 min). Nothing else is written.
