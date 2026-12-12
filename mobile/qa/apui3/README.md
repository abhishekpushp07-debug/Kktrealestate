# AP-UI3 build report: 2-column grids, a multi-colour palette and the Universal tile

## How this was checked
- **Where:** the Expo web preview (Chromium, 390 px unless a file name says otherwise), on the KKT preview company as the P5 Owner.
- **Test device:** a web test link was made for the check and unlinked at the end.
- **Restore point:** `/root/apui2_backup/mobile_apui2_final.tgz` (the code before AP-UI3).

## What was built (requirement → implementation → proof)

| Req | What | Proof |
|---|---|---|
| REQ-1452 | **Home grid:** a 2×3 grid of taller tiles, 232 px (AP-UI2 was 172, so ×1.35): Money (FIN-1/2/3), Cash (CASH-DAY), Sales, Stock, Books, Universal. Each tile has an accent bubble, a count badge, its report count in the accent ink, the headline figure, and a top-edge glow. | home_light_top/bottom, home_dark_top/bottom |
| REQ-1453 / 1459 | **Hidden tiles:** a tile shows only if the catalog gives it something. An odd last tile spans the full width. | home_nonp5_simulated_top/bottom |
| REQ-1454 / 1455 | **Universal screen:** a new `/universal` route with a glass header "Universal". It has the Universal Book entry (opens the existing UNI-BOOK report) and the line "Downloads arrive in the next update", with **no download buttons**. `downloads: Download[]` is the slot for the AP-DL list (empty today). | universal_light, universal_dark |
| Sheets | **Folder sheets:** report cards in 2 columns, each with the section's top glow and code pill. **All reports:** the orb sheet is a Cover Flow of **2-card columns** (2 rows), with one segment per column. | folder_*_light/dark, orb_sheet_light/dark |
| REQ-1456 / 1457 | **Report tiles:** the headline figure (the one its Home card shows) is a full-width hero tile, 132 px, in the accent tint. The other figures sit 2 per row. A figure that cannot fit half width, even at its smallest step or in its short form, takes the full width. At 320 px with Large text every FIN-1 and INV-1 figure fits half width using the short form (with long-press for the full figure). | report_fin-1/inv-1/sal-1_light/dark, report_fin-1_320_large, report_inv-1_320_large |
| Toast fix | **Website check:** "✓ Matches website" is now a small pill under the as-of line. It is no longer a toast, so it never covers a figure. | report_fin-1_light |
| REQ-1458 | **Section accents** show on the tile bubble, rings/bars (FIN-3 waves), the top-edge glow, the segmented pill, the primary "Show more" button, the bottom-bar active pill and its label, and the card code pills. | all report and Home shots |
| Orbs | **Orb rings:** each ring has its own accent: Collected emerald, Sold violet, Overdue coral, Bookings sky. | home_* |
| Background | **Light:** a pastel mesh with 4 radial blobs (lavender, pink, mint, peach). **Dark:** navy with teal, magenta and violet aurora blobs. The blobs drift slowly in one 18 s loop on the UI thread and stay still under reduced motion. The background is SVG radial gradients, not blur. | home_light_*, home_dark_* |

**Accent colours:**
- Money: emerald→teal;
- Cash: amber→orange;
- Sales: coral→pink;
- Stock: violet→indigo (#7C3AED→#4F46E5, deepened so white text passes on the fill);
- Books: sky→cyan;
- Universal: gold→peach.

That makes **6 distinct accent families on Home** in both themes (Q-1437).

## Non-P5 person
- **Why it is simulated:** the KKT preview data has only one owner app login that I know (the P5 Owner); no other person's PIN is available to me.
- **How:** `home_nonp5_simulated_*` was made by changing the **catalog answer in the test browser** so it no longer lists CASH-DAY. No app code was changed for this.
- **Result:** no Cash tile; 5 tiles in 2 columns with Universal spanning the full width (measured widths 173/173/173/173/358).
- **Still to do:** a real non-P5 login should be checked once one exists.

## Figures tie-out (Q-1440): **0 differences**
- **Home:**
  - 10 of 10 folder card figures equal the API.
  - The 6 tile headline figures (Money, Cash, Sales, Stock, Books, Universal) equal the API.
  - There were exactly 10 headline calls, unchanged.

**The 10 reports:**

| Report | Tiles | Diffs | Row figures | Diffs |
|---|---|---|---|---|
| FIN-1 | 17 | 0 | 0 | 0 |
| FIN-2 | 11 | 0 | 0 | 0 |
| FIN-3 | 10 | 0 | 0 | 0 |
| CASH-DAY | 11 | 0 | 0 | 0 |
| SAL-1 | 12 | 0 | 10 | 0 |
| CUS-1 | 15 | 0 | 22 | 0 |
| INV-1 | 8 | 0 | 0 | 0 |
| PRJ-1 | 11 | 0 | 0 | 0 |
| UNI-BOOK | 12 | 0 | 0 | 0 |
| HISTORY | 0 | 0 | 5 | 0 |

## Bundle size (Q-1439)
- **Method:** `expo export --platform android --no-bytecode`.
- **Before (pre-AP-UI2):** 2,776,701 B.
- **After (AP-UI3):** 2,971,531 B (707,496 B gzip).
- **Growth:** **+7.02 %**. The plan is ≤ 9 % and the must is ≤ 15 %.
- **New libraries:** none.

## Contrast (Q-1438)

**Figures**, measured in the browser: the text against its composited pane, taking the worse of a white or black base.

| Screen | Light | Dark |
|---|---|---|
| Home tiles and orbs | 10.73 : 1 | 15.79 : 1 |
| Folder sheets | 10.73 : 1 | 15.79 : 1 |
| FIN-1, INV-1, SAL-1, FIN-3 (tiles, hero, rows) | 16.78 : 1 | 15.04 : 1 (SAL-1 rows) |

**Accent text**, from the theme tokens. Panes are composited over the brightest or darkest mesh blob, taking the worst case.

| Accent | Label ink, light | Label ink, dark | Code pill, light | Code pill, dark | Button/badge text on fill (both ends) |
|---|---|---|---|---|---|
| Money | 5.16 | 10.64 | 4.76 | 8.83 | #111827: 6.99 / 7.13 |
| Cash | 6.87 (#9A3412; the first try, #B45309, gave 4.72 and a 4.48 pill, so it was darkened) | 11.25 | 6.52 | 9.16 | 8.26 / 6.33 |
| Sales | 5.68 | 8.95 | 5.23 | 7.55 | 6.59 / 5.03 |
| Stock | 8.45 | 8.79 | 7.45 | 7.79 | white: 5.7 / 6.3 (on the deepened violet→indigo) |
| Books | 5.58 | 9.73 | 5.10 | 8.11 | 6.40 / 7.31 |
| Universal | 6.67 | 13.03 | 6.43 | 10.34 | 9.25 / 10.52 |

- **Result:** every figure and label is ≥ 4.5 : 1. Figures are ≥ 7 : 1 everywhere.
- **Accent fills:** they never carry figure text.

## Narrow screens (Q-1441)
- **What was checked:** 320, 360 and 412 px × Small, Normal and Large text, on Home, FIN-1 and INV-1.
- **Result:** an automated bounds and overflow check of every figure, tile value, orb and the company name found **0** cut-offs.
- **Fixed:** the tile labels now wrap to 2 lines instead of an ellipsis.
- **Screenshots:** home_320_large, report_fin-1_320_large, report_inv-1_320_large.

## English only
`grep -rnP "[\x{0900}-\x{097F}]" app src app.json README.md qa` (in /app/mobile) finds nothing.

## Behaviour unchanged
- **API and catalog:** API paths, the caching (10 headline calls), the 429/403/409/401/offline handling, the catalog gating (CASH-DAY still only when the server lists it), and the figures are unchanged.
- **Security:** PIN, lock, panic and unlink are unchanged.
- **The cover:** not touched.
- **The website check:** it is the same `matches_website` value, now shown as a pill.

## Couldn't verify
- **A real non-P5 person:** none is available. The layout was shown by changing the catalog answer in the test browser (see above).
- **Android only:**
  - real blur on the bar and sheets;
  - the drift and smoothness of the 4 SVG mesh blobs on a real phone (60 fps);
  - FLAG_SECURE and the recents shield (unchanged);
  - the sheet morph origin under the translucent status bar.
- **Touch:** the 2-row Cover Flow swipe on a touch screen (web uses wheel/drag).
- **Downloads:** they need the OA-BK server route. The Universal screen shows only the honest line until AP-DL fills `downloads`.
