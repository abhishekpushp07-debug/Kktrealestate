# Phase AP-RC: report result cards, clearly segmented and never squeezed (Expo, /app/mobile)

- Version: phase-aprc. Builder: e1_expo_frontend_dev. It rides in the same app build as AP-UL (versionCode 3).
- Owner (2026-12-20, after the showcase): "the screens are good. After applying a report, the cards that come up must show their details properly segmented and clear. Don't force the content to be compacted."
- Scope: every report screen's RESULT cards. These are the per-row / per-level cards below the totals (company/project/tower/flat/customer rows, list rows of FIN-1..3, INV-1, PRJ-1, CUS-1, SAL-1, UNI-BOOK, CASH-DAY, HISTORY and the other catalog reports), plus the totals tiles where a label or figure is squeezed.

## Rules for a result card
- **Header:** the row's name (project / tower / flat / customer / booking number) in bold. It may wrap to 2 lines and is never cut. A status chip goes on its own line if it doesn't fit.
- **Segments:** group the fields into small titled sections that follow the report's own meaning, e.g. "Deal" (Total deal, Agreement, P5 mode) · "Billing" (Bills raised, Not yet billed) · "Received" (Received, Flat received, Other charges) · "Due" (Balance due, Overdue days). Use each report's existing field groups. No new figure, and no figure left out.
  - Between segments: a hairline divider + a small caption.
  - Inside a segment: one field per line, the label on the left, the value right-aligned in tabular figures. On a 360 px phone, if label + value don't fit on one line, put the value under the label. Never shrink or cut.
- **No forced compaction:**
  - No `adjustsFontSizeToFit` / auto-shrink on figures.
  - No ellipsis on a figure or a person's name.
  - No numberOfLines cut on values.
  - Body text ≥ 14 sp, figures ≥ 16 sp.
  - The card grows in height instead.
  - Spacing: ≥ 12 dp between segments and ≥ 6 dp between lines.
- The tap targets and drill-down stay the same. The figures, order, sorting, filters, P5 gating and "matches website" stay exactly the same.
- Totals tiles: a long label (e.g. "Other charges received") may wrap to 2 lines; the figure is never cut. If two tiles side by side can't hold a figure at 360 px, that tile takes the full width.
- Look: the Liquid Satin Glass cards as they are. Segments read as sections inside one glass card, not as many small cards.
- Light and Dark, 360/390/412 px, the large text setting (Settings → text size Large) too.

## Functional requirements
- REQ-1821 [always] A report result card shall show its fields grouped in titled segments that follow the report's field groups.
- REQ-1822 [always] A result card shall show every figure in full, with no shrinking and no ellipsis.
- REQ-1823 [unwanted] If a label and its figure don't fit on one line, then the card shall put the figure on the next line.
- REQ-1824 [always] A result card shall show the same figures, in the same order of rows, as before this pocket.

## Quality requirements
```
Q-1713  Tag: Cards.NoSqueeze
        Scale: result cards with a cut, ellipsised or auto-shrunk figure/name, across all catalog reports at 360/390/412 px × Light/Dark × Normal/Large text
        Meter: screenshot + DOM/layout scan on the Expo web preview
        Must: 0
        Plan: 0
Q-1714  Tag: Cards.Twins
        Scale: figures that differ from the website / from the pre-pocket app
        Meter: the existing twin checks (apq twins) re-run
        Must: 0
        Plan: 0
```
