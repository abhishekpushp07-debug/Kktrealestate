# Phase 3R: Royal finish for reports. Report

Scope: the Reports area only (REQ-552). The change is purely visual: no figure, API, permission or behaviour change.

## Commits
- `merge` wip/3r brought onto main as its own merge commit (royal.css + components/royal). There were no conflicts.
- `8277a8e` Wiring:
  - `r-royal r-royal-bg` and `ref={useRoyal()}` on the hub (`reports-hub`), ReportSheet and Universal (`universal-page`) roots;
  - `r-royal` on the mobile rail portal `u-wrap`;
  - `r-glass r-glass-dialog` on the Drill dialog.
  - useRoyal is now a callback ref, so it attaches even after a skeleton or error state.
  - Tabs that are not selected are TEAL tags (never grey). The selected tab is a solid glossy pill.
  - The dark one-click cards keep their gradient.
  - Print: KPI top-light gradient + hairline, page wash in `_hf`, five-colour hairline (`V.Rule5`) after each section H1, Excel header gradient fill + five-colour sheet tabs. All vector. Fonts still load lazily.
- `90f442e` Q-91 performance pass:
  - the colours run (a compositor hue turn) only on the selected or hovered tab and the primary tile;
  - rays move by transform, and tabs use `contain: paint`;
  - glass panels use a translucent fill over the still background, with a real blur only on the dialog (16 px) and a lighter one on the sticky stepper (6 px).
  - Evidence added.

## Evidence (`memory/qa/phase3r/visual/`)
- `hub_day.png`, `hub_night.png`, `universal_day.png`, `universal_night.png`.
- `reports_day.webm`, `reports_night.webm`.
- `book.pdf` + `book_page1..5.png` and `_bw.png` (black and white).
- `book_trimmed.pdf`: built on the trimmed copy with no TTF files.
- `trace_universal_day.json.gz`: Chrome trace.
- `metrics.json`: long tasks and contrast. `fps_ab.json`: Royal on/off, 1x and 4x CPU.
- `capture.py`, `fps_ab.py`, `fps_parts.py`, `fps_night.py`: the scripts.

## Q-91 performance (headless Chromium, software rendering, 1440×900)
Royal on, 1x / 4x CPU (Royal off = 60):

| Page | 1x | 4x CPU |
| --- | --- | --- |
| hub day | 60.1 | 60.1 |
| Universal day | 60.1 | 59.5 |
| hub night | 60.0 | 60.1 |
| Universal night | 55.7 | 53.2 |

- Long tasks over 50 ms while idle: 0 on every page.
- Bundle growth vs 3P `540a8ce`: JS +0.8 KB gz, CSS +1.3 KB gz. Budget: ≤5 KB and ≤12 KB.
- The first wiring measured Universal at 16.6 fps: every tab ran its border and 29 panels used a live blur. That is what the performance pass fixed.

## Q-92 contrast (WCAG ratio; translucent layers composited)
| Item | Day | Night |
| --- | --- | --- |
| Tab not selected | 7.0 | 9.88 |
| Tab selected | 15.97 | 7.67 |
| Segmented | 15.97 | 7.67 |
| KPI value | 7.5 | 11.42 |
| KPI label | 5.79 | 6.61 |
| Hub tile | 19.18 | 16.82 |
| One-click | 14.11 | 14.11 |

All are at least 4.5.

## Q-93 / gates
- R1 + fonts + format tests: 55 passed, 1 skipped.
- Tie-out on a copy of test_database: 0 failed. Old-model checks: 8/8.
- **Trimmed-copy start** (620 tracked files, 0 TTF, no `docs/`):
  - empty production DB: health 200, owner logs in, demo admin refused, the fonts warning shows;
  - copy of the preview data: first-launch lockdown is active, as designed.
  - The old probe's demo login therefore gets a 403. That is correct, not a failure.
  - The owner built the finance book on the trimmed copy: 11 pages, with ₹ printed (300 occurrences).
- **Build:** `yarn build` passes; the served bundle `main.2e09ddec.js` = build.
- **Deployment agent:** PASS.

## 3R-D / 3R-E: the royal look, Option B final (carved in, light ray, three-colour border)
Commits on main: `fd4f547` (screen boxes + PDF primitives + review page), `cefeac1` (every book page + Excel),
`29d1079` (contrast + gates), `cfc2bf2` (suite-regenerated QA files). The "Royal look" switch (REQ-642) is ON by default.

### Screen (REQ-639, 644–647, 649)
- Every box in the Reports area is carved in: `.u-card, .u-kpi, .u-hero, .e-card, .r3-card, .u-hubtile`.
- KPI tiles are carved-in cubes in their measure colour with white numerals: Agreement sapphire, Order teal,
  P5 mode emerald, Account amethyst, Due ruby, others navy.
- The light ray is a "/" band crossing the box corner to opposite corner. A 1.6 s slot ticker in `useRoyal` gives
  ≤ 2 on-screen boxes one pass at a time (measured max 2). It is not an animation loop.
- The border is four 2 px edge strips stepping through three complementary colours (8 s loop, about 6 steps a
  second, clockwise). The rounded corners hold the middle colour still.
- Tabs keep their five-colour border.
- Reduced motion: 0 box animations; the sheen and border stay still. Offscreen boxes and hidden pages pause.
- Sticky stepper: the live 6 px blur is gone. With every box animated it was redrawn on every frame (about −5 fps).
  It now uses a dense frosted fill (96 %) with a gloss.

### Q-91 with every box animated (`visual/boxes_fps.json`, headless, software rendering, 1440×900)
| Page | Day 1x | Day 4x CPU | Night 1x | Night 4x CPU |
| --- | --- | --- | --- | --- |
| Universal | 60.1 | 58.5 | 60.2 | 58.3 |
| Whole-company book on screen | 60.2 | 59.8 | 60.1 | 59.5 |

- First attempt, a masked ring sliding smoothly: 28 fps.
- Recordings: `visual/boxes_day.webm`, `visual/boxes_night.webm`.

### Print (REQ-634–638, 640, 643, 648)
- Every page has a luminous wash and one large carved-in frosted card.
- KPI cards are carved-in measure-colour cubes (base darkened 26 % so white numerals stay ≥ 4.6:1) with a still
  diagonal streak and a three-colour border.
- `RoyalTable`: rounded, glossy section-colour header band, soft zebra rows, carved edge, streak and three-colour
  ring. Text columns are left-aligned.
- Faceted diamond before every section title. Cover and dividers have a three-colour frame and a streak.
- All vector, with no file reads at import.
- Excel: section-colour gloss header band, zebra rows, colour-coded totals.

### Gates
- Figures identical: 0 differences between old and new text tokens across all 5 books (`royal_pdf/figures_old_vs_new.json`).
- R1, fonts, format and rupee tests: 57 passed, 1 skipped.
- Tie-out (`tieout_3re.log`): 0 failed.
- Old-model checks: 8/8 (`oldmodel_3re.log`).
- Q-96 extended checksum: identical to 3D2 (`q96_3re.json`).
- Greyscale stays readable (`royal_pdf/*_grey.png`).
- Trimmed copy (634 tracked files, 0 TTF, no `docs/`): the company book prints royal, 17 pages, 356 ₹, Ties to
  ledger ✓ (`royal_pdf/trimmed_company_p4.png`). Finance: 11 pages, 300 ₹.
- Full suite (`full_3re.log`): 15 failed and 5 errors in the full run. All of them except `test_f5` passed on rerun
  (`full_3re_rerun.log`: 19 passed). They clashed with my own logins, benches and builds running in parallel.
- `test_phase3f_engine::test_f5_project_statement_needs_project` is a known failure already present in the 3D2
  baseline. There are 0 new failures.
- `yarn build`: the served `main.37ca124a.js` matches the build.
- Deployment agent: WARN, no blockers (TTL indexes are on short-lived records only).
- `tools/r1_tieout` could not run in-process: its login gets no token. `tools/tieout.py` ran instead.

### Book size and build time (test_database, PDF)
| Book | Pages | Before | Royal | Per page | Build before → royal |
| --- | --- | --- | --- | --- | --- |
| company | 17 | 118 KB | 179 KB | 10.6 KB | 0.46 → 0.49 s |
| project | 106 | 556 KB | 1150 KB | 10.9 KB | 3.30 → 4.56 s |
| finance | 11 | 103 KB | 146 KB | 13.3 KB | 0.33 → 0.38 s |
| inventory | 9 | 93 KB | 123 KB | 13.7 KB | 0.30 → 0.33 s |
| customer | 92 | 505 KB | 1045 KB | 11.4 KB | 3.09 → 4.20 s |

There are 5 Universal presets in `engine.PRESETS`.

Nothing published.
