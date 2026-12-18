# AP-LC (P28) — iteration memory
- Screens: `app/life/[bid].tsx` (one route, `k` = agreement_signed | correct_signed | cancel | transfer | handover |
  pay_refund | waiver_request | waiver_approve | waiver_reject | waiver_cancel | charge; `wid`, `line` params).
- Logic: `src/life/plan.ts` builds path/body/pin/summary rows/why per kind (website fields + checks only);
  `Fields.tsx` forms, `Pickers.tsx` (FlatPicker uses `src/sales/Floor.tsx`; SwapPicker = /sales/bookings Active),
  `Done.tsx` success (WV/CN/RF numbers, credit note via documents `credit_note`, register "Cancellation" letters).
- Booking detail: `/me` read with the booking (rights), `/sales/waivers?booking_id`; `Waivers.tsx`, `Charges.tsx`;
  `useFocusEffect` re-read. Actions sheet: allowed + website condition → form; revise/change_plan → website.
- PIN: every lifecycle route except waiver reject; waiver request only when role = Owner (PIN_REQUIRED → ask + same key).
- Errors: errorText regenerated (97 codes), `DETAIL_TEXT` (server sentence → words) checked first in `textFor`.
- QA kit: `qa/aplc/kit.py` (link/approve/revoke, website + app reads on localhost:8001 — the preview edge blocks
  scripts), `drive.py` (local Playwright on :3001, key injected into localStorage, cover PIN typed).
- Findings: the booking read has no `billing_rule` (website shows "Mark agreement signed" on p5_first too and gets the
  422); transfer/swap don't refresh `flat_snapshot`.
- No dependencies installed.
