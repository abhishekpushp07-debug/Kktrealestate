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
