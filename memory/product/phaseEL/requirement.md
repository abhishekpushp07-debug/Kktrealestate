# Phase EL: Emergency Lock (2 pockets: EL1 server, EL2 website screens)

- Version: phase-el1 (branch `el1` from phase-release-9), then phase-el2 (branch `el2` from phase-el1). Each is gated at pocket level (golden_rules PRIORITY RULE). Both reach main only in the R10 release gate.
- Owner decisions: MASTER_GUIDE.md "EL" section (2026-12-08). The open item there ("show the guessing rule to the owner before the build") is closed by the owner's full-authority order of 2026-12-10 ("Do not ask me … take all the decisions"). The rule below is the orchestrator's decision and is recorded in the guide.
- Facts used (explore 2026-12-10):
  - MC2 suspend = the precedent (platform_console.py ~85–96: status + cs.SUSPENDED set + session_epoch bump + refresh tokens revoked; deps.py ~108 returns 401 with no DB trip).
  - The owner app lock-state is hard-coded false (owner_app.py:310); 409 LOCKED is reserved in the contract.
  - Staff sign-in = company code + phone + PIN (Login.jsx staff tab).
  - The PIN guard is 5 wrong / 15 min.

## Goal
In an emergency the Owner types a secret 6-digit code where staff sign in, on the website or in the app. The whole company then goes behind a plain white curtain: every staff screen, the Owner's own screens and every owner-app phone. Every session ends and nothing is deleted. Only the secret 10-digit code, typed the same way, lifts the curtain. In the app, "Unlink" is the company panic button: one confirmation, then the same lock.

## Decisions (orchestrator)
- **Home company (KKT) only in this phase.** All data is keyed by company_id, so other companies can get it later. Non-home companies see no EL word, card or route (route → 404).
- **Codes:**
  - Only the Owner (role Owner) sets them, in Settings → "Emergency Lock", with his current password re-typed.
  - Lock = 6 digits. Unlock = 10 digits.
  - Refused: all-same digits, straight runs (123456, 0123456789…) and any code equal to an existing staff PIN of the company. In the other direction, setting or changing any staff PIN equal to the lock code is refused with the normal "choose another PIN" text, which never reveals why.
  - Stored only as bcrypt(code + pepper). The pepper is derived with HKDF from the existing server secret ENCRYPTION_KEY (or JWT_SECRET if that is absent) with the label "kkt-el-pepper-v1". **No new env variable.**
  - Nobody can read the codes back, not even the Platform Owner. If the server secret is ever rotated, the Owner sets the codes again (the Settings card then says "Set again").
- **Where they are typed (hidden, no visible button):**
  - **Website:** the staff sign-in PIN box. Company code and phone may be left empty (empty company code = home company). The PIN box quietly accepts 10 digits.
    - 10 digits → unlock attempt.
    - 6 digits → the normal sign-in runs first. Only if that fails, the lock code is checked.
  - **App:** the hidden keypad / app PIN entry (POST /v1/unlock {pin}), with the same 6/10 rule.
  - A wrong code looks exactly like a wrong PIN: same text, same timing (dummy bcrypt).
- **Guessing guard (the decided rule):**
  - Per device/IP: 5 wrong EL tries in 15 min block that device for 60 min.
  - Company-wide: more than 30 wrong tries in 60 min puts every further try company-wide at 1 per minute for 60 min. This slows an attack, but a real Owner can still get in within minutes. There is no full block, so an attacker cannot stop the Owner from locking or unlocking.
  - Every EL try, right or wrong, writes a permanent history row (time, IP, device, result; never the code) and alerts the Owner (an in-app notification + email to the Owner's email through the app's existing send_email, if configured).
- **What the lock does (one server action, the same for website, app and panic):**
  - company status "Locked", plus a LOCKED set like cs.SUSPENDED (refreshed every 5 s and on change);
  - $inc session_epoch for every user of the company and revoke all refresh tokens;
  - every company request → 409 LOCKED with no DB trip;
  - sign-in for company users → 409 LOCKED;
  - owner-app lock-state → {"locked": true} and every owner-app route → 409 LOCKED, so the app wipes its local data and shows its deity cover;
  - the company's signed/token links (docgen shared, brochure token, site-visit token/.ics/cancel, receipt verify/{code}, export/file/universal/backup downloads) and the customer portal (including its login) answer as if not found while locked;
  - **the public marketing website (CMS) stays up, unchanged**, including its enquiry, brochure and site-visit forms and the media used by published CMS content. It holds no business data, and going dark would reveal the lock (orchestrator, 2026-12-11).
  - Nothing is deleted. Background jobs (nightly dues etc.) keep running unchanged, and outgoing customer messages are not changed in this phase.
- **Unlock:** lifts the curtain. Sessions stay ended (everyone signs in again). Owner-app phones stay linked, except a panic phone, and need their app PIN again. History row + Owner alert.
- **Panic (app Unlink):** POST /api/owner-app/v1/panic for a linked Owner/Super Admin phone, after the one confirmation in the app. It runs the same lock action, revokes THIS phone's link, and answers "wipe". The normal one-phone revoke stays in Settings → Owner app card (OA1).
- **The white curtain (EL2):** a plain white full screen with no text, no logo and no way back, above the router. It shows on any 409 LOCKED and on the sign-in page answer. Under the curtain, the sign-in address shows a white page with one unlabeled 6–10 digit box. That box is the only way to type the unlock code. The builder shows a screenshot of this before the EL2 tag.

## Functional requirements (EL1 = server)
- REQ-1370 [event] When the Owner saves the EL codes with his password, the system shall store only their peppered bcrypt hashes.
- REQ-1371 [unwanted] If a new lock code is trivial or equals a staff PIN of the company, then the system shall refuse it.
- REQ-1372 [unwanted] If a new staff PIN equals the lock code, then the system shall refuse it with the normal PIN-choice message.
- REQ-1373 [event] When a correct lock code is entered at a sign-in place, the system shall lock the company.
- REQ-1374 [state] While the company is locked, every request of that company shall get 409 LOCKED.
- REQ-1375 [state] While the company is locked, the owner-app lock-state shall answer locked = true.
- REQ-1376 [state] While the company is locked, the company's signed links and the customer portal shall answer as not found.
- REQ-1377 [event] When the company locks, the system shall end every session of the company.
- REQ-1378 [event] When a correct unlock code is entered at a sign-in place, the system shall lift the lock.
- REQ-1379 [unwanted] If an EL code is wrong, then the answer shall equal a wrong-PIN answer in text and timing.
- REQ-1380 [unwanted] If a device makes 5 wrong EL tries in 15 minutes, then the system shall block that device for 60 minutes.
- REQ-1381 [unwanted] If the company gets more than 30 wrong EL tries in 60 minutes, then the system shall allow 1 try per minute company-wide for 60 minutes.
- REQ-1382 [event] When any EL try happens, the system shall write a history row and alert the Owner.
- REQ-1383 [event] When a linked Owner/Super Admin phone sends panic, the system shall lock the company and revoke that phone's link.
- REQ-1384 [always] Locking and unlocking shall delete no business data.
- REQ-1385 [always] Non-home companies shall see no EL word, card or route.

## Functional requirements (EL2 = website screens)
- REQ-1386 [state] While the company is locked, the website shall show only a plain white screen.
- REQ-1387 [always] The Settings "Emergency Lock" card shall be shown to the Owner only.
- REQ-1388 [always] The staff PIN box shall accept 10 digits without hint.

## Quality requirements
```
Q-315  Tag: EL.Secrecy
       Scale: code values or reversible forms in DB, logs, history, API answers, errors, browser storage
       Meter: grep of a DB dump + logs + history + HAR after set/lock/unlock in the lab
       Must: 0
       Plan: 0
Q-316  Tag: EL.Curtain
       Scale: company endpoints (all routers, incl. public links and owner-app) answering other than 409 LOCKED / not-found while locked
       Meter: route sweep from openapi.json as 3 roles + public + 1 linked phone, in the lab
       Must: 0
       Plan: 0
Q-317  Tag: EL.Speed
       Scale: time from the correct code to the first 409 on another worker / another phone
       Meter: lab, 2 workers, 10 trials
       Must: ≤ 6 s
       Plan: ≤ 2 s
Q-318  Tag: EL.NoOracle
       Scale: difference between a wrong-EL answer and a wrong-PIN answer (body, status, p50 time)
       Meter: 200 tries each, lab
       Must: same body/status, p50 within 15 %
       Plan: within 5 %
```
