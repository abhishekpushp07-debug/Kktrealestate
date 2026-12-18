# Phase OABK-I1: phone book starts replay by key, and the file name reaches the app (release 12.0.1)

- Phase version: phase-oabk-i1 → main as Release 12.0.1, through a gated merge. Builder: web_app_dev. Branch `oabki1` from main (it has R12a + R12a-r1 + mobile commits). Backend only.
- Why: the AP-W1 app pocket found two things.
  1. `POST /api/owner-app/v1/books` ignores the Idempotency-Key. A resend after a lost answer makes a second book, so the app can't show "Checking…, then the true state".
  2. The browser build can't read the file name: Content-Disposition isn't exposed to the client.
- Change:
  1. POST /books uses the owner-app idempotency the other writes use (company + link + key, 24 h; store 2xx + deterministic business 4xx; never store 401/403/409/429/5xx). The Idempotency-Key is required, and without one the answer is 428, the same as the other owner-app writes.
     - Before shipping, check that no released app sends POST /books without a key. If the current private app does, accept a missing key for now and write that down.
     - A replay returns the first answer (the same book id) and starts nothing.
     - Also make sure a GET exists that lists this phone link's books (recent first, the same fields as GET /books/{id}). Add it only if it isn't there.
  2. The owner-app file routes (books file, documents file) send `Access-Control-Expose-Headers: Content-Disposition`. No other header or CORS rule changes.
- What does not change: the book content, kinds, limits, retention, lock 409, the link binding, and the website's own export routes.

## Requirements
- REQ-1640 [unwanted] If a phone sends POST /books again with the same key, then the server shall return the first answer and start no new book.
- REQ-1641 [event] When a phone lists its books, the server shall return only that link's books in the company.
- REQ-1642 [always] The owner-app file routes shall expose Content-Disposition to the client.

## Quality
```
Q-1590  Tag: Money.NoDouble (books)
        Scale: extra books from replays
        Meter: 50 keys × 5 replays, including concurrent ones
        Must: 0
        Plan: 0
Q-1591  Tag: Trust.Unchanged
        Scale: differences in book files and other owner-app answers before vs after
        Meter: the OA-BK lab file sha256 for 5 kinds + the LANE1 Q-1491 replay subset
        Must: 0
        Plan: 0
```
- Gate for 12.0.1: targeted tests, one full suite, merge_check (FRONTEND == HEAD), a merge onto main that keeps the mobile commits, a backup plus a restore-check.
