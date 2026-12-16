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
