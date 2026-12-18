# AP-LC (MASTER_PLAN P28): booking lifecycle actions in the app — report

Built on the AT2 server (12.1.1). App-only changes under `/app/mobile`. Evidence files sit next to this README.
How it was run: the Expo web build (:3001) driven by local Playwright (`drive.py`), the Owner's test phone linked
through the real link flow (`kit.py link`, approved by the Owner), Sales NoP5 linked the same way for Q-1673; both
links revoked at the end (01:55 UTC). Website reads are the website's own `/api` routes with the same person's
website login. Real writes: `test_data.md`.

## What was built
- `app/life/[bid].tsx` — one screen per action (`?k=`): the website's fields → summary → PIN sheet when the route
  takes a stamp → ONE Idempotency-Key per attempt (AP-W1 `runWrite`) → the server's answer with its number → the
  booking re-read. A refusal keeps the form and its input ("Change the details").
- `src/life/plan.ts` (what each kind sends + the website's form checks), `Fields.tsx` (forms + the live cancellation
  preview), `Pickers.tsx` (the AP-PR grid as the transfer picker: project → tower → floors, only Available flats other
  than the booking's own can be tapped; swap: the website's Active-bookings list, searchable), `Done.tsx`.
- Actions sheet (`src/bookings/Actions.tsx`): an allowed key opens its form (agreement_signed, correct_signed, cancel,
  transfer, handover, pay_refund); record_payment = AP-PY; print = the Documents; revise / change_plan = "Use the
  website for this". The website's own extra conditions are kept (More menu: signed / not signed; canComplete;
  RefundsTab canPay).
- Booking detail: **Waivers & credit notes** panel and **Other charges** by the person's `/me` `rights` (read fresh
  with the booking): view / request (Active) / approve+reject (Pending) / cancel (Approved) / finance.demand.create
  (line not billed, Active). The detail re-reads on every return (`useFocusEffect`).
- Credit notes open through the documents route (`credit_note`); after a cancel or a refund pay the website's
  **Cancellation / Refund letter** (a register document) is offered.
- `errorText.ts` regenerated: the scan (`qa/apw1/reachable_codes.py`) now follows handlers passed by value from the
  owner-app modules' top level → 97 reachable codes (12 new: ALREADY_DEMANDED, ALREADY_SIGNED, CASH_INSUFFICIENT,
  CROSS_PROJECT_SWAP, EXPORT_LIMIT, NOT_SIGNED, PENDING_PAYMENTS, REFUND_NOT_PENDING, SAME_FLAT, SELF_APPROVAL,
  WAIVER_OVER_OPEN, WAIVER_STATE) + `DETAIL_TEXT` for the p5_first 422 sentence. LOCKED / 429 / drops: AP-W1 as is.
- `src/sales/Floor.tsx`: the AP-PR floor row moved out of the tower screen (same look) so the picker reuses it.

## Journeys
| JRN | Result | Numbers / evidence |
|---|---|---|
| JRN-1103 | **BLOCKED (fixture)** | ZZ 5's agreement rule is **p5_first** (the agreement card says so; `billing_rule` is not in the booking read, so the website also offers "Mark agreement signed"). The app's PIN + POST got the website's own 422 "Upload the signed agreement copy…", shown as "This booking needs the signed agreement copy first. Mark it done on the website, in the Agreement card."; form kept; nothing written (version 1). Correct signed: `/actions` says "Agreement is not marked signed yet" → reason, no button. `jrn1103.json`, `jrn1103_signed_*.jpeg` |
| JRN-1104 | PASS | ZZ 4: preview in the app = the website's (5 lines, ₹1,000 − ₹100 = ₹900); cancelled → **RF-2627-1005** Pending ₹900 → paid (NEFT/RTGS, SBI, ref, 2026-12-17) → Paid; C-1004 Available; dues 0; History `booking.cancel` via owner_app. Cancellation / Refund letter in the register. `jrn1104.json`, `jrn1104_*.jpeg` |
| JRN-1105 | PASS | ZZ 6 → C-1202 by the grid (9 bills re-bound; C-1102 Available, C-1202 Booked); swap ZZ 6 ↔ ZZ 7 (one swap row each); SAME_FLAT → "The booking is already on this flat. Pick another flat.", reason kept, nothing written. `jrn1105.json` |
| JRN-1106 | PASS | ZZ 5: Owner request → PIN sheet shown → **WV-2627-0106** self-approved + **CN-2627-0071** (PDF opened, `%PDF-`); website request (accounts@kkt.in) **WV-2627-0107** → app approve (+PIN) → **CN-2627-0072**; **WV-2627-0108** → app reject (no PIN); WV-2627-0106 → app cancel (+PIN). Account due moved only on approve / cancel: −₹500 (self-approve), 0 (request), −₹300 (approve), 0 (reject), +₹500 (cancel); total due also carries the GST on agreement; WV 0106–0108 and CN 0071–0072 with no gaps. `jrn1106.json` |
| JRN-1107 | PASS | Cancelled / Completed bookings: cancel, transfer, handover show the server's reason ("Booking is Cancelled" …) with no button; revise / change_plan "Use the website for this". `q1673.json`, `q1673_*_BK-2526-3853.jpeg` |
| JRN-1108 | PASS | Double tap on transfer → 1 POST, one result; swap answer dropped after the save → "Checking…" → 2 POSTs with **one key** → one swap row per booking. `jrn1105.json` (`*_posts`) |
| JRN-1109 | PASS | Billed GST line (deep link to the app's charge form) → 409 → "This charge is already billed. Nothing was changed."; cancel + complete with the body refused in flight → 422 "Some details are missing or not valid."; the typed reason kept; nothing written. `jrn1109_1110.json` |
| JRN-1110 | PASS | Lock (EL test code) while the app's waiver form was open → submit → the curtain; the form gone; cached data wiped (only the device key + the unsent write's key slot remain, by AP-W1 design); server unchanged; **unlocked** right after. `jrn1110_curtain.jpeg` |

## Questions
| Q | Result | Numbers |
|---|---|---|
| Q-1671 | **0 differences** | App reads vs website reads on ZZ 4–7 (status, flat, dues, ledger, demands, refunds, waivers, numbers): 0 of 40 fields differ; History via owner_app present for cancel / transfer / swap. `q1671_app_vs_website.json` |
| Q-1672 | **0 doubles** | 1 double tap (1 POST), 1 drop (2 POSTs, 1 key, 1 swap), 422 method for cancel + complete. |
| Q-1673 | **0 differences** | 14 rows (Owner + Sales NoP5 × ZZ 4–7 + BK-2526-3872 / 3886 / 3853): app offered = website offered; 0 shown-when-hidden, 0 hidden-when-shown. revise / change_plan counted apart (website-only by decision). `q1673.json` |
| Q-1674 | **0.91 / 0.69 / 0.69 %** dropped | 3 runs × 4 moments (Actions sheet, transfer form + grid, summary, submit→PIN→refusal); worst moment 2.24 % (first transfer form). `q1674_frames.json` |

Look: `look_360_*`, `look_390_reduce_*`, `look_1024_*` (every sheet, form + summary).

## Open / for the server
1. **JRN-1103** needs a fixture whose agreement rule is not p5_first (or an owner-app route for the website's
   Agreement card with the paper). Both surfaces refuse the old route on ZZ 4–7 today.
2. **Transfer / swap keep the old `flat_snapshot`**: after the move `flat_id` is right but `flat_snapshot.flat_number`
   still says the old flat (ZZ 6 shows C-1102 while on C-1103's flat id). The website's hero shows the same stale
   number; the app follows the read. The transfer answer's `from_flat` is empty for the same reason.
3. The website's "Cancel" on an approved waiver checks `role_name == Super Admin`; the app uses `finance.waiver.cancel`
   (as decided). Equal for every person tested.
4. Approve on one's own request: the website greys it by user id; `/me` has no user id, so the app shows the button and
   the server answers SELF_APPROVAL in plain words.
