# AP-BL-r1 report (bookings P5 rule + fixture run)

Commits:
- `a6ec984`: P5 rule.
- `0ac0cdc`: Q-1610 and Q-1621 proof.
- `1fd7c8a`: Home crash fix.
- The plans-refusal fix and this report are in the last commit.

AP-W1-r2 is reported in `../apw1/R2_README.md`.

No server change. Lock and PIN logic unchanged. English only. No new modules.

## 1. P5 rule: WP5 ruling B (corrected)
All client-side P5 gating is gone: `src/p5.ts` is removed, and the flat card, wizard, list and detail no longer
read `person.p5`. Each field shows only when its route returned it.
- **Detail:**
  - The three totals (deal, agreement, P5) and the money strip.
  - The P5 / Account / Other split: only when the summary carries the cash fields.
  - Timeline amounts and demand splits (`cash_demand_paise`).
  - Ledger rows: if the ledger route refuses, the screen says "You don't have access to the ledger."
  - Refund and deduction on a cancelled booking.
  - The cash band: only when `enabled`.
- **Documents:** every demand letter, receipt and register document the routes return, including P5 ones.
  If the register route refuses, the screen says "You don't have access to the document register."
- **List:** the dues line shows when the row carries `card.balance`.
- **Flat card and wizard:** the P5 rows and the cash-in-agreement field show when the price route returns `p5`.
  These two files were restored to their AP-BK code. Before booking, `git diff 181e81b` on them is empty.
- **Present mode:** unchanged. It uses its own P5-free routes.

| Re-run | Result |
|---|---|
| Q-1610 (Owner), `r1_q1610_*.json` | 30 input sets; 29 compared against the website's `POST /api/flat-cost/{id}/price` with the same body. **0 differences.** (One set sent no new request: same inputs.) |
| Q-1621 sample of 10 (Owner), `r1_q1621_owner_sample10.json` | **581 figures, 0 differences**, and equal row counts. Every figure the website route returned is on the app screen. |

## 2. Q-1612 / Q-1622 with the real fixture "ZZ App Sales NoP5" (`r1_fixture_q1612_q1622.json`)
- **Link:** the phone linked as the fixture this time, and the Owner approved it through the website API.
  After the run it was unlinked (revoked as the Owner). Admin links now show 0 pending and 0 linked.
- **What the app showed, against what the routes returned for this person:**
  - Flat card: 9 price rows returned, 9 shown. 0 missing, 0 extra. This includes "P5 mode" and "P5 total",
    because the route returns them (ruling B).
  - Wizard, Price & Plan: the same 9 rows, 9 shown. The cash-in-agreement field is shown because the route returns
    `p5`.
  - Wizard, Who step: no P5 text.
  - **Confirm step: not reachable for this fixture.** `GET /sales/flats/{id}/plans` refuses it: the role lacks
    `masters.payment_plan.view`.
    - The app now says "You don't have access to payment plans." (before, it showed an empty row).
    - Next stops at "Pick the payment plan", so Confirm was never shown or pressed.
    - This is a gap in the fixture's role, not in the app.
  - List (Q-1620 for the fixture): matches the website's `/api/bookings` for the fixture.
    Active 84/84, All 90/90, "Thakur" + Cancelled 1/1, + Active 21/21: 0 missing, 0 extra, 0 different.
  - BK-2627-3284 (P5 split): 24 figures, 0 differences. "Total P5 mode" and the "P5 mode … of …" split are shown,
    because the routes return them to this person.
  - BK-2627-3375 (cancelled): 59 figures, 1 harness difference. The split line reads "no account share" where the
    harness expected "₹0". That is the website's own wording for zero (MoneyStrip SplitPart), so the app matches.
  - The ledger is refused for this person and the app says so. The register is refused and the app says so.
- **Crash found and fixed:** the fixture's Home has **no Sales report cards**, so the always-on Sales folder was
  empty. The tile crashed ("Cannot read properties of undefined"). Now the tile reads "Flats and bookings / Open
  Sales" and opens the folder with Flats and Bookings.
  Recheck (`r1_sales_only_home_*.jpeg`), Owner's link with an empty report list: 0 contrast failures in all three
  themes. The fixture's own home shot flagged 2 of 12 texts, taken straight after unlock; I read that as the
  entrance fade.
