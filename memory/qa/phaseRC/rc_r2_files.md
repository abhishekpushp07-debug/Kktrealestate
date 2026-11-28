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
