# Phase BKA3b (MASTER_PLAN P09): flat holds on the owner-app API

- Branch `bka3b` from phase-bka3a (869201b). Tag `phase-bka3b`. Backend only; ships with R12.
- Lab: a private copy of the preview DB (mongod 27141), lab backend `routed`, fake storage only (as BKA3a; evidence of BKA3a has the server script).

## What was built
- `routers/owner_app_holds.py`, thin wrappers over the website's A3 status route (`inventory.set_status` → `flat_status.change`, the one rule set, race-safe on status + version) and its undo (`inventory.undo_status`):
  - reads (reader lane): `GET /sales/hold-reasons` → the website's master list (masters.hold_reason.view); `GET /sales/flats/{id}/hold` → the website's flat card (status, version, detail; no detail without inventory.real_status.view);
  - writes (writer lane, unchanged from BKA3a): `POST /sales/flats/{id}/hold`, `…/release`, `…/undo {token}`.
- The answers follow the orchestrator's ruling (a):
  - changed → the website's body unchanged;
  - the one flat skipped → 409 with the website's own skip code + reason + the skip item, or 403 PERMISSION_DENIED for PERMISSION. None is kept by the key, so a retry is real;
  - NO_CHANGE where the flat is already on Hold **by this same person for the same customer** → 200 with the current hold, not kept (`owner_app_writer.Unstored`, generic). NO_CHANGE held by anyone else (or for another customer) → 409 NO_CHANGE.
- **Requirement wording corrected (ruling b):** this route has no FLAT_HELD_BY_OTHER / FLAT_NOT_AVAILABLE codes; the website answers with skip codes (NO_CHANGE, NOT_YOUR_HOLD, LOCKED, NOT_MANUAL, VERSION, PERMISSION). The override right is `inventory.hold.release_any`; `sales.hold.release` guards only the legacy flat / block status routes and booking create.
- Expiry (ruling c): no app route; the website's sweep (`POST /api/inventory/holds/expire-sweep`) expires app holds like website ones (lab).
- Docs: README §17, contract.json, openapi, permission matrix, data map.

## Proof (lab copy, evidence/)
- **Q-1465, Must 0: 0 differences** over 40 twins. Each twin is the same change by the same person on two Available flats with the same starting state, once on the website and once on the app.
  - Compared: the flat (status, hold, block, reason, by whom), every audit row (the app's carry after.via = "owner_app"), notifications and the answer.
  - Cases: hold with a reason ×4 (one as Sales), Other + note ×4, expires_at ×4, for another user ×4; release own ×3; release another's with release_any ×3; release another's without it → NOT_YOUR_HOLD ×3; undo ×3; expiry by the website's sweep ×3; Booked → LOCKED ×3; already held by another → NO_CHANGE ×3; no right (Accounts) → the website's 403 ×3.
- **JRN-899 / ruling (a):**
  - the same key again → 200, `Idempotent-Replay: true`, the same body, one flat.held row (via owner_app);
  - "already yours" with a new key → 200, status Hold, nothing kept by the key;
  - the same person for another customer → 409 NO_CHANGE.
- **Q-1466, Must 0 double holds: 0.** 100 races through a barrier on 20 flats, each raced 5 times and released on the website between races. 50 were phone vs phone (owner vs sales) and 50 phone vs website; every 4th phone-vs-website race gives the website 50 ms less head start, so both sides win some.
  - Result: exactly one winner and one flat.held row each, 100/100.
  - Losers: 75 × 409 NO_CHANGE (the app) and 25 × 200 skipped NO_CHANGE (the website).
- **JRN-903:**
  - Owner: grid / card show Hold, the card has the hold detail.
  - Sales: grid / card show Hold, masked (no detail).
  - `GET …/hold` equals the website's flat card for both.
  - Present: no hold fields for either.
- **JRN-904:** locked → 409 LOCKED, the flat unchanged.
- **JRN-900** (held by another → 409 NO_CHANGE, nothing written), **JRN-901** (= Q-1466) and **JRN-902** (release own; another's with / without the override, i.e. release_any per ruling b) are covered in the twins above. No right → the website's 403.
- In every run: 0 website idempotency claims on app paths.
- **Q-1467 (website p95, the Q-252 method):** 10 phones at 60 calls/min. The mix is 1 % holds and 1 % releases of the phone's own last hold; the rest is grid 33 %, card 25 %, current hold 20 % and Present 20 %. The website-only control runs the same mix through the website's routes (Present → flat card).

| Trial | App | Control | App − control |
|---|---|---|---|
| 1 | +9.7 % | +8.5 % | 1.2 |
| 2 | +9.3 % | +4.9 % | 4.4 |
| 3 | −0.1 % | −10.3 % | 10.2 (noisy: the control below its base) |
| 4 | +8.8 % | +6.4 % | 2.4 |
| **Median** | **+9.05 %** | +5.65 % | 3.4 |

  - Must ≤ 15 % and Plan ≤ 10 % are met.
  - The lane check (≤ control + 5) holds in trials 1, 2 and 4 and in the median. Trial 3's control ran 10 % under its own base, so a 4th trial was run (orchestrator rule) and the median is judged.
  - All app calls answered 200.
- Tests: tests/test_bka3b_holds.py (routes need a phone, openapi, each skip → its refusal and never kept, "already yours" → 200 not kept).
- **Full suite** (standard: sa, 4 shards × 1 worker): 368 / 4 skipped; 598; 414 / 8 skipped; 437 / 2 skipped → **1,817 passed, 0 failed**.
