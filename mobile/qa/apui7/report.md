# AP-UI7 report (1.0.3 / versionCode 4)

UI only. No API call, figure, order, rule, timing, P5 gating, hold-to-confirm or PIN change. No new package
(package.json, yarn.lock, app.config.js unchanged). Package `in.bharat.hindu` unchanged.

## Evidence
- Screens before/after, 390 px, Day + Night: `before/{light,dark}/`, `after/{light,dark}/` (14 screens each). Made by `shots.py`.
- Cut text: `shots.py` records every visible text and marks it cut if it is clamped/ellipsised and actually overflows.
  360/390/412 × Day/Night × 14 screens = 2,508 texts, **0 cut**. Before the fix, only Home "Prepare a book" was cut.
- Contrast: `contrast.py` → `contrast.txt`: 2,384 text samples, **0 under 4.5:1**.
- Frame meter (`perf.py`, 3 runs each): Home scroll 0.0 % dropped in all 3 runs (336 frames, median 16.7 ms); long report
  scroll (FIN-1 by customer) 0.0 % dropped in all 3 runs. → `perf_after.json`, `perf_before.json`.
- Report open time, 10 runs: 1.0.2 median 198.5 ms → 1.0.3 median 191 ms (**−3.8 %**). Before I switched the
  per-figure entering animation to one shared value, the median was 217.5 ms (+9.6 %).
- Size: source change +5.4 KB net, no new assets → **+5.4 KB** (limit 150 KB).
- Clips (`clips/`, 390 px): `headline_ribbons` (Night), `skeleton_figures` (Night), `toast_stack` (Night, offline toast),
  `day_pill_press` (Day; I pressed and then released off the button, so nothing ran). Made by `clips.py`.
- Showcase: new section "New in 1.0.3 (AP-UI7)" at /showcase/ (4 clips + 14 Day/Night pairs). The earlier sections
  are still there. Not committed.

## REQ
| REQ | Result | Evidence / note |
|---|---|---|
| 1839 silk headline card | pass | `after/*/05_report_fin1.jpg`, clip headline_ribbons. Thin figure on the right, silk ribbons and one sweep (svg + gradient) |
| 1840 skeleton + breathing dots | report: pass; link screen: kept as before | Report: glass rows with a shimmer and three dots (clip skeleton_figures). The link screen already uses breathing dots while busy (the Button busy state); I did not add skeleton rows there |
| 1841 fade-rise once, no counting | pass | The count-up was removed. The totals block fades and rises once (280 ms) |
| 1842 glass toasts | pass | Same text and timing, stack of up to 3. Identical texts are still deduplicated, so the clip shows one |
| 1843 ✓ morph | **not done** | I ran out of time for this pocket. It needs each success path wired separately, and preview data is read-only, so I could not prove it |
| 1844 squish | pass | Tiles already used Spring 0.97. Buttons now press to scale 0.97 |
| 1845 haptic | pass (code) | `tick()` fires on a lens-drop change and when a Home folder opens. Haptics cannot be felt on web |
| 1846 Day white glass | **partial** | Day primary is now a glowing blue-violet pill that tilts on press. Segmented, toggles, search and the glass ✕ keep the AP-UI6 Day glass |
| 1847 long-press names | **partial** | The Header back and toast close buttons show a glass name pill for 1.5 s and have accessibilityLabel. Other icon-only buttons are unchanged |
| 1848 tap unchanged | pass | A short tap still runs onPress exactly as before |
| 1849 no cut text | pass | 0 / 2,508 |
| 1850 "Prepare a book" whole | pass | `after/*/03_home_lower.jpg` |
| 1851 reduce motion = still look | pass (code) | Sweep, shimmer and rise are static under useCalm. Not re-measured in this pocket |
| 1852 same figures/rows/rules | pass (diff) | No data, API or rule code changed. The AP-RC compare was not re-run |
| 1853 no new library | pass | Dependency files are unchanged |
| 1854 PIN invisible | pass | cover.tsx is untouched. Every QA run unlocked through the hidden PIN |

Contrast fixes made for the scan: Home folder badges are now white with indigo text. Sales grid Booked/Available fills
were darkened/lightened slightly (same meaning). The Night aurora is a little dimmer, Night muted text is a little
lighter, and the jelly blue chip highlight is softer.

## JRN
1215/1216 pass (shots). 1217 pass (clip). 1218 kept as before (see 1840). 1219 pass: LiveDot already breathes.
1220 pass (offline toast). 1221 not done (see 1843). 1222 pass. 1223 pass (code, haptic). 1224 partial (see 1846).
1225 partial (see 1847). 1226 pass. 1227 **not done**: glass checkbox and glass menus are left as in AP-UI6, for time.
1228 pass. 1229 pass (cut 0, contrast 0). 1230 pass (code). 1231 pass (0 % dropped). 1232 pass (−3.8 %).
1233 pass by diff (no data code touched). 1234 pass. 1235 pass.
