# AP-UI7b proof (finishes AP-UI7). The final status per REQ / JRN is in ../apui7/report.md.

Every run is read-only, as the Owner on the Expo web build. Nothing is written to KKT preview data.

| File | What |
|---|---|
| `shots.py` | 20 screens, scrolled to the end (≤ 14 stops), 360/390/412 × Day/Night → screenshots + text boxes (cut flag) |
| `before/`, `after/` | 390 px Day + Night, top of every screen. Before = phase-apui7 code (the controls demo did not exist yet) |
| `cut_scan.json` | 13,902 texts, 438 stops, 0 cut |
| `contrast.py`, `contrast.txt/.json` | 13,008 samples, 0 under 4.5:1 |
| `tips.py`, `tips.json` | Long-press names (14 checks) + taps unchanged + ✓ morph live (filter Done, document Open) and mocked (demo) |
| `calm.py`, `calm.json`, `calm_*.jpg` | Reduce motion: nothing moves; without it, things move |
| `perf.py`, `perf_after.json` | Report open 10 runs (median 201.5 ms; 1.0.2 = 198.5 ms in ../apui7/perf_before.json) and frame meter 3 runs |
| `parity.py`, `parity.json` | App figures vs the website's own endpoints: 29 compared, 0 differ |
| `size.json` | Release bundle bytes, AP-UI6 vs now (android +13.2 KB, web +12.4 KB) |
| `clips/` (Day) | `name_tips`, `glass_checkbox_search`, `done_morph_filter`, `controls_demo_mocked` (tips.py) |
| `clips/` (Night) | `toast_stack_night`, `checkbox_night`, `menu_band_night` (clips2.py) |

The controls demo `/lab-ui` (`app/lab-ui.tsx`, `src/lab/LabUi.tsx`) is in development bundles only, like `/lab-write`.
Its successes are timers: no network.
