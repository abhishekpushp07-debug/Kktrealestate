# Phase AP-UI7: "Quiet Luxury + Living Glass" polish for the Hindu app (Expo, /app/mobile)

- Version: phase-apui7. Builder: e1_expo_frontend_dev. UI layer only: no API, logic, figure, step or rule change.
- Ships as the next private test APK: **version 1.0.3 / versionCode 4**, identity unchanged (Hindu / in.bharat.hindu; the Store variant in app.config.js untouched).
- When: after 12.2.5 is merged on main (heavy server gates and the Expo work never run at the same time; 8 GiB box).
- Owner (2026-12-20): sent reference videos, asked "home pr glass and water effect use kiya?", then "In videos ko bi use krna jab polish phase kro".
- **Owner ruling (binding): app speed comes first.** "chaho toh chhor do, app speed me koi dikkat na ho" → **no new library of any kind** (no Skia/WebGL/3D, no new native module, no new JS package). Build only with what /app/mobile already has: react-native-reanimated, react-native-svg, expo-blur, expo-linear-gradient, expo-haptics and the AP-UI5/UI6 kit in `src/ui/liquid/` + `src/motion.tsx`.
- Built on top of AP-UI5 (Liquid Satin Glass) and AP-UI6 (Aurora Liquid Orbs). Nothing approved there is removed or moved.

## References (private, builder's eyes only; never in the app, never copied into /app)
Folder `/root/design_ref/owner_20261220c/` (each video has a frame sheet `rN_sheet.jpg`):
- r1_uiux_36_interactions.mp4: a dark grid of 36 micro-interactions (pulse dots, breath rings/orb, skeleton, text reveal, toast, segmented, tab bar, theme switch, quantity, heartbeat, magnetic, tilt card…) with a light flare travelling over glass tiles. (Same clip as /root/design_ref/v2.mp4, used before; mine it for the micro-interactions not taken yet.)
- r2_pin_ring_wheel_stepper.mp4: glowing glass digit boxes, a scanning ring → ✓, a date wheel, a glass stepper, light + dark. (Higher-resolution copy of /root/design_ref/v3.mp4.)
- r3_apple_light_controls.mp4: Apple-style light liquid glass: white glass toggle, segmented "Today / Apps / Games", slider, "Continue →", a glowing blue "Get Started" pill that tilts when pressed, a search field with a glass ✕. (Higher-resolution copy of /root/design_ref/v4.mp4.)
- r4_quiet_luxury_silk_card.mp4 (**new**): "Quiet Luxury": a wide glass card over a blurred jewel-tone backdrop; the left side is clear frosted glass with a serif title, the right side has silk/vertical light ribbons that slowly move; a large thin serif figure "76 %"; a pager of dots and "02 —— 10".
- r5_flux_liquid_controls.mp4: FLUX liquid switch / lens tabs / elastic slider / hold-to-unlock: **already in the app** (AP-UI5 / AP-UL). Re-check only.
- r6_liquid_glass_kit.mp4 (**new**): a "Liquid Glass" component kit: a refracting lens that slides over a label, a notification centre where toasts stack with "Undo" / "Open", an icon toolbar whose icons say their names, Day/Week/Month/Year tabs over a big figure "52.1 km", a glass checkbox, a glass search, a "Deployed ✓" success button, a dark glass dropdown menu.

## What to take (build original versions; copy no asset, text or code)
1. **Quiet Luxury headline card (r4)** on every report result screen: the FIRST totals figure the screen already shows becomes one wide glass card: its label on the left, the figure large in a thin elegant weight on the right, slow silk light ribbons in the report's section colour on the right third, one slow light sweep. Same figure, same text, same order; the other totals keep their AP-UI6 tiles.
2. **Living micro-interactions (r1, r6)**, only on things that already exist:
   - loading: glass skeleton rows with a soft shimmer and three breathing dots instead of a bare spinner (the report screen and the link screen use a spinner today);
   - the Home "Updated hh:mm" dot breathes (breath ring);
   - a figure that arrives fades and rises in once (≤ 300 ms); it never counts through other numbers;
   - toasts: glass toasts that slide in and stack (the r6 notification look); the same text and the same timing as today; no new Undo/Open action;
   - a button whose action already ends in success shows a short "✓" morph on itself (the r6 "Deployed ✓" look) before the existing next step;
   - press feel: a soft jelly squish (scale ≈ 0.97, spring back) on tiles, pills and buttons; a light haptic tick when the lens drop changes item and when a Home folder opens.
3. **Day mode light glass (r3):** in Day, pills, buttons, segmented controls, toggles and search fields become white liquid glass (soft drop shadow, bright top edge, thin rim); the primary action becomes a glowing blue-violet glass pill that tilts slightly while pressed; search fields get a glass ✕ clear button where clearing is already possible.
4. **Icons say their name (r6):** every icon-only button inside the app shows its name in a small glass pill on long-press (≈ 1.5 s, then it fades); a tap still does exactly what it does today. Every icon-only button also carries the same name as its accessibility label.
5. **Glass checkbox + glass menus (r6):** existing checkboxes and existing menus/sheets get the glass look (a filled glossy check with a spring; a dark glass list with a hover band on press).
6. **Text never cut:** fix the Home Downloads card ("Prepare a b…") and scan every screen at 360 / 390 / 412 px, Day + Night: no meaningful text ends in "…". A long word may wrap; a figure keeps the AP-RC no-squeeze rules. A list row's customer name may keep one line only if the full name is visible one tap away (interpreted).

## What NOT to take (and why; do not build these)
- Visible PIN boxes, digits or a fingerprint ring (r2): the cover's PIN is hidden on purpose (AP-UL: "no box, no dots, no keypad of our own") so the app stays secret.
- A slide-to-confirm lens (r6) instead of hold-to-confirm: the hold rules are owner-approved; only their look may change.
- A custom date wheel (r2): the native date picker stays.
- New Undo/Open actions, new period tabs, new figures, new screens.
- Real refraction (r6 is WebGL): owner ruling, speed first.
- Any KKT logo or company name added to the app (the app stays "Hindu").

## Lightness + quality rules
- JS + assets growth ≤ 150 KB (Must), ≤ 80 KB (Plan) over AP-UI6.
- Silk ribbons, shimmer and sweeps are SVG/gradients animated on the UI thread (Reanimated); one shared clock; everything off screen pauses; at most one headline card animating per screen.
- Reduce-motion: no ribbons moving, no shimmer sweep, no squish, no rise; the same still look; haptics follow the phone's own setting.
- Contrast ≥ 4.5:1 for every text on glass, Day and Night. Figures ≥ 16 sp.
- Figures, order, P5 gating, network calls (AP-Q1 calm rules), timings and every rule stay exactly as in 1.0.2.

## Rules
- /app/mobile only. English only. KKT preview read-only (kit.py link/revoke for the lab phone).
- Commit by pathspec, mobile/ only, with a secret scan. Never touch /app/backend or /app/frontend.
- Proof in /app/mobile/qa/apui7/: before/after screenshots of every screen touched, Day + Night at 390 px; the cut-text scan at 360/390/412; 4 short clips (headline card ribbons, skeleton → figures, a toast stack, the Day blue pill press); the frame meter; the size diff. Refresh the owner showcase /showcase/ with the new screens and clips. Tag phase-apui7.

## Functional requirements
- REQ-1839 [always] Each report result screen shall show its first totals figure in one wide Quiet Luxury glass card with the same label and value as before.
- REQ-1840 [state] While a report or the link screen is loading, the app shall show glass skeleton rows with three breathing dots.
- REQ-1841 [event] When a figure arrives, the app shall fade and rise it in once without showing any other number.
- REQ-1842 [event] When an existing toast appears, the app shall show it as a glass toast with the same text and timing as before.
- REQ-1843 [event] When an action that already ends in success succeeds, its button shall show a short "✓" morph before the existing next step.
- REQ-1844 [event] When the person presses a tile, pill or button, it shall squish softly and spring back.
- REQ-1845 [event] When the lens drop changes item or a Home folder opens, the phone shall give one light haptic tick.
- REQ-1846 [state] While Day is on, pills, buttons, segmented controls, toggles and search fields shall use the white liquid-glass look.
- REQ-1847 [event] When the person long-presses an icon-only button, the app shall show the button's name in a glass pill for about 1.5 s.
- REQ-1848 [unwanted] If the person taps an icon-only button, then the app shall do exactly what that tap did in 1.0.2.
- REQ-1849 [always] No meaningful text on any screen shall end in "…" at 360, 390 or 412 px.
- REQ-1850 [always] The Home Downloads card shall show its whole line "Prepare a book".
- REQ-1851 [state] While reduce-motion is on, the app shall show the AP-UI7 look without motion.
- REQ-1852 [always] The app shall show the same figures, rows, actions, steps and PIN rules as 1.0.2.
- REQ-1853 [always] The app shall carry no new library or native module.
- REQ-1854 [always] The cover PIN entry shall stay invisible (no box, no dots, no digits).

## Quality requirements
```
Q-1725  Tag: UI7.Smooth
        Scale: dropped frames while scrolling Home and a long report (headline ribbons + orbs animating)
        Meter: frame meter on the web preview, 3 runs each (proxy) + the owner's phone (human)
        Must: <= 5 %
        Plan: <= 1 %
Q-1726  Tag: UI7.Speed
        Scale: ms from tap to the report screen's first figure visible, vs 1.0.2 on the same data
        Meter: 10 timed opens per arm on the web preview, median
        Must: <= +5 % vs 1.0.2
        Plan: no slower
Q-1727  Tag: UI7.Weight
        Scale: KB added (JS bundle + assets) vs AP-UI6
        Meter: bundle/asset diff
        Must: <= 150
        Plan: <= 80
Q-1728  Tag: UI7.Cut
        Scale: meaningful texts ending in "…" across all screens, Day + Night, 360/390/412 px
        Meter: automated text-truncation scan on screenshots + DOM (web preview)
        Must: 0
        Plan: 0
Q-1729  Tag: UI7.Contrast
        Scale: texts on glass under 4.5:1
        Meter: contrast scan on the screenshots
        Must: 0
        Plan: 0
Q-1730  Tag: UI7.Look
        Scale: owner's score 0–100 vs his references
        Meter: human (owner on the phone / showcase)
        Must: >= 85
        Plan: >= 95
```
