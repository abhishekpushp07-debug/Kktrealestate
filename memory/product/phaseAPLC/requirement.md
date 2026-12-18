# Phase AP-LC (MASTER_PLAN P28): booking lifecycle actions in the app

- Phase version: phase-aplc. Two pockets, in order:
  - **AT2** (server, web_app_dev, branch `at2` from phase-release-12.1.0, released as **12.1.1**). It is tiny and unblocks the app:
    - `GET /owner-app/v1/me` also returns the person's rights;
    - a P28 test-data fixture.
  - **AP-LC** (app, e1_expo_frontend_dev, /app/mobile only, on main after 12.1.1). No server change.
- Read first:
  - phaseBKALIFE requirement/journeys + the bkal1/bkal2/bkal3 reports (routes, stamps, the refusal order, declared deviations);
  - phaseAPBL (the booking detail + the Actions sheet), phaseAPW1 (the write client, PIN sheet, Idempotency-Key, open/share), phaseAPPY (the payment form pattern), phaseAPUI5 (Liquid Satin Glass).
  - The website is the reference. Read it, never edit it: `frontend/src/components/common/BookingOps.jsx` (+ `booking-ops/TransferSteps.jsx`: transfer + swap), `components/booking/BookingMore.jsx`, `AgreementCard.jsx`, `WaiversPanel.jsx`, `pages/BookingDetail.jsx`, and the Refunds page.

## AT2 (server): `/me` rights + the P28 fixture
- `GET /owner-app/v1/me` adds `rights`: the sorted list of the person's website permission strings, exactly as the website's `get_current_user` sees them, read fresh per call (the same source as `web_user`). Nothing else changes in `/me`.
  - Why: the website shows the waiver panel and its buttons by `can(right)`; without the list, the app can't show the same buttons.
  - The list is the person's own, so it reveals nothing new to them.
- `backend/tools/app_track_fixture.py --p28`: idempotent, website APIs only, KKT preview, as admin@kkt.in. It creates and records:
  - **ZZ App Test 4** (Active, Standard CLP, no P5 split) with ONE ₹1,000 cash receipt: for cancel with a refund, then refund pay;
  - **ZZ App Test 5** (Active): for agreement signed, then correct, plus a waiver request → approve, a waiver request → reject, and a waiver approve → cancel;
  - **ZZ App Test 6** (Active) + one more Available flat in the same tower: for transfer;
  - **ZZ App Test 7** (Active): with 6, for swap.
  - All on Available Tower C flats (or the nearest free tower), each one written into test_credentials.md (ids, numbers, flats).
- `--p28-cleanup`: cancels every remaining ZZ App Test 4–7 booking through the website (refund = what was received, paid as a book entry the AP-PY way) so every flat is Available again. Nothing is deleted. It is recorded the same way.
- Proof:
  - a targeted test for `rights` (an Owner, the Sales NoP5 person, and someone without `finance.waiver.view`);
  - the fixture run twice prints the same ids;
  - the contract/README updated, `owner_app_docs --check` green;
  - ONE full suite;
  - 12.1.1 release steps (merge_check, tag phase-release-12.1.1, OB2).

## AP-LC (app)
### Decisions
- **Where:** the booking detail's Actions sheet. Each key in `/actions` that is `null` (allowed) opens its own form. A key with a reason shows the website's reason, as today.
  - `agreement_signed` → Mark agreement signed (date with the wheel picker; the website's fields).
  - `correct_signed` → Correct signed date (new date + reason).
  - `cancel` → Cancel booking: first the cancellation preview read (charges, refund due), then the website's cancel fields (reason; refund choice as the website offers).
  - `transfer` → Transfer booking, with two modes exactly like the website's dialog:
    - "Move to another flat": pick an Available flat with the AP-PR Sales grid picker;
    - "Swap with another booking": pick an Active booking from the website's own list of others.
  - `handover` → Complete handover (the website's fields).
  - `pay_refund` → Pay refund: the booking's refunds read → pick the refund → mode, bank account + reference for non-cash, date, as the website's Refunds → Pay.
  - `revise`, `change_plan`: not in the app. Show "Use the website for this" (no button action).
  - `print` = the Documents section that already exists.
  - `record_payment` stays as AP-PY built it.
- **Not in `/actions`:**
  - **Other charges:** on the booking detail, a "Raise other charge" entry where the website shows it: the BookingMore other-charges section, shown when `rights` has `finance.demand.create` and the booking is Active.
  - **Waivers panel:** shown when `rights` has `finance.waiver.view`.
    - "Request waiver": `finance.waiver.request` and the booking is Active.
    - Approve / Reject on Pending: `finance.waiver.approve`.
    - Cancel on Approved: `finance.waiver.cancel`.
    - All of this is exactly WaiversPanel's `can()` conditions.
- **Every write (one rule):**
  - a summary sheet → the PIN sheet when the route needs a stamp → ONE Idempotency-Key per attempt → a success state with the new number (refund RF-…, waiver WV-…, credit note CN-…, demand) → the booking is re-read.
  - Routes that need a stamp: cancel, agreement-signed, correct, other-charges demand, transfer, swap, complete, refund pay, waiver approve, waiver cancel, and a waiver request when the person's `role` is the Owner. For the waiver request, the server's 401 PIN_REQUIRED-type answer is the final word: if it comes back, show the PIN sheet and retry with the SAME key.
- **Documents:** where the website offers a PDF after the action (credit note, refund voucher, demand), show "Open PDF" via the AP-W1 open/share and the BKA5b documents route.
- **Errors:** the server's refusals in plain words through `write/errorText.ts`. Add any new codes there (e.g. SAME_FLAT, ALREADY_DEMANDED, the WB-L1a p5_first 422) and keep the form open.
  - Network loss → "Checking…" + the same key. Lock → the curtain + wipe. 429 → the wait message.
- **No own rules.** Availability comes from `/actions` and `rights`. Every value comes from the server's reads. The app never computes refunds, charges or dues.
- **Look:** Liquid Satin Glass sheets, as AP-PY. English only. Narrow screens + reduce-motion respected.
- **Known small item:** the Confirm "Flat" line is empty on a direct link. It stays for P29.

### Test data rules (KKT preview)
- Real writes ONLY on AT2's ZZ App Test 4–7 bookings, at most once per action kind, except the waiver kinds as listed in AT2.
- Everything else is proven by website refusals (e.g. an action the booking's `/actions` refuses) or by the 422-invalid-body method.
- **Never send crafted out-of-range values to real data.**
- Record every real write in `/app/mobile/qa/aplc/test_data.md`. At the end, ask the orchestrator to run `--p28-cleanup`. Don't run it yourself.

## Requirements
- REQ-1733 [event] When the app asks `/me`, the server shall return the person's website rights, read fresh, as a sorted list.
- REQ-1734 [event] When `--p28` runs twice, the fixture shall create the ZZ App Test 4–7 bookings once and print the same ids.
- REQ-1735 [event] When an action is allowed by `/actions` and the person completes its form with the PIN, the app shall perform it through the owner-app route and show the server's resulting state and number.
- REQ-1736 [unwanted] If `/actions` gives a reason, then the app shall show that reason and offer no button for that action.
- REQ-1737 [unwanted] If the user taps twice or the network drops after send, then the action shall happen at most once.
- REQ-1738 [unwanted] If the server refuses, then the app shall show the plain reason and keep the form with the user's input.
- REQ-1739 [ubiquitous] The app shall show the waiver panel, its buttons and the other-charges entry under the same rights and booking-status conditions as the website.
- REQ-1740 [event] When a cancel is prepared, the app shall show the server's cancellation preview (charges and refund due) before the PIN.
- REQ-1741 [event] When an action produces a document, the app shall open it through the documents route.
- REQ-1742 [unwanted] If the company locks during an action, then the app shall show the curtain and the action shall be all or nothing on the server.

## Quality requirements
```
Q-1671  Tag: Trust.Lifecycle
        Scale: differences between the state the app shows after each real action and the website's own view (booking status, flat, ledger, dues, refund/waiver/demand rows, numbers, History via owner_app)
        Meter: website API reads after each real ZZ action
        Must: 0
        Plan: 0
Q-1672  Tag: Money.NoDouble
        Scale: actions applied twice
        Meter: double-tap + a forced network drop after send, on one real action and on the 422 method for the rest
        Must: 0
        Plan: 0
Q-1673  Tag: Trust.Offered
        Scale: actions/buttons shown differently from the website (shown when the website hides, or hidden when it shows) over the ZZ bookings + 3 real bookings read-only, for the Owner and Sales NoP5
        Meter: the app's sheet vs `/actions` + the website's WaiversPanel/BookingMore conditions
        Must: 0
        Plan: 0
Q-1674  Tag: Speed.Motion
        Scale: dropped frames while the lifecycle sheets open and submit (web meter)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
Q-1675  Tag: Server.Unchanged
        Scale: files changed outside /app/mobile by AP-LC; differences in /api answers other than `/me.rights` after AT2
        Meter: git diff; the AT2 targeted test + one full suite
        Must: 0
        Plan: 0
```
