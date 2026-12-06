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

# RC-r1: owner changes (REQ-825…828), base phase-rc
The golden rules were read before and after this pocket. Preview only; live untouched.

## What changed
- **REQ-825 Elite photo:**
  - The procedural ribbon code is removed. Every card's inset panel now shows the Elite photo.
  - Cards use ONE shared derivative of `/brand/elite_gate.webp`: `/brand/elite_card.webp`, 720 × 425, 43,390 B. It is drawn as an SVG `<image>` with a different crop per card (1.7× scale, offset by the card's seed).
  - The photo is greyscale, tinted with the card's jewel colour (`mix-blend-mode: color`) under a bottom shade. A shared IntersectionObserver asks for it only when a card is near the screen, and the browser fetches it once.
  - The Universal hero uses the owner's gate close-up by its public URL (not copied into the app). It is an `<img loading="lazy" decoding="async" fetchPriority="low">` that fades in over the rose gradient, under a gold/rose wash. It is the largest panel.
- **REQ-828 (server-side, `/api/reports/v3`):** for a viewer without `reports.cash_vs_account.view`:
  - the Collections purpose becomes "Account / Other by period, mode and bank";
  - the Day book caption drops "P5 mode in" and becomes "210 days · this FY".
  - Users with P5 get today's text exactly; a test proves it.
  - The matching uses the raw catalogue words ("Cash / …", "cash in · …"), because the label layer shows Cash as "P5 mode".
- **REQ-826:** the hero text is now in normal flow, so a wrapped title grows the card. Its size is `clamp(28px, 2.2vw + 18px, 52px)`, with no line-clamp, no overflow clipping and no ellipsis.
- **REQ-827:**
  - The Universal hero and the 9 Universal cards are Rose & gold. The hero uses the deepest "royal" rose (#1a020c → #64132f, gold #e8c66e), a 2 px gold edge, a brighter inner gold line and the owner's photo.
  - Only `booking-register` is Amethyst & gold. The other nine Bookings cards stay Rose & gold.
- **Layout fixes:**
  - Card min-height is 330 px and the panel is 30 % of the height. No card text overlaps its photo (checked on every card, owner and accounts.ao, night and day, desktop and 390 px).
  - Group captions now use the theme's `--text-3`. They were 4.17 : 1 in night mode and are now 6.53 : 1 night and 5.78 : 1 day.

## Proof
| check | result |
|---|---|
| Weight (amended Q-142) | First render: code +4.9 KB gzip vs phase-a2-ready, plus the 43.4 KB derivative = **48.3 KB** (Must ≤ 80). Lazy after first render: the hero photo, 244,197 B JPEG (it started at about 1.4 s, after the cards and the derivative) |
| Contrast, card text (text sits on the gradient, never on the photo; same in night and day) | royal hero: headline 12.6, small ≥ 9.3; book (Universal cards): headline 11.1, small ≥ 8.1; uni (Booking register): headline 12.5, small ≥ 9.3; every other tone unchanged from phase-rc (small ≥ 6.15) |
| Contrast, group captions | night 6.53 : 1, day 5.78 : 1 |
| Universal title, 320 / 360 / 390 / 414 / 768 / 1024 / 1280 / 1920 px | Fully inside the card at all 8 widths: no horizontal overflow, clear of the photo, font 28 → 52 px (`universal_title_fit.json`) |
| Leak scan, accounts.ao | `/reports/v3`, `/universal/hub-figures`, `/powerful/headlines` and `/powerful/meta`: no P5, Cash or Counter (test). The rendered text of all 61 hub cards and 10 Powerful cards: none |
| P5 viewer keeps today's text | test passes |
| Card href = old route | owner 64 + 10 cards, accounts.ao 61 + 10 cards: 0 mismatches |
| Phone 390 px | no page-level sideways scroll (night and day, both users) |
| Harness golden vs phase-rc | 304 responses: 0 differences |
| FIN golden | 396 responses: 0 differences |
| CI build | CLEAN |
| Served == fresh | yes |
| Targeted suite (RC, Powerful A1/A2, R1, Classic report contract, P5 rendered, 3I, 3J, format gate) | 61/61 passed |

## Noted, not changed
- At exactly 768 px the app's top bar (notification bell and the actions group) is 62 px wider than the screen. Home has the same problem, so it is the app shell, not the cards.

## Screenshots (`/app/memory/qa/phaseRC/shots_r1/`)
- Owner (admin@kkt.in) and accounts.ao, in both `night` and `day`:
  - `{owner|ao}_{night|day}_desktop_hub_top.jpeg`
  - `…_desktop_hub_full.jpeg`
  - `…_desktop_bookings_row.jpeg`
  - `…_phone_hub.jpeg`
  - `…_desktop_powerful_fin.jpeg`
  - `…_desktop_powerful_cus.jpeg`
  - `…_phone_powerful.jpeg`
- Universal title: `owner_universal_title_{320,360,390,414,768,1024,1280,1920}.jpeg`

## Files
- `backend/routers/reports_v3.py`
- `backend/tests/test_phase_rc.py`
- `frontend/src/components/rc/Bookmark.jsx`
- `frontend/src/styles/rc.css`
- `frontend/src/pages/ReportsV3.jsx`
- `frontend/public/brand/elite_card.webp`
- `memory/qa/phaseRC/rc_report.md`

## End

# RC-r2: owner changes, second round (REQ-829/830), base phase-rc-r1
The golden rules were read before and after this pocket. Preview only; live untouched.

## What changed
- **REQ-829:** only the Universal hero keeps the Elite gate close-up (unchanged). Every other card shows a related photo.
  - There are 24 webp files under `frontend/public/brand/cards/<slug>.webp`, made from the generated set.
  - The card → slug map lives in ONE file, `frontend/src/components/rc/photos.js` (`PHOTO_OF`, plus a fallback per group). It uses root's mapping as given.
  - Universal group cards (rest picked by subject): company-summary → ledger, tower-complete → construction, dues-list → hourglass, method-analysis → bank.
  - The Whole-company book uses `aerial@wide` (the whole photo). Other cards use a gentle 1.18× crop shifted by the card's seed.
  - The hub "Powerful reports" entry uses ledger; the one-click Customer status uses family.
- **REQ-830 look:**
  - No greyscale. The photo is natural colour, gently muted (`saturate(0.85) brightness(0.9)`), under a 35 % jewel overlay (the card's `--g2`) and a soft fade into the card body.
  - Text stays on the gradient, below the photo panel (checked on every card).
- `/brand/elite_card.webp` and its code are removed.
- Loading: a shared IntersectionObserver with rootMargin `0 0 80px 0`, so only cards in or just below the viewport fetch their photo.

## Weight
| item | number |
|---|---|
| Each card photo | 6.0–20.7 KB (largest: aerial 20,654 B); 24 files, 282 KB in all, fetched only when near the viewport |
| First viewport, 1920 × 800 | 8 photos = **112.4 KB** (Must ≤ 150 ✓; Plan ≤ 100 ✗, by 12 KB: the 5 Universal cards plus the 3 cards just below the fold) |
| First viewport, 390 × 844 | 2 photos = 24.7 KB |
| Universal hero photo | 244 KB, lazy, after first render (unchanged) |
| Code | +6.5 KB gzip vs phase-a2-ready (≤ 20 ✓) |

## Proof
| check | result |
|---|---|
| Contrast, day and night | Card text is unchanged and sits on the jewel gradient, never on a photo: small text ≥ 6.15 : 1, headlines ≥ 8.1 : 1 on every tone. Group captions: night 6.53 : 1, day 5.78 : 1 |
| No text over a photo | owner and accounts.ao, night and day, desktop and 390: 0 cards |
| Card href = old route | owner 64 + 10, accounts.ao 61 + 10: 0 mismatches |
| Account-only leak scan | test (4 hub APIs) clean; rendered text on accounts.ao's 71 cards: no P5, Cash or Counter |
| Phone 390 px | no page-level sideways scroll |
| Harness golden vs phase-rc-r1 | 304 responses: 0 differences |
| FIN golden | 396 responses: 0 differences (order-only lists, tied sort keys) |
| CI build | CLEAN |
| Served == fresh | yes |
| Targeted suite | 61/61 |

## Screenshots (`/app/memory/qa/phaseRC/shots_r2/`)
- Owner (admin@kkt.in) and accounts.ao, in both `night` and `day`:
  - `{owner|ao}_{night|day}_desktop_hub_top.jpeg`
  - `…_desktop_hub_full.jpeg`
  - `…_desktop_customers.jpeg`, `…_desktop_finance.jpeg`, `…_desktop_bookings.jpeg`, `…_desktop_leads.jpeg`
  - `…_phone_hub.jpeg`
  - `…_desktop_powerful_fin.jpeg`, `…_desktop_powerful_cus.jpeg`
  - `…_phone_powerful.jpeg`

## Files
- `frontend/src/components/rc/photos.js`
- `frontend/src/components/rc/Bookmark.jsx`
- `frontend/src/styles/rc.css`
- `frontend/src/pages/ReportsV3.jsx`
- `frontend/src/pages/powerful/PowerfulReports.jsx`
- `frontend/public/brand/cards/agreement.webp`
- `memory/qa/phaseRC/rc_report.md`

## End
