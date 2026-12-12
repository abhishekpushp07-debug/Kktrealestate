# Phase AP-UI3: 2-column grids, a multi-colour palette and the Universal tile (Expo, /app/mobile only)

- Phase version: phase-apui3
- Builder: the Expo specialist. UI only, the same hard rules as AP-UI2 (no API/logic/security change; real figures only; lightness rules; English only; the cover untouched).
- Owner feedback on AP-UI2 (12 Dec): "on the right path, 50/100, push for 80":
  - "why is everything vertically aligned, all the boxes; could be a 2×3 grid";
  - "where are the Universal books and other books to download? One grid can go just for downloading the books, name it Universal";
  - "make them thicker";
  - "only blue is used… use some more colours… it looks monotonous".
- Downloads themselves need a new owner-app server route (pocket OA-BK, then AP-DL). This pocket only adds the Universal tile and its screen shell. The Universal screen lists the books the app can download once OA-BK lands. Until then it shows the Universal Book report entry and an honest line, "Downloads arrive in the next update", with no fake buttons.

## Decisions
- **Home grid = 2 columns × 3 rows, taller ("thicker") cards, about 1.35× the AP-UI2 height:**
  1. Money: FIN-1, FIN-2, FIN-3;
  2. Cash: CASH-DAY (P5 only; hidden for non-P5, like today);
  3. Sales: SAL-1, CUS-1;
  4. Stock: INV-1, PRJ-1;
  5. Books: UNI-BOOK, HISTORY;
  6. Universal: the downloads hub.
  - A person who can open fewer reports sees only the tiles with something inside. The grid stays 2 columns, and the last tile spans the full width if the count is odd.
- **Report screens** (FIN-1 is already 2-column; make every report consistent):
  - the headline figure becomes a full-width, taller hero tile in the section accent;
  - the "Matches website" toast becomes a small pill near the header that never covers a figure;
  - all other figure tiles go into a 2-column grid;
  - lists/tables stay full width;
  - long figures use the existing short form plus long-press for the full value;
  - at 320 px with Large text, a tile that still can't fit falls back to full width (never cut off).
- **Folder sheets and the "All reports" sheet:** report cards in a 2-column grid instead of a vertical list.
- **Colour (one accent family per tile, carried into its sheet and reports):**
  - Money: emerald→teal;
  - Cash: amber→orange;
  - Sales: coral→pink;
  - Stock: violet→indigo;
  - Books: sky→cyan;
  - Universal: gold→peach.
  - The accent shows on the icon bubble, the ring/bars, the tile's top-edge glow, the segmented pill and the primary button on that report.
  - Background light: a soft multi-blob pastel mesh (lavender, pink, mint, peach) instead of the single blue wash.
  - Background dark: navy with slow aurora blobs (teal, magenta, violet).
  - The bottom bar's active pill takes the current section's accent.
  - Every figure keeps contrast ≥ 4.5:1 on its pane; accents are used for decoration and labels, never for the figure text itself unless they pass contrast.
- **Orbs:** each orb ring uses its own accent (Collected emerald, Sold violet, Overdue coral, Bookings sky).

## Requirements
- REQ-1452 [state] While unlocked, Home shall show the section tiles in 2 columns.
- REQ-1453 [unwanted] If the number of visible tiles is odd, then the last tile shall span the full width.
- REQ-1454 [state] While unlocked, Home shall show a Universal tile that opens the Universal screen.
- REQ-1455 [state] While downloads are not available from the server, the Universal screen shall show the Universal Book report entry and "Downloads arrive in the next update", with no download buttons.
- REQ-1456 [state] While a report is open, its non-headline figure tiles shall show in 2 columns.
- REQ-1457 [unwanted] If a figure tile cannot fit in half width, then it shall take the full width.
- REQ-1458 [always] Each section shall use its own accent colour on its tile, sheet and reports.
- REQ-1459 [state] While Cash-day is not allowed for the person, Home shall not show the Cash tile.

## Quality
```
Q-1437  Tag: Look.Variety
        Scale: distinct accent families visible on Home (light + dark)
        Meter: screenshots
        Must: 6
        Plan: 6, harmonious, matching the reference softness
Q-1438  Tag: Look.Readability
        Scale: contrast of every figure/label on its pane, both themes
        Meter: theme tokens + screenshots
        Must: 4.5:1
        Plan: 7:1
Q-1439  Tag: Size.Bundle
        Scale: JS bundle growth vs pre-AP-UI2
        Meter: expo export
        Must: ≤ 15 %
        Plan: ≤ 9 %
Q-1440  Tag: Trust.Figures
        Scale: differences vs API, Home + 10 reports
        Meter: the AP2 tie-out script
        Must: 0
        Plan: 0
Q-1441  Tag: Device.Narrow
        Scale: cut-off/overlap at 320/360/412 px × 3 text sizes
        Meter: screenshots
        Must: 0
        Plan: 0
```
