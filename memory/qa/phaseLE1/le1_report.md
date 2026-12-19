# LE1 — link a phone with company code + email + PIN · report

Release 12.2.4 (candidate `cand1224`). Branch `le1`: c8fe6e76 (code + tests + docs), c5bbb2d7 (lab + evidence).

## What was found first (sent to the orchestrator before coding)
- The staff PIN lives on the person's own `users` row: `pin_hash` (bcrypt, off the loop since 12.2.3), `pin_phone`, `pin_temp`; the lock is on the same row (`pin_failed`, `pin_fail_since`, `pin_locked_until`) and one function, `staff_auth.pin_check`, checks it for the website staff sign-in and for /link.
- The email login and the phone + PIN login are the SAME `users` row (email is stored lowercase, globally unique). The Owner has email + phone + PIN on one row.
- Preview: 6 active KKT persons with Owner-app access; 4 have an email but no PIN (Rajesh Kumar admin@kkt.in + 3 tscheck admins); 2 have both (the Owner, ZZ App Sales NoP5). Live was not read.

## What changed
- `POST /api/owner-app/v1/link` takes `email` OR `phone` (exactly one; both / neither / blank → 422 "Send your email or your phone number (one of them)").
- Email: trimmed, lowercased, this company only; a phone-login placeholder email (`…@phone-login.local`) counts as unknown.
- After the lookup the phone path's own steps run unchanged: the same dummy bcrypt on a miss, the same `pin_check` (so the lock is shared by construction), the same 401 INVALID_CREDENTIALS. By email the words are "Company code, email or PIN is wrong"; by email another company's code is one more wrong part (401), while the phone body keeps 12.2.3's 404 for it (REQ-1809).
- The link row and its history rows carry `identified_by` (email | phone) and `identifier` (the email, or the phone masked `97••••••15`); never the PIN. (Not `via`: that key is the app writer lane's audit tag.)
- Website Settings → Owner app: pending and linked rows show "Email …" / "Phone …" next to the role.
- Docs: owner-app README §4, contract.json (`link`), openapi `LinkIn` (email + optional phone). `owner_app_docs --check`: match. The openapi snapshot tool calls `phone` becoming optional a "type change"; it is a widening (every old body still validates).

## Results
| Item | Result |
|---|---|
| JRN-1177 Owner by email (mixed case + spaces) → pending → card shows email + device → Owner approves → poll gets the key → /me | PASS |
| JRN-1178 / Q-1709 7 wrong cases × 20 tries (unknown email, email with no PIN, wrong PIN, another company's code, no Owner-app right, unknown code, another company's person) | PASS: 140/140 identical status + body (401, "Company code, email or PIN is wrong"); case medians 202.7–210.9 ms (spread 8.2 ms, bucket ±150) |
| A refused request links nothing | PASS (0 new link rows) |
| JRN-1179 3 wrong by email + 2 by phone → 5th = 423; the right PIN refused on both paths; and the reverse order | PASS both orders |
| JRN-1180 the APK v2 phone body | PASS (pending; wrong PIN → the 12.2.3 phone words; another company's code → 404 as before) |
| JRN-1181 both / neither / blank → 422 plain words | PASS |
| JRN-1182 /api/openapi.json `LinkIn` has email; README §4; `owner_app_docs --check` | PASS |
| History: `identified_by` + `identifier`, PIN never present | PASS |
| Q-1710 full suite | PASS: sa 2118 / 14 / 0 · rs 2120 / 12 / 0 (244184a0) |

Evidence: `memory/qa/phaseLE1/evidence/` (le1_lab.json, card_desktop.png, card_mobile.png, le1_lab.sh, card_shot.py, boot.sh, boot_steps.txt); test `backend/tests/test_le1_link_email.py` (9).
