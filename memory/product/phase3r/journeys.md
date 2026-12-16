# Phase 3R: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. Visual only: every R1 journey (JRN-278…294) stays valid with the same figures.

- **JRN-315 Glossy light-ray tabs**
  - steps: Open Reports → Universal in Night Elite and in Calm Light at 1440 px and 390 px. Watch the tab rail and the section stepper for 15 s, then hover over and focus several tabs.
  - expected:
    - Every tab is glossy. The selected one is a solid pill, and the non-selected ones are teal tags, never grey.
    - A diagonal light ray crosses each tab corner to corner on hover and focus, and at staggered intervals of about 6–9 s, with no more than 3 sweeping at once.
    - The selected tab's ray is brighter.
- **JRN-316 Running five-colour border**
  - steps: Watch the tab borders on the Reports rail, the stepper, the toggles and the hub tiles.
  - expected:
    - Only the border carries a slowly moving blend of sapphire, teal, emerald, amethyst and ruby, with gold glints, at about 6–10 s per loop.
    - The selected tab's border is brighter.
    - The inside of the tab doesn't change colour.
- **JRN-317 Glass cards and panels**
  - steps: Open the Whole-project book on screen. Look at the KPI cards, section panels, action tiles, the stepper and a KPI drill dialog.
  - expected:
    - All of these are frosted glass over a rich gradient background: translucent, blurred, with an edge highlight and soft shadows.
    - KPI meaning stripes and accent tints are visible.
    - Numbers are crisp and readable.
- **JRN-318 PDF and Excel equivalent**
  - steps: Download the Whole-project PDF and the Finance Excel.
  - expected:
    - The PDF cards have a glossy gradient and a highlight, the section headers have a five-colour hairline, and the pages have a soft gradient wash.
    - Everything stays sharp, it's readable when printed in grey, and every figure is unchanged.
    - The build time and size are within budget.
- **JRN-319 Reduced motion, slow devices and speed**
  - steps: Turn on reduced motion and reload. Test with 4× CPU throttle, and on a browser without backdrop-filter.
  - expected:
    - Reduced motion shows a static sheen and a static border.
    - Throttled scrolling stays smooth and section loads stay ≤ 300 ms.
    - Without backdrop-filter, the solid translucent fallback looks clean.
- **JRN-320 Nothing else changed**
  - steps: Re-run the R1 checks, the tie-out and the screen smoke of non-report pages.
  - expected:
    - All R1 checks pass with identical figures. 41+ laws pass.
    - Non-report screens look exactly as before.
- **JRN-355 Royal PDF matches the owner's samples (human)**
  - superseded: [JRN-318 (only its "glossy gradient and a highlight … soft gradient wash" level; the figures-unchanged clause stays)]
  - steps:
    1. On the preview, download the Whole-company and Whole-project books and a Universal report PDF.
    2. Open them next to DOC-20260130-WA0153 (Report 5002) and DOC-20260130-WA0006 (Report 5001).
  - expected:
    - Every page has a luminous gradient background with large frosted rounded cards on soft shadows.
    - KPIs are inset "cut-in" cubes or hexagons in sapphire, teal, emerald, amethyst and ruby, with white numerals.
    - Breakdowns sit in recessed inner tiles, sections have diamond markers, and tables have glossy header bands.
    - The owner judges it "royal", equal to or better than his samples.
    - All figures are identical to the screen and the ledger ("Ties to ledger ✓").
- **JRN-356 Greyscale and trimmed copy**
  - steps:
    1. Print one royal PDF page in greyscale.
    2. Start the trimmed production copy (no docs/fonts files) and download a royal book.
  - expected:
    - Every figure and label is readable in greyscale.
    - The trimmed copy prints the royal book with ₹ and the same look.
- **JRN-357 Screen cubes**
  - steps: Open Reports → Universal and the Whole-company book on screen in both themes.
  - expected:
    - The KPI tiles are cut-in cubes or hexagons in their measure colours, with glass, the light ray and the five-colour tab border.
    - The figures are the same as the PDF.
- **JRN-358 Carved-in boxes with a corner-to-corner light ray and a three-colour running border (owner choice, 2026-11-24)**
  - steps: Open Reports → Universal, the Whole-company book and the Whole-project book on screen in both themes. Watch for 20 s. Download the same books as PDF.
  - expected:
    - On screen:
      - Every box (KPI cubes, hexagons, inner tiles, tower tiles, section cards) is carved in.
      - A light ray crosses each box from one corner to the diagonally opposite corner, over its full length and breadth, staggered.
      - Each box's border runs slowly through three colours that complement its own colour.
      - Tabs keep the five-colour border.
    - In the PDF: the same carved-in boxes, with a static diagonal gloss streak and a static three-colour border.
    - Every figure matches the screen and the ledger.
    - With reduced motion on, everything is static. Frame rate stays within Q-91.
