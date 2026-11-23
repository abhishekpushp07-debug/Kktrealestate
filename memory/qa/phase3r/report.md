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
