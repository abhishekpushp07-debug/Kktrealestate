# AP-FIX1: findings from e2e iteration_87

Commits (only `/app/mobile`; no server or web changes, no new modules, lock and PIN unchanged):
- `b52f2af`: step 1, the wizard follows the website's is3j rule, and the Confirm figures change. This commit also carries the BUG-3 Downloads change, because the commit pathspec picked it up.
- `ba384df`: step 2, a wizard handed another flat starts fresh.
- `74b61fe`: step 3, a flat with no payment plans can be booked without one.
- `9918024`: step 4, a flat with no cost shows the server's words under Next.

## BUG-2, wizard total: the website's rule, now explicit and proven
The website rule (`frontend/src/pages/BookingWizard.jsx`):
- `is3j = !!flatCost?.ready` (line 265). A cost-ready flat is priced only by the 3j-v2 price card (`PriceCard3J`, `/flat-cost/{id}/price`).
- `breakdown-preview` (`BreakdownCard`) is only the `!is3j` branch.
- The website wizard can't reach Price & Plan without `flatCost.ready`. Step 0 requires `!!flatCost?.ready` (line 296), so for booking that branch is never shown.

The app:
- It uses `/sales/flats/{fid}/price`, which is the website's `/flat-cost/{id}/price`, and **never calls breakdown-preview**. 0 such requests were seen in any run.
- Price & Plan labels now match the website card: "Total (before GST)", "Total GST", "Total deal value".
- Confirm now shows "Total (before GST)", "GST" and "Total final value". These replace "Agreement value" and "Total deal value".

Proof (`bug2_wizard_totals.json`). The same price body the app sent was posted to the website route:

| Flat | Total (before GST) | GST | Total final value | Price & Plan = Confirm = website |
|---|---|---|---|---|
| Tower C C-1402 | ₹75,28,800 | ₹3,76,440 | **₹79,05,240** | yes |
| Tower C C-1004 | ₹49,23,800 | ₹2,46,190 | ₹51,69,990 | yes |
| Tower A A-303 | ₹47,92,500 | ₹2,39,625 | ₹50,32,125 | yes |
| Tower B B-302 | ₹80,10,000 | ₹4,00,500 | ₹84,10,500 | yes |
| Tower B B-802 | ₹77,67,000 | ₹3,88,350 | ₹81,55,350 | yes |
| Orion OR-204 | ₹64,00,000 | ₹3,20,000 | ₹67,20,000 | yes |
| Orion OR-504 / 801 / 904 / 1103 | ₹92,00,000 | ₹4,60,000 | ₹96,60,000 | yes (×4) |

**10 of 10 the same.**

Not-cost-ready (legacy) flats:
- The preview has **98** of them; 140 are ready.
- Three of them (Ganesh Green Villas P1, P2, P3) were checked. The website reports `ready: false`, and its wizard wouldn't let them past step 0.
- The app shows the server's "This flat has no cost yet. Set it on the website first." and Next stays blocked.
- So there are no breakdown-preview figures to compare: neither app nor website shows them while booking. Screenshot: `legacy_flat_price_step.jpeg`.

Three app bugs found while proving this, all fixed:
1. **The wizard kept the previous flat's draft (step 2).** When the screen was handed another flat, it kept the last flat's step, price and draft. It now starts fresh for each flat. This is the same kind of bug as AP-DOC's stale booking.
2. **Flats with no payment plans couldn't be booked (step 3).** The app demanded a plan when the flat had none (the Orion flats). The website allows `(!plans?.length || planId)`. The app now does the same and says "No payment plans for this flat. You can book without one."
3. **A no-cost flat said "Waiting for the price" (step 4).** It now shows the server's words.

## BUG-2b, Present cost sheet total (server PRS1, 12.0.3)
- No app change was made.
- At the end of this pocket, `/api/health` still shows **12.0.2** (build 1e74080). So 12.0.3 is not there yet, and I couldn't re-check C-1402 in Present. I'll re-check it once 12.0.3 is live.

## BUG-3, second Prepare during a running book
- The tap is no longer dropped silently. The top of the list now says **"One book at a time. Wait for the current one to finish."** and scrolls up to the running book.
- Proof: FIN-1 PDF was started, then FIN-2 PDF was tapped. The message appeared and **1** book start was sent. See `bug3_one_at_a_time.json` and `.jpeg`.

## BUG-1, list order
- This is a server bug (BKS1, 12.0.4). No app change was made.

## Writes in KKT
- **1** book prepare (FIN-1 PDF, ready, 16 Dec 2026). The limit was 2.
- Nothing else was written. Every wizard check stopped at Confirm, and Confirm with PIN was never tapped.

## Known item
- On Confirm, the "Flat" line is empty when the wizard is opened by a direct link without the `number` parameter. It is filled when the wizard is opened from the building grid. I didn't change it.
