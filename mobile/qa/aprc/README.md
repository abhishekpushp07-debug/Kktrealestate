# AP-RC: report result cards, clearly segmented and never squeezed (report)

Read-only on KKT preview 12.2.3, Owner phone (`kit.py link owner`, revoked at the end). It rides in the same build as
AP-UL (1.0.2 / versionCode 3).

## Built (`src/report-view.tsx`, the only file changed)
- **Result card (`Row`, every catalog report at every level, also the nested sub-rows and folded head lists):**
  - **Header:** the name in bold (17 sp / 800). It wraps freely and is never cut. The chevron stays.
  - The row's words (phone, email, status…) are on their own wrapping line at 14 sp, so a status never squeezes the name.
  - **Segments** (`segmentsOf`), in this order: **Deal · Billing · Received · Due · Counts · Progress · Other**.
    - Each segment has a 14 sp caption. A hairline divider sits between segments, with 12 dp above each segment and 6 dp between lines.
    - The figures are grouped by each field's own key, because the reports share field names. For example:
      - FIN-1: Deal = deal, p5, account; Billing = billed, notbilled; Received = received, flat/other received, loan; Due = waived, due, advance, net; Counts = n.
      - Keys ending `_due`/`_dues` go to Due; keys ending `_received` go to Received; `…billed_pct` goes to Billing.
      - A key no rule knows goes to "Other", so no figure is left out. Inside a segment, the server's order is kept.
  - **One field per line:**
    - The label is on the left (14 sp, may wrap). The value is right-aligned, 16 sp / 700, tabular figures, always the full server text.
    - If they don't fit side by side, the value drops to the next line, still right-aligned (flex-wrap + margin-left auto).
    - The value has no `numberOfLines`, no auto-shrink (`Fit` is no longer used in cards) and no short form. The card grows taller instead.
  - The tap and drill-down, the testIDs (`<row>-<key>` on every figure), row order, filters and P5 gating are unchanged. The figures come from the same `figuresOf`.
- **Totals tiles:**
  - Labels wrap freely (no 2-line clamp) at 14 sp; the sub-line is 14 sp too.
  - The short form is off.
  - A tile is half width only if its full figure fits at full size. The width is estimated with narrow commas. Otherwise the tile takes the full width (JRN-1195).
  - At 360 px most big rupee figures take the full width. At 390/412, "₹37,95,43,691"-size figures fit two to a row.

## Scans (`scan.py`, `compare.py` → `summary.json`; web preview, all catalog reports × all their levels)
- **Q-1713 Cards.NoSqueeze, findings = 0 in every combo.**
  - Each view is scanned while scrolling 4–8 screens. A finding is:
    - any text in a card or tile that is cut (scrollWidth > clientWidth);
    - an ellipsis or line-clamp;
    - a figure < 16 px, or card text < 14 px;
    - text past its card, or a page wider than the screen.

| combo (width · theme · text size) | views | cards scanned | findings |
|---|---|---|---|
| 360 · Light · Normal | 42 (all reports × levels) | 469 | **0** |
| 360 · Dark · Large | 42 | 422 | **0** |
| 390 · Light · Normal | 42 | 444 | **0** |
| 390 · Dark · Large | 42 | 421 | **0** |
| 412 · Light · Large | 42 | 421 | **0** |
| 412 · Dark · Normal | 42 | 437 | **0** |
| the other 6 combos (360 D N, 360 L L, 390 D N, 390 L L, 412 L N, 412 D L) | 5 (FIN-1 all levels) | 26 each | **0** |

- **Q-1714 Cards.Twins: differences = 0.**
  - **How it was checked:** before (the pre-pocket code: `git show HEAD:src/report-view.tsx`, the same capture) against after, both at 390 Light Normal.
  - **Compared:** 42 views, 434 cards, **2,140 figures** and **457 tile figures**: titles in the same row order, and every figure's full text.
  - **Result:** **0 differences.** "✓ Matches website" shows on **42 / 42** views.
  - **HISTORY is the exception:** it is the live activity log. Its newest 30 rows are the scans' own "viewed owner app link" events, so the two pages hold different events and can't be paired. Its 52 differing rows are counted apart, not as diffs. Its cards use the same code path as every other report.
- **JRN-1191 / 1193 / 1195 screenshots:** `after_<w>_<theme>_<size>_fin-1_tower.jpg` (first tower card, segmented) for all 12 combos.
- **JRN-1192:** `after_<w>_<theme>_<size>_<report>_<deepest level>.jpg` for every report, in the 6 full combos.
- **Before / after examples:**
  - `before_390_light_normal_fin-1_tower.jpg` (the totals area, old 2-column cards below);
  - `after_360_light_normal_fin-1_tower.jpg`;
  - `after_360_dark_large_cus-1_customer.jpg` (a long customer line and a nested booking card).
