# Phase RC: Royal Report Cards (presentation only)

The golden rules were read before and after this pocket. Base: phase-a2-ready (8ef111e). Preview only; live untouched.

## What changed
- Every report-launch button on the Reports hub and the Powerful landing is now a bookmark card (REQ-815):
  - the notched tab silhouette (raised tab top-right, matching tab bottom-left, S-curve joins);
  - a jewel gradient and an inset panel of procedural silk-ribbon lines;
  - a "— Section" label, the report's question as the caption, a big thin serif headline, and three dots.
- The silhouette is an inline SVG path drawn in real pixels. One shared ResizeObserver redraws it, so tabs never stretch.
- Weight: no raster images, no new library, no new font.
- Colours (REQ-816), per `reports_plan_v3.md`:
  - Financials: Emerald & gold.
  - Customers: Sapphire & silver.
  - Classic segments take their section colour: Bookings Rose & gold, Project & inventory Teal & pearl, Leads Topaz & champagne. Control room is Slate & silver.
  - Universal is Amethyst & gold.
- Universal (REQ-817): the first group on the hub, as a full-width hero with a double gold edge and the deepest gradient. On a phone it is the first full-width card.
- Live figures (REQ-818/819) come from the new `GET /api/powerful/headlines`, which serves FIN-1/2/3 and CUS-2/3/4.
  - It reads the same cached no-filter build each report opens on (same `_run` and cache key, so the same P5, scope and waiver rules apply).
  - It builds only the reports this user may open. A failed report is left out, and its card keeps the name.
- The landing renders names first, then the figures fade in (REQ-821). A 4 s timeout and no retry mean a slow or failed call leaves the names.
- Motion (REQ-822): transform and opacity only, a spring lift and a glow. Reduced motion means no transition. Keyboard focus gets a 3 px ring.
- Phone (REQ-823): each group is a swipe row with the next card peeking (74 % width, scroll-snap). There is no page-level sideways scroll.
- The card markup is now a real `<a href>` (React Router Link) where the old one used a button with `navigate()`. The destinations are the same. Disabled "soon" tiles stay disabled buttons.
- All old testids are kept (`hub-tile-*`, `hub-figure-*`, `hub-caption-*`, `hub-universal-*`, `hub-one-click`, `hub-powerful-financials`, `pw-hub-*`). New: `pw-hub-fig-*`.
- Not touched: any route, permission, report screen, figure, export, the order inside a group, Universal's inside, or data.
- The groups now run Universal → Powerful (+ one-click) → saved views → segments → control room. Universal moved above Powerful for REQ-817.

## Proof
| check | result |
|---|---|
| Headline = report no-filter figure (admin and accounts.ao) | `tests/test_phase_rc.py`: 4/4 pass (all 6 cards, each `totals` key equal; accounts.ao gets account_only reports) |
| Headlines leak scan, accounts.ao | no `p5`/`cash`/`counter` in the JSON; the Powerful landing cards' text has no such word either |
| Headlines only for openable reports | employee (no report permission) gets 403 |
| Card href = old route | `tools/lab/rc_hrefs.py`: admin, 64 hub cards + 10 Powerful cards, 0 mismatches (old route rules from the old ReportsV3, applied to the same hub API) |
| Q-142 weight | +3.72 KB gzip over all JS+CSS (Bookmark.jsx 2.2 KB, rc.css 1.6 KB gzip). Must ≤ 40, Plan ≤ 20 |
| Q-143 hub first render (390 px, 30 trials, alternating, both builds served locally on the same API) | phase-a2-ready p50 950 / p95 1053 ms; phase-rc p50 918 / p95 937 ms |
| Q-143 headlines endpoint (warm, 30 trials) | admin p50 6.1 / p95 6.7 ms; accounts.ao p50 6.0 / p95 6.3 ms (preview DB, not the volume DB) |
| Q-144 contrast (worst case: text on the lighter gradient stop) | headlines 8.1–12.5 : 1; small text (caption, sub, label, figure line) ≥ 6.15 : 1 |
| JRN-445 headlines blocked in the browser | names shown, 0 figures, no error, no spinner |
| JRN-446 | hover lift translateY(−6px); reduced motion: transition 0 s; focus ring solid 3 px |
| Phone 390 px | scrollWidth = innerWidth = 390 for owner and accounts.ao |
| Harness golden vs phase-a2-ready | 304 responses: 0 differences, 0 added fields |
| FIN golden | 396 responses: 0 differences, 0 added fields |
| CI build | CLEAN (first run caught an index key in the ribbon; fixed as one path) |
| Served == fresh | yes |
| Targeted suite (Powerful A1/A2 + R1 + RC + format gate) | 57 passed + 1 format fail (fixed), re-run with Classic report contract/P5-rendered/3I/3J: 24/24 |
| OpenAPI snapshot | rewritten for `/api/powerful/headlines` |

## Open point for root (not changed, it is Classic content)
- On the Classic hub, two existing Classic tile texts from `/api/reports/v3` contain "P5":
  - the Collections purpose "P5 mode / Account / Other by period, mode and bank";
  - the Day book caption "P5 mode in".
- accounts.ao saw these exact texts on the old buttons too.
- JRN-442 asks for no P5 word on any card, but changing Classic catalogue text or figures is outside "presentation only". It needs a decision.

## Screenshots (`/app/memory/qa/phaseRC/shots/`)
- **Owner (admin@kkt.in, Super Admin; the Owner login is env-only):**
  - `owner_desktop_hub_top.jpeg`, `owner_desktop_hub_full.jpeg`
  - `owner_desktop_powerful_fin.jpeg`, `owner_desktop_powerful_cus.jpeg`
  - `owner_phone_hub.jpeg`, `owner_phone_hub_swiped.jpeg`, `owner_phone_powerful.jpeg`
- **accounts.ao:**
  - `ao_desktop_hub_top.jpeg`, `ao_desktop_hub_full.jpeg`
  - `ao_desktop_powerful_fin.jpeg`, `ao_desktop_powerful_cus.jpeg`
  - `ao_phone_hub.jpeg`, `ao_phone_powerful.jpeg`
  - `ao_desktop_powerful_headlines_blocked.jpeg`

## Files
- `backend/routers/powerful.py`
- `backend/docs/openapi/v1.json`
- `backend/tests/test_phase_rc.py`
- `backend/tools/lab/rc_hrefs.py`
- `frontend/src/components/rc/Bookmark.jsx`
- `frontend/src/styles/rc.css`
- `frontend/src/pages/ReportsV3.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/public/review/reports-plan/app.js`

## End
