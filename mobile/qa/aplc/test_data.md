# AP-LC (P28): real writes on KKT preview (fixture bookings only)

All through the app (Expo web build, the Owner's linked test phone "AP-LC QA owner"), except where marked **website**.
Times are UTC, 2026-12-17. The orchestrator runs `app_track_fixture.py --p28-cleanup` afterwards (not run here).

| # | When | Booking | Action (route) | Result / numbers |
|---|---|---|---|---|
| 0 | 01:22 | — | phone link (POST /link, Owner approve, poll) | link "AP-LC QA owner…" — revoked at the end (see bottom) |
| – | ~01:31 | BK-2627-3379 (ZZ 5) | agreement-signed (refused) | **nothing written**: 422 "Upload the signed agreement copy…" (the agreement card's rule is p5_first). One PIN stamp spent. version stays 1 |
| 1 | 01:35:29 | BK-2627-3378 (ZZ 4) | cancel (+PIN), policy deduction | Cancelled; **RF-2627-1005** Pending ₹900 (received ₹1,000 − 10 % ₹100); C-1004 Available |
| 2 | 01:35:34 | BK-2627-3378 (ZZ 4) | refund pay RF-2627-1005 (+PIN): NEFT/RTGS, SBI, ref "AP-LC test refund", 2026-12-17 | RF-2627-1005 **Paid** (a book entry; no money moves) |
| 3 | 01:37:03 | BK-2627-3380 (ZZ 6) | transfer → C-1202 (+PIN), revise agreement, old flat Available; Confirm tapped twice → 1 POST | flat_id → C-1202, 9 bills re-bound; C-1102 Available, C-1202 Booked |
| 4 | 01:37:10 | BK-2627-3380 ↔ BK-2627-3381 | swap (+PIN); first answer dropped after the save → "Checking…" → 2 POSTs, **one key**, replayed | ZZ 6 now on C-1103's flat id, ZZ 7 on C-1202's |
| – | 01:37:2x | BK-2627-3381 (ZZ 7) | transfer with the body's flat swapped in flight for its own flat (refusal check) | **nothing written**: 400 SAME_FLAT; version stays 2 |
| 5 | 01:38:51 | BK-2627-3379 (ZZ 5) | waiver request by the Owner in the app (+PIN: the sheet appeared), Account share ₹500 | **WV-2627-0106** self-approved, **CN-2627-0071** (PDF opened: CN-2627-0071.pdf, `%PDF-`) |
| 6 | 01:38:54 | BK-2627-3379 | **website** waiver request as accounts@kkt.in (Amit Verma, a non-owner with finance.waiver.request), ₹300 | **WV-2627-0107** Pending |
| 7 | 01:38:59 | BK-2627-3379 | waiver approve WV-2627-0107 in the app (+PIN) | Approved, **CN-2627-0072** |
| 8 | 01:39:01 | BK-2627-3379 | **website** waiver request as accounts@kkt.in, ₹200 | **WV-2627-0108** Pending |
| 9 | 01:39:06 | BK-2627-3379 | waiver reject WV-2627-0108 in the app (no PIN) | Rejected |
| 10 | 01:39:12 | BK-2627-3379 | waiver cancel WV-2627-0106 in the app (+PIN) | Cancelled (CN-2627-0071 kept, marked Cancelled; credits reversed) |
| – | 01:44–01:47 | BK-2627-3379 / BK-2627-3380 | refusal checks (JRN-1109): demand on the billed GST line → 409 ALREADY_DEMANDED; cancel + complete with the body changed in flight → 422 | **nothing written** (versions and updated_at unchanged); run twice (the first run stopped at the lock step) |
| EL-1 | 01:45:10 → unlocked 01:45:15 | company KK0001 | **Emergency Lock** with the EL test lock code (website staff PIN box, code + phone empty) while the app's waiver form was open | app: curtain, form gone; server: nothing written. **UNLOCKED** at once with the 10-digit code (the script's `finally`; it crashed reading the website while locked) |
| EL-2 | 01:47:11 → unlocked 01:47:14 | company KK0001 | Emergency Lock again (the clean JRN-1110 run) | same result; **UNLOCKED** with the 10-digit code right after; `/lock-state` = `{"locked": false}` |

History: each app write is the website's own audit row with `via: owner_app` in its changed fields (e.g. booking.cancel 01:35:29). The swap shows as one `booking.transfer` row on each booking (ZZ 6: 01:37:10, ZZ 7: 01:37:11) although the app sent it twice with one key.
