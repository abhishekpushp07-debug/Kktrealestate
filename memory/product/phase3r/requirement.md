# Phase 3R: Royal finish for reports. Glass, glossy light-ray tabs, and running five-colour borders

Version: phase-3R (2026-11-23). It runs after 3A and before the publish.

Owner, 2026-11-23, after seeing R1:
> "not elegant enough … segmentation, boxes and infographics are good, but not enough … tabs should have a lightning feature going diagonally … a ray that crosses the whole tab, touching length and breadth … glossy. The border should have a running colour movement, a mixture of five colours, only the border of the tabs. The glass effect is not there; my reports had glass effects. Not perfect, not royal."

His sample reports (e.g. DOC-20260130-WA0153.pdf, Company Inventory Analytics) use:
- frosted translucent glass panels over soft gradient backgrounds, with diffused top/side edge highlights;
- large rounded cards with soft atmospheric shadows;
- KPI cards each with their own accent colour: blue #42A5F5 (Agreement), teal #26C6DA (Order), green #66BB6A (P5), purple #9575CD (Account) and red #EF5350 (Due);
- a small diamond section marker.

Standing rule: this is visual only. No figure, API, permission or behaviour changes. Fast and light.

## Functional requirements

### 3R-A Glossy light-ray tabs
- REQ-545 [always] Every tab and pill on the report screens shall carry a glossy finish: a soft top-edge highlight and an inner sheen gradient. This covers the Reports tab rail, the Universal section stepper, segmented toggles (This view / Compared, money scale), filter chips and hub tiles.
  - The selected tab is a solid glossy pill.
  - Non-selected tabs stay teal tags (the owner's earlier rule). They get the same gloss, never grey.
- REQ-546 [always] A narrow bright light ray shall sweep diagonally (about 115°) across each tab from one corner to the opposite corner, touching its full length and breadth.
  - It runs on hover / focus and once when the tab rail first appears, then gently at intervals of about 6–9 s.
  - The intervals are staggered so tabs never flash all at once, with at most 3 sweeps visible at the same time.
  - The selected tab's ray is brighter.
- REQ-547 [always] The BORDER of every tab (only the border) shall show a running five-colour gradient that moves continuously around the tab. The colours are sapphire blue, teal, emerald, amethyst and ruby, matching the owner's sample, with champagne-gold glints.
  - It runs at about 6–10 s per loop: slow and royal, never flashy.
  - The selected tab's border is brighter and thicker; non-selected borders are softer.

### 3R-B Glass
- REQ-548 [always] KPI cards, section panels, the action tiles, the hub tiles, the KPI drill dialog and the sticky stepper shall be frosted glass:
  - translucent fill with background blur and saturation;
  - a 1 px light inner edge with a top highlight;
  - layered soft shadows;
  - large radii.
  They sit over a rich background, so the glass reads:
  - Night Elite: a midnight-navy to deep-teal gradient with faint aurora glows and a very faint faceted-diamond pattern;
  - Calm Light: ivory to champagne with soft colour glows.
- REQ-549 [always] Each KPI card keeps its meaning stripe and colour (red attention, emerald good, gold value, teal neutral). Inside the glass it adds the sample's per-measure accent tint. Numbers stay large, tabular and AA-readable on the glass.
- REQ-550 [always] The PDF and Excel books shall get the print equivalent. A PDF can't blur, so it uses vector gradients:
  - glossy card fills (a top-light gradient with a hairline highlight);
  - a subtle gradient page wash;
  - a five-colour hairline border on the section-tab headers.
  They stay vector-only and readable when printed in black and white. Size and build-time budgets hold.
  - **Superseded in part by 3R-D below.** The owner judged this level "average or below average … no royalty" (2026-11-23 night). The print equivalent must now match his sample designs.

### 3R-D Royal PDF books that match the owner's samples (owner feedback, 2026-11-23 night)
Owner: "I don't see any difference in the downloaded pdf. It is still average or below average. No royalty. No glassy looks, cubes cut inwards like my designs or better."

Orchestrator findings:
- The 3R work was still on branch `wip/3r`, so the preview served the old PDFs. This is why he saw no change at all.
- The planned print equivalent (gradient wash + hairline) was far too subtle for his bar.
- His sample reports (e.g. DOC-20260130-WA0153 "Report 5002", DOC-20260130-WA0006 "Report 5001", DOC-20260129-WA0410 "Report #2006") are HTML pages printed by Chrome (Producer "Skia/PDF"). Their soft shadows are embedded as small raster images; everything else is vector.

Look to reproduce, or better:
- luminous gradient page backgrounds;
- large rounded frosted cards that float on soft diffused shadows, with no hard borders;
- KPI tiles as faceted "cut-in" cubes or hexagons. They are recessed, with a light top-left edge and a dark bottom-right edge (an inset bevel). Each tile is in its measure colour with white numerals:
  - Agreement: sapphire blue;
  - Order: teal;
  - P5 mode: emerald;
  - Account: amethyst;
  - Due: ruby.
- inner breakdown tiles, also recessed, listing the tower-wise / project-wise lines;
- a 💎 / diamond section marker;
- big bold numerals in ₹ Cr / ₹ L.

Requirements:
- REQ-634 [always] Every Universal and report-book PDF shall use the royal print style above on every page: the cover, the KPI pages, the section pages and the table pages.
- REQ-635 [always] KPI figures in the PDF shall be drawn as inset-bevelled "cut-in" cubes or hexagons in their measure colour, with white numerals and a soft real shadow. The shadow is a pre-blurred raster, as in the owner's samples, and the rest stays vector.
- REQ-636 [always] Section panels in the PDF shall be large rounded frosted cards on a luminous gradient page, with soft shadows and no hard borders. Each has a diamond marker before its title.
- REQ-637 [always] Breakdown lists inside a KPI tile (e.g. "Tower A: 38") shall sit in a recessed inner tile, as in Report 5001.
- REQ-638 [always] Tables in the PDF shall have a glossy header band in the section colour, soft zebra rows, rounded outer corners and right-aligned tabular numerals.
- REQ-639 [always] On screen, report KPI tiles shall use the same cut-in cube / hexagon language as the PDF, with glass, the light ray and the five-colour border as in 3R-A/B.
- REQ-640 [unwanted] If a PDF is printed in greyscale, then every figure and label shall stay readable at ≥ 4.5:1 (no colour-only meaning).
- REQ-641 [event] When the first royal page pair is ready, the system shall go before the owner for approval before all books are restyled. The pair is the company summary KPI page and one section page with tables, shown as PNG next to his sample.
- REQ-642 [always] The royal look shall be visible on the preview as soon as each pocket passes its checks, so the owner can judge it. It is merged to main behind a "Royal look" switch, ON by default. Publishing still waits for "Publish now" (interpreted).
- REQ-643 [always] Royal PDF generation shall not read any file at import time. Fonts come from the lazy path (assets/fonts + the embedded fallback). Shadow rasters are generated in code or embedded, so a trimmed production copy still prints royal PDFs.

### 3R-E Owner's choice, 2026-11-24
Owner: "Option b but with the lightning effect where light is touching length to breadth, diagonally going from this end to that diagonal and, obviously, diagonally opposite corners, and border movement: mixture of three colours complementing the colours. All the boxes."
- Option B, **carved in** (pressed into the page), is chosen for every cube, hexagon and box.
- The background behind the hexagons was not answered. It stays frosted white on a cool wash, as shown (interpreted).
- REQ-644 [always] Every box shall use the carved-in style on screen and in the PDF: KPI cubes, hexagons, inner breakdown tiles, tower tiles and section cards. The carved-in style is a dark top-left inner edge, a light bottom-right inner edge and a thin white lip.
- REQ-645 [always] On screen, every box shall carry a diagonal light ray that sweeps from one corner to the diagonally opposite corner and touches the box's full length and breadth. The sweeps are staggered so that no more than 3 boxes sweep at once (interpreted, for calm and speed).
- REQ-646 [always] On screen, every box's border shall carry a slowly running gradient of three colours that complement that box's own colour. For example, a ruby box gets ruby, rose-gold and champagne; a sapphire box gets sapphire, ice-blue and silver. The loop runs at about 6–10 s.
- REQ-647 [always] The report tabs shall keep their approved five-colour running border (REQ-547), and boxes shall use the three-colour border (interpreted).
- REQ-648 [always] In the PDF, every box shall show the static equivalent: a glossy diagonal light streak from corner to opposite corner, and a three-colour complementary gradient border.
- REQ-649 [state] While reduced motion is on, the screen shall show the light ray as a static sheen and the border as a static three-colour gradient.
- REQ-650 [always] Animated boxes shall pause when off screen or when the page is hidden, and Q-91 frame-rate limits still hold with every box animated.

### 3R-C Fast, light, accessible
- REQ-551 [always] All effects are CSS-only: transforms, opacity, background-position, @property angles. There is no JS animation loop and no new library, and nothing in the effects causes layout shift.
  - Animations pause when offscreen (content-visibility / IntersectionObserver) or when the page is hidden.
  - `prefers-reduced-motion` shows a static sheen and a static five-colour border.
  - Devices without backdrop-filter fall back to solid translucent fills.
- REQ-552 [always] Apply this to the Reports area first: the hub, Universal builder, the 4 reports, the 5 books, the KPI drill dialog, and existing report tabs. Build it as shared, reusable components/classes (GlassCard, GlossTab, RunBorder) so the rest of the app can adopt them later without rework. Don't restyle non-report screens in this phase.

## Quality requirements
```
Q-91  Tag: Royal.Perf
      Scale: added main-thread time and frame drops while tabs animate (Chrome trace, desktop and 4x CPU-throttled mobile); section p95 server time
      Must: no long tasks > 50 ms from effects; ≥ 55 fps on desktop, ≥ 45 fps throttled; section ≤ 300 ms (unchanged); JS bundle growth ≤ 5 KB gz, CSS ≤ 12 KB gz
Q-92  Tag: Royal.Contrast
      Scale: WCAG contrast of every text on glass/gloss surfaces in both themes
      Must: ≥ 4.5:1 body, ≥ 3:1 large numerals and icons
Q-93  Tag: Royal.NoRegression
      Scale: failing R1 checks (iterations 26–32), tie-out laws and figure differences
      Must: 0
```
