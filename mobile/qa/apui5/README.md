# AP-UI5: Liquid Satin Glass + Reference 2: proof

Visual-only pocket in `/app/mobile`. No API call, route, data, figure, gesture rule, timing or security logic was
changed. Untouched files: `src/cover.tsx`, `app/index.tsx`, `src/session.tsx`, `src/api.ts`, `src/config.ts`,
`src/cards.ts`, `src/reports.ts`, `app.json`, `app.config.js`.
- **Private variant:** Hindu / `in.bharat.hindu`, with the Om icon and splash, exactly as committed.
- **Store variant:** KKT Owner / `com.kkt.owner`, unchanged.
- **References:** the owner's private files were looked at for inspiration only. None are copied into `/app`
  or referenced from code. All new art is original: the silk images are generated and the brushed texture is
  procedural.

## Sub-steps and commits (pathspec `/app/mobile` only; each one leaves the app running)
| # | Commit | What changed |
|---|---|---|
| base | `a6789d9` | AP-V, the state before this pocket |
| 1 | `72ee530` | `src/ui/liquid/tokens.ts`: one token set per theme (Glass / Night / Pearl). It covers the iridescent rim cyan → pink → violet → gold, the bevel, the crescent specular, the refraction, the caustic, the lens rings, the track and the void.<br>`src/ui/liquid/Skin.tsx` (`LiquidSkin`): inner refraction, a caustic in the section accent, the bevel (light top-left, dark bottom-right), the crescent + specular points, and the thin iridescent rim. It is drawn behind content, so highlights never sit on digits.<br>`GlassSheen` / `Glass` carry the skin in every theme.<br>New **Pearl** palette and `ThemeVariant`; Settings lists Glass / Pearl / Night / System. |
| 2 | `6356997` | `LiquidSwitch`: a recessed dark capsule with an iridescent rim and an inner glow. The glossy lens knob (white core, lilac / sky edges, crescent, gold rim light) glides in 650 ms ease-in-out on the UI thread with a liquid stretch, and its iridescence shifts lilac → sky with position. The theme kind cross-fades sun → eclipse ring → moon.<br>It replaces the Home pull cord (`home-theme-switch`) and every `Toggle`. It is also added in the Settings theme card (`settings-theme-switch`).<br>The switch flips Night ↔ the last day theme (Glass unless Pearl was picked last), which is the same rule as the cord for Glass. |
| 3 | `0042200` | `LensTab`: each bottom-bar tab is a round glass lens (bright core, pink → violet → teal rings, accent halo) and magnifies its icon ×1.12. The active lens breathes (1.6 s); a press brightens and lifts it.<br>The bar gets the liquid skin, and the centre orb gets an iridescent lens ring. Targets and navigation are unchanged. |
| 4 | `82d7de5` | Satin-silk backgrounds, original and generated: navy for Glass, black-bronze for Night, champagne for Pearl. They are WebP files of 8–12 KB each, plus a 0.6 KB tiling brushed micro-texture.<br>Motion: a 16 s silk drift and a 14 s light sweep, both off under reduce motion.<br>The liquid skin is added to chips, filter chips, the segmented control (track + lens pill), sheets and the glass discs (lens rim + magnified icon).<br>The text-size control gets the **elastic thread** look: a pink → cyan → gold thread that sags under a glass sphere and springs with overshoot. It is the only existing slider; none was added. |
| 5 | `7e025f5` | Danger and confirm looks, appearance only:<br>• Swipe-to-unlink is now a thick glass tile with an iridescent rim and a red caustic. A fill follows the knob, with a soft ripple while it is held. The knob is a rounded-square glass tile with a glossy droplet.<br>• The Lock/Unlink confirm is a glass dialog.<br>• Danger buttons are deep red glass.<br>The rule stays the same: drag past 85 %, then the same one confirm, the same `/panic` or `/unlink` and the same result. |
| 6 | `fd361a4` + `ea5e38e` | Screen sweep:<br>• Report rows, folds and insights get the skin.<br>• The filter sheet is opaque glass.<br>• The link form uses a radius-matched sheen, and its inputs have a visible rim.<br>• Web only: inputs paint above the glass layers.<br>• Contrast fixes: darker Glass `muted` / `onGlassMuted`, darker Pearl `muted` / `onBgMuted`, the lens halo kept off the tab labels, and a Night danger gradient that keeps dark text readable. |

## Screenshots (390 × 844, Expo web)
`{glass|night|pearl}_` screens:
- `home_top`, `home_bottom`
- `folder_money`, `fin1`, `filter_sheet`, `inv1`, `inv1_lists`
- `orb_sheet`, `universal`
- `settings_top`, `settings_bottom`
- `unlink_confirm`, `danger_rest`, `danger_held`

Others: `glass_link_form`, `cover_unchanged` (the deity cover, untouched), `reduce_motion_home`,
`reduce_motion_switch_90ms` / `_after` (the knob is already at the end and only fades), `motion_switch_mid_glide`
(the stretched lens) and `q1495_elements_side_by_side.jpeg` (switch, tabs, danger tile and cards for the owner's
Q-1495 review).

## Q-1463 contrast (automated)
- **Scope:** every visible text node on every screenshot above × 3 themes.
- **Method:** the glyph box of each text node (a DOM Range), not the element box. The text colour is compared with
  the 10th-percentile background colour in a 2 px ring around it.
- **Thresholds:** body text ≥ 4.5:1; figures (≥ 20 px with a digit) ≥ 7:1.
- **Result:** 0 pairs below the threshold in all three themes:

| Theme | Screens | Text pairs | Below |
|---|---|---|---|
| Glass | 13 | 257 | **0** |
| Night | 12 | 251 | **0** |
| Pearl | 12 | 251 | **0** |

Per-screen data: `contrast_{glass,night,pearl}.json`.

## JRN-898 / Q-1464 tie-out
**0 differences.** Every Home folder-tile figure and every folder card figure (15 values, including the History
"100+") equals the value in the server's own `/owner-app/v1/reports/*` response that the app received
(`tieout_jrn898.json`).

## Q-1496 motion check (as far as measurable here)
**Measurement limits:**
- Headless Chromium (react-native-web), 3 runs each, measured from `requestAnimationFrame` intervals.
- This is **not** a mid-range Android. On web, Reanimated runs on the page's main thread, so JS work (navigation,
  the theme re-render) counts as dropped frames. On a native build these animations run on the UI thread.
- Files: `motion_q1496.json`, plus a control run with the skin switched off (`motion_q1496_without_skin_control.json`).

| Action | Dropped frames, with AP-UI5 | Control (skin off) |
|---|---|---|
| Theme switch glide | 3.3 % / 3.3 % / 3.3 % | 3.3–3.4 % |
| Tab lens press | 11.6 % (first run) / 4.7 % / 2.3 % | 2.3 % |
| Tab that opens a folder sheet | 12.7–14.6 % | 9.1–12.7 % |
| Hold fill (danger tile) | 0 % / 0 % / 0 % | n/a |

- **Must ≤ 5 %:** met for the glide (3.3 %) and the hold fill (0 %). The lens press is ≤ 5 % in 2 of 3 runs.
- **Folder-opening tab:** misses on web. Most of the cost (9–13 %) is already there without the skin; it is the
  folder sheet mounting. The skin adds about 2 points.
- **Plan ≤ 1 %:** not met on web.
- **Not done:** a native frame check on a real mid-range Android (needs a device build).

## Q-1462 bundle (expo export, android, no bytecode)
| Variant | AP-V | AP-UI5 | Growth |
|---|---|---|---|
| Private: JS | 2,979,449 | 3,004,245 | +24.8 KB |
| Private: assets | 1,867,316 | 1,896,712 | +29.4 KB |
| Private: total | 4,869,414 | 4,923,861 | **+54.4 KB** |
| Store: total | 3,988,839 | 4,043,286 | **+54.4 KB** |

Must ≤ 600 KB and Plan ≤ 400 KB are both met. No new dependency or native module was added. Only
react-native-svg, expo-linear-gradient, expo-blur and Reanimated are used, and all were already installed.

## Not done, or interpreted
- **Emergency Lock codes:** the app has no 6-digit / 10-digit code entry. Its Emergency Lock is the Owner's
  swipe → "Lock the whole company?" → `/panic`, and only its look changed. Code entry lives on the website.
- **Theme switch semantics:** the requirement says "Pearl ↔ Night on the switch". To keep the old cord rule, the
  switch returns from Night to the last day theme: Glass by default, Pearl if Pearl was picked last.
- **Elastic slider:** there is no draggable slider in the app. The thread therefore springs only on a notch tap.
  No drag gesture was added.
- **Hold to Unlock:** the existing control is a swipe, not a hold. The fill, ripple and droplet follow the swipe;
  there is no lock → unlock icon morph, because the knob keeps its chevron.
- **Not produced:** the owner's side-by-side score (Q-1461 / Q-1495) and a screen recording. Both need the owner
  and a phone.
- **Real refraction:** there is no real lens refraction or magnification of the background (that would need Skia
  or WebGL, which the rules exclude). It is simulated with gradients, SVG and an icon scale of ×1.1–1.12.
- **Native visuals unverified:** the Android rendering of BlurView, elevation shadows, `scaleY` stretch and SVG
  gradients on a device.

## A-UI5-r1: folder-sheet frame drops (performance only, the look unchanged)
**Where the frames went:** profiled with long tasks, rAF and temporary render counters (since removed).
- **The tab press was the problem, not the sheet:** a tile tap opening the same sheet dropped only 1.8 %. A tab
  press dropped 14.5–16.4 %, with one 161–168 ms main-thread long task about 40 ms after the press.
- **Cause:**
  1. The tab's `setParams` re-rendered the whole Home screen (rings, glass discs, six folder tiles with their
     skins, the theme switch and the background, about 54 ms in dev).
  2. Home's param effect then called `setOpen`, which rendered everything a second time (about 80 ms).
  3. The bar rendered twice as well.
- **Ruled out:**
  - **Blur stacking:** there is one BlurView per sheet, as before.
  - **Per-frame redraw:** the open animation already ran on the UI thread (Reanimated), and rims/glows are not
    recomputed per frame.

**Fixes (commits on `/app/mobile`, secret-scanned):**
| Step | Commit | Change |
|---|---|---|
| 1 | `844c853` | `app/home.tsx`: a light folder layer owns the route params and the open state; the heavy Home body is a `memo` component with a stable `openFolder`, and `useFolders()` is memoized. A param change is applied as a derived-state update while rendering, so it is one commit instead of two. Same rules as before: every new folder/nonce param opens that folder, the Home tab closes it, and a report → Money tab lands on Home with Money open. |
| 2 | `2d150ba` | `LiquidSkin` is memoized, so its static rim/glow SVG is not redrawn when a parent re-renders. |

**Same web meter (headless Chromium, 3 runs; `r1_before.json` / `r1_after.json`):**
| Action | Before | After | Target |
|---|---|---|---|
| Tab lens press | 4.55 / 4.65 / 2.33 % | 4.55 / 0 / 0 % | ≤ 5 % in 3 of 3 runs: **met** |
| Tab opens the folder sheet | 16.36 / 14.55 / 14.55 % (worst frame 150 ms) | 3.64 / 0 / 1.82 % (worst 33 ms) | Plan ≤ 5 %: **met** |
| Tile opens the folder sheet | 1.82 / 1.82 / 1.82 % | 0 / 0 / 0 % | (not a target) |
| Long task on a tab open | 161–168 ms in every run | 53 ms in the first run only, none after | (not a target) |

**Checks after the fix:**
- **Behaviour (browser):** all pass.
  - The Money tab opens Money, and opens it again on a second press.
  - The Sales tab opens Sales.
  - The backdrop closes the sheet; the Home tab leaves nothing open.
  - A tile opens its sheet, and a card opens its report with the sheet gone.
  - The Money tab from a report lands on Home with Money open.
  - The Universal tile opens `/universal`.
- **Look unchanged:**
  - **Screenshots:** `r1_{glass,night,pearl}_{folder_money,folder_money_via_tab,orb_sheet,filter_sheet}.jpeg`,
    with `r1_sheets_before_after.jpeg` side by side against A-UI5.
  - **Pixel diff (sheet area):** 0.0 for the filter sheets and about 2/255 for the blurred sheets. The difference
    comes from the drifting silk and Home's scroll position behind the blur (`r1_look_diff.json`).
  - **Contrast:** 0 pairs below the threshold on the 12 sheet screenshots (`r1_contrast_sheets.json`).
- **JRN-898 tie-out:** 15 Home figures, **0 differences** (`r1_tieout_jrn898.json`).
- **Not measured:** a native Android frame check. It needs a device build.
