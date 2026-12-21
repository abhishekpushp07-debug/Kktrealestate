# AP-UI7 report: final (1.0.3 / versionCode 4, AP-UI7 + AP-UI7b)

UI only. No API call, figure, order, rule, P5 gating, hold-to-confirm or PIN change. No new package (package.json,
yarn.lock and app.config.js are unchanged). Package `in.bharat.hindu` is unchanged. AP-UI7 is commit 9e7aecf0
(tag phase-apui7). AP-UI7b finishes it (tag phase-apui7b). AP-UI7 proof is in this folder; AP-UI7b proof is in
`../apui7b/` (see its README).

## Final results
| Check | Result | Limit | Evidence |
|---|---|---|---|
| Cut text, every screen scrolled to its end, 360/390/412 × Day/Night | **0** of 13,902 texts (20 screens, 438 scroll stops) | 0 | `apui7b/cut_scan.json` |
| Contrast | **0** of 13,008 samples under 4.5:1 | 0 | `apui7b/contrast.txt` / `.json` |
| Reduce motion | still: 0 elements change on Home, a report and the controls demo (Day + Night); without it they move | still | `apui7b/calm.json`, `calm_*.jpg` |
| Frame meter, 3 runs each | Home 0.0 % dropped; long report (FIN-1 by customer) 0.0 % dropped | ≤ 5 % | `apui7b/perf_after.json` |
| Report open, 10 runs | 1.0.2 median 198.5 ms → 1.0.3 median 201.5 ms (**+1.5 %**) | ≤ +5 % | `perf_before.json`, `apui7b/perf_after.json` |
| Size vs AP-UI6 (release, minified) | android **+13.2 KB**, web **+12.4 KB**; no new assets; source +24.4 KB | ≤ 150 KB | `apui7b/size.json` |
| Figures vs the website, same account | **29 compared, 0 differ** (Home 6, FIN-1 17, booking 6) | identical | `apui7b/parity.json` |
| Long-press names + tap unchanged | **14 / 14 pass** | all | `apui7b/tips.json` |

How these were measured:
- **Cut text:** two long paged lists stop at 14 scroll stops (about 11 screen heights): Bookings and FIN-1 by customer.
- **Contrast:** list text that is passing under the floating bar's glass is covered, so it is not judged. The bar's own labels are judged.
- **Report open:** the 1.0.2 baseline was measured in AP-UI7 on the same box with the same harness.
- **Size:** the AP-UI6 bundle was built from the same Metro with the phase-apui6 sources put back for a moment, then restored (md5-checked). The dev-only controls demo is not in release bundles (0 hits).
- **Figures:** the website side comes from its own endpoints: `/powerful/headlines`, `POST /powerful/fin/FIN-1` and `/bookings/{id}`. Home cards CASH-DAY, CUS-1, UNI-BOOK and HISTORY have no headline on the website, so they could not be compared.

## REQ
| REQ | Result | Evidence / note |
|---|---|---|
| 1839 silk headline card | pass | `after/*/05_report_fin1.jpg`, clip headline_ribbons |
| 1840 skeleton + breathing dots | pass | Report: glass rows, a shimmer and three dots (clip skeleton_figures). Link screen: **kept, already compliant**. It already shows breathing dots while it checks; skeleton rows are not needed there |
| 1841 fade-rise once, no counting | pass | One shared value fades and rises the totals block once (280 ms); no count-up |
| 1842 glass toasts | pass | Same text and timing. AP-UI7b fix: toasts now really stack (≤ 3, each keeps its 2.6 s). In 1.0.2 a new toast replaced the old one. Clip toast_stack_night shows two stacked |
| 1843 ✓ morph | pass | `Button done` prop + `useDoneFlash` (≈ 0.7 s ✓ "Done", then the same next step). Wired where success is already known in code: filter **Done** (apply), Downloads **Open / Share**, booking document **Open / Share / Send to customer**, flat **Confirm hold / Release / Undo**. Proven live on read-only successes: filter Done and a document Open. Write buttons proven only on the MOCKED dev-only demo `/lab-ui` (no network); no real write was made |
| 1844 squish | pass | Tiles (Spring 0.97), buttons 0.97, pills 0.96 |
| 1845 haptic | pass (code) | `tick()` on a lens-drop change and when a Home folder opens. It can't be felt on the web |
| 1846 Day white glass | pass | Day: white glass buttons and pills with a soft shadow, a blue-violet primary that tilts, a grey glass segmented track with a white drop, white-grey switch tracks with a blue-violet "on", white glass search fields with a lens icon, and a glass ✕ on every search that can be cleared (filters, Bookings, booking wizard customer, swap picker). Night is unchanged: the 390 Night screens against AP-UI7 differ by a mean of 0.0–0.6 / 255 (live data and animation) |
| 1847 long-press names | pass | Inventory below. Each button shows its name in a glass pill for about 1.5 s, which then fades; accessibilityLabel is the same name |
| 1848 tap unchanged | pass | Every button in the inventory was tapped after its long press and did its 1.0.2 action (`tips.json`). A long press changes nothing |
| 1849 no cut text | pass | 0 / 13,902, scrolled to the end |
| 1850 "Prepare a book" whole | pass | AP-UI7 fix; still 0 cut |
| 1851 reduce motion = still look | pass | `apui7b/calm.json` |
| 1852 same figures/rows/rules | pass | Parity 29 / 0. No API, data or rule code changed. The 0.7 s ✓ is the only timing added, before an existing next step (REQ-1843 asks for it) |
| 1853 no new library | pass | Dependency files unchanged |
| 1854 PIN invisible | pass | cover.tsx untouched; every QA run unlocked through the hidden PIN |

### Icon-only buttons (REQ-1847 inventory)
I searched for Pressable/Spring/TouchableOpacity with an icon or glyph and no visible text label:

| Button | Name shown |
|---|---|
| Header Back (every screen) | Back |
| Home person icon | Settings |
| Home theme switch | Night theme |
| Bottom bar centre orb | All reports |
| Active filter chip ✕ | Remove <chip> |
| Toast ✕ | Close message |
| Cash-day − / + | Previous day / Next day |
| Search ✕ (filter sheet, Bookings, wizard customer search, swap picker) | Clear search |

Not counted:
- The sheet backdrop is a scrim, not a button.
- The bottom-bar tabs carry visible labels.
- Glass discs and bubbles sit inside labelled tiles.

## JRN
- **1215/1216 pass:** shots, Night and Day.
- **1217 pass:** clip skeleton_figures.
- **1218 kept, already compliant:** breathing dots on the link screen.
- **1219 pass:** LiveDot breathes.
- **1220 pass:** two quick toasts stack.
- **1221 pass:** ✓ then the same next step. Live on filter Done and document Open; the lab booking writes were not run, and write buttons are shown only in the mocked demo.
- **1222 pass.**
- **1223 pass:** haptic in code.
- **1224 pass:** Settings, the Bookings search and a report filter sheet in Day (`apui7b/after/light/14_settings`, `10b_bookings_search`, `06b_filter_sheet`).
- **1225/1226 pass:** 14 / 14.
- **1227 pass:** glass checkboxes with a glossy spring check, and a band under the pressed item in the Actions menu and filter lists; same items, same order. Interpretation: menus are dark glass on Night. On Day they stay white glass with the band, because REQ-1846 makes Day controls white glass and dark-on-dark text would fail contrast.
- **1228 pass.**
- **1229 pass:** cut 0, contrast 0, scrolled to the end.
- **1230 pass.**
- **1231 pass:** 0 % dropped.
- **1232 pass:** +1.5 %.
- **1233 pass:** parity 0 diffs.
- **1234 pass.**
- **1235 pass.**

## Still not done / observations
- The Settings line "App version" shows 1.0.0 on the **web preview**. Expo web takes the manifest from when Metro started, before the version bumps. A phone build reads app.json (1.0.3). Not changed: UI only, no Metro restart.
- On the preview server, Cash-day at company level answers BAD_FILTER ("Some filters no longer exist — reset?"). It does so before and after this pocket; it is server data, not UI.
- Home shows the company name that the server sends. This is not new in this pocket.

## AP-Q6: Cash day book range message (still 1.0.3 / versionCode 4)
- **Change:** a BAD_FILTER answer whose detail is about the date range now says "Choose dates up to 92 days apart, From before To." with a **Reset dates** button.
  - It is detected by the server's detail mentioning "range" or "92 days" (`src/api.ts` `reactionOf`). The detail comes from `ApiFail.detail` = the body's `detail` string.
  - On Cash day book (dates only), every BAD_FILTER counts as a range answer.
  - The button runs the same reset action as before, which clears From/To. Opening the date filter from the message is not supported today: its wheel lives inside the filter bar. So I added no new navigation.
  - Every other BAD_FILTER keeps "Some filters no longer exist — reset?" and **Reset**.
- **Proof** (`qa/apq6/`, 390 px @2x, Day + Night; `results.json` is 12 / 12 pass):
  - MOCKED range 422 on CASH-DAY → new words and Reset dates.
  - MOCKED other BAD_FILTER on FIN-1 → old words and Reset.
  - LIVE on preview 12.2.6: a real 120-day range (22 Aug – 20 Dec 2026) picked in the date filter. The server answered 422 → new words. Reset dates → the book loads.
  - LIVE: a lone To = yesterday → 200, loads (BADF1).
- **Text checks:** cut 0 on the message, button and old message (14 rows, `scan.json`). Contrast: 0 of 94 samples on these screens under 4.5:1.
