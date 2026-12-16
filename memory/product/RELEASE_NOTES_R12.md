# Release 12.0.2 (phase-release-12.0.2): PAY2, a money fix

- **A payment can no longer be dated in the future with auto allocation.** `POST /api/payments` and the owner-app `POST /owner-app/v1/sales/payments` now refuse a future payment_date in every allocation mode. The answer is the website's existing 422 "payment_date cannot be in the future", which before applied to manual allocation only.
  - Q-1640: 80 of 80 refused, 0 written. Before the fix, auto allocation accepted it on both the website and the app.
- Valid payments are unchanged (Q-1641): 0 differences in receipts, allocations, ledger, Universal or FIN golden, and laws 41/41.
- On preview, exactly 1 payment is future-dated: KKT/9899/00001, 2099-01-01, now Bounced. Data is not changed.
- Report: memory/qa/phasePAY2/pay2_report.md

# Release 12.0.1 (phase-release-12.0.1): OABK-I1, an app-blocking server fix

- **POST /api/owner-app/v1/books now runs under the owner-app Idempotency-Key.**
  - A resend with the same key (a lost answer, a retry or a double tap) returns the first answer, with the same `book_id` and `Idempotent-Replay: true`, and starts nothing.
  - Without a key it answers `428 IDEMPOTENCY_KEY_REQUIRED`. The shipped Expo app already sends a key on every POST.
  - Q-1590: 50 keys × 5 sends gave 0 extra books.
- **New: GET /api/owner-app/v1/books** lists this phone's own books from the last 24 h, recent first, each as `GET /books/{id}`.
- **`Access-Control-Expose-Headers: Content-Disposition`** is now sent on the owner-app books and documents file routes, so a browser build can read the file name. Nothing else in CORS changed.
- Unchanged (Q-1591): book contents (5 kinds, text equal), rights, limits, the lock 409, and every other owner-app answer (the LANE1 replay, 266/266 equal).
- Report: memory/qa/phaseOABKI1/oabki1_report.md

# Release 12.0.0 (phase-release-12) — R12a

## Live-fix first
- **LIVE1 — export worker crash/timeout hang (live R11).** On 314ddcb the shared export worker had no crash or timeout
  handling: a worker killed while idle or mid-render (OOM, kill) left every later CUS-1 statement book waiting forever.
  R12 ships the chain's pool (BW1 crash/timeout handling + the PDF1 idle-kill fix): a killed worker now ends the job
  cleanly ("stopped" / the website's failed-PDF 500) and the next one runs. Test: `tests/test_live1_pool_kill.py`.

## What is in it (merged in order onto 314ddcb)
1. The chain at phase-bka5b: BKA1a/1b, BKA3a–3d, LANE1, BKA5a (owner-app payments), PAY1, IMP1, WPF2a, OB2, IMP2, OB2-r1,
   BW1R (book renders in the shared worker), PDF1 (website PDFs + docgen render off the API loop, byte-equal),
   BKA5b (owner-app booking documents).
2. phase-dl1 — FIN-1 "Total deal (incl. charges)" wording (labels only; every figure unchanged).
3. phase-gt1, phase-stp.
4. phase-wpf, phase-wps — website company / project scope security fixes.
5. phase-oabk — owner-app books, re-applied onto the BW1R pool (phase-bw1 itself not merged).

## Behaviour changes users can see
- FIN-1 shows "Total deal (incl. charges)" (DL1).
- The VOID watermark on voided register documents always uses the PDF fonts (DejaVu); a fresh server used plain
  Helvetica before.
- Website PDFs no longer slow other screens while rendering (PDF1); owner-app booking documents and books are live.

## Open items carried
- RO1 (PRJ-1 Excel row order after a PDF on R11; reproduced vs R11 in the R12a BW1 comparison; order only).
- METER1 (P16), FLK1 entries — see FORK_GUIDE.
