# AP-UI6 "Aurora Liquid Orbs": report

UI layer only. The figures, rows, order, actions, P5 gating and network calls are unchanged (the same requests).
Read-only on KKT preview 12.2.3, Owner phone (`kit.py link owner` → revoked: 200, then `/me` 401). Identity is
unchanged (Hindu / in.bharat.hindu, 1.0.2 / versionCode 3).

## Built
- **Aurora void** (`src/motion.tsx` `LiquidBackground`, one shared layer):
  - **Night:** a deep navy-black aurora (teal / green / violet / magenta ribbons) plus a static SVG star dust (70 dots). The image is dimmed to 62 % over the void, so light text keeps ≥ 4.5:1.
  - **Glass (Day):** a pearl-lilac pastel aurora. The Glass page text became deep indigo (`onBg` #1E1B4B, `onBgMuted` #45427A), and the status bar is dark on Day and light on Night.
  - **Pearl:** keeps its silk.
  - The drift is now 24 s (≥ 20 s); none under reduce motion.
- **Clear glass:**
  - Day panes are 0.62 white (were 0.9) and Night panes 0.74 navy (were 0.9), so the aurora shows through. The AP-UI5 skin is kept (iridescent rim, bevel, crescent).
  - Night muted text tones were lifted for contrast.
- **Liquid orbs** (`src/ui/liquid/Orb.tsx`, `LiquidOrb`):
  - **How they're built:** original SVG plus Views, no image asset. Each orb has:
    - a clear sphere with a thick refracting rim (radial gradient) and an iridescent hairline;
    - a crescent specular and a specular point;
    - a coloured bottom reflection, and a glow ellipse under the orb;
    - glowing liquid (bright → glow → deep gradient) with 2 phase-shifted waves and a white meniscus line;
    - an inner glow core, 3 rising bubbles, and the white line-icon in the liquid.
  - **Animation:** **one shared clock** (`makeMutable`) runs only while a live orb is mounted on the **focused** screen, and not under reduce motion. Waves and bubbles are transforms/opacity on the UI thread.
  - **Colours:** Money gold, Cash amber, Sales green, Stock blue, Books violet, Universal/Downloads magenta, others teal. Segments: Deal gold, Billing blue, Received green, Due rose, Counts teal, Progress violet, Other teal.
  - **Level:** fixed at 55 %, decorative (no screen with an orb shows a server %), so no figure is derived (REQ-1829).
- **Home:** each folder tile has a 66 dp live orb (REQ-1825). That is ≤ 6 animated orbs.
- **Report cards** (AP-RC layout kept, `src/report-view.tsx`):
  - Each segment is a recessed glass band with a small static 22 dp orb in its colour by the caption (REQ-1826).
  - Each totals tile has a small orb by its label.
  - The field lines are untouched: full values, 16 sp figures.
- **Lens drop:** every `Segmented` control (the report levels and the other pickers) shows the active item as a thick clear glass drop (`LensDrop`: clear core, bright edge, iridescent rim, crescent). It glides with a liquid stretch (scaleX 1.22 → spring) and magnifies its label ×1.1 (REQ-1827).
- **Glass bubbles:** `GlassDisc` (the Home quick-figure rings and the icon bubbles) became a clear bubble: a near-clear core and a bright refracting edge.
- **Jelly pills:** the booking status pill is a glossy jelly (blue Active, green Completed, red otherwise), with white text and a subtle shadow.
- **Bottom bar:** the centre orb is now a clear violet glass bubble with a glowing core. The capsule and lens tabs are AP-UI5's.
- **Cover box** (`src/water.tsx`):
  - It now looks like r2's water bar: a glowing waterline (a cyan glow under a white line), a glass floor reflection and a light-catching bottom edge.
  - The fill behaviour, timings and security are unchanged (no logic touched).

## Q
- **Q-1715 (Smooth), web-preview rAF meter while scrolling with the orbs animating** (`clips_night.json`, `clips_light.json`):

| Theme | Home | FIN-1 report |
|---|---|---|
| Night | 0 of 359 dropped (0 %) | 1 of 298 (0.33 %) |
| Light | 0 of 359 dropped (0 %) | 1 of 298 (0.33 %) |

  Must ≤ 5 % / Plan ≤ 1 %: **PASS**. The owner's phone check is still to come.
- **Q-1717 (Contrast), `contrast.py`** on the 40 after-screenshots (20 screens × Day/Night):
  - **1,014 visible text elements checked, 0 under 4.5:1.**
  - **Method:** the text's CSS colour against the median of the screenshot pixels farthest from it in its box.
  - **Skipped:** text covered by a sheet or the bar (elementFromPoint), and off-screen chips.
  - **First pass:** it found 63, which were fixed (night muted tones, the Matches badge, aurora dimming) or were covered texts.
- **Q-1718 (Weight):** **+45.4 KB** gross (+15.7 KB source diff incl. Orb.tsx 12.2 KB, +29.7 KB two aurora WebPs). The two unused silk images (18.2 KB) leave the bundle, so the net is +27.2 KB. Must ≤ 400 / Plan ≤ 250: **PASS**.
- **AP-RC recheck** (`aprc_recheck/`, 360 Dark Large, FIN-1 + CUS-1 + INV-1, all levels): **0 squeeze findings**, and **0 differences in 1,171 figures** against the AP-RC scan.
- **REQ-1828 reduce motion** (`calm.json`): the orb transforms change in 1.5 s without reduce motion and are identical with it. Screenshot: `calm_home_night.jpg`.

## Proof
- `before/{light,dark}/*.jpg` and `after/{light,dark}/*.jpg`: the same 20 screens at 390 px. "Before" = the pre-pocket code, run via git stash on the same data.
- **Clips (Night):**
  - `clip_night_unlock.webm` (the water bar unlock)
  - `clip_night_home_orbs.webm`
  - `clip_night_lens_drop.webm`
  - `clip_night_report_card.webm`
- **Showcase:** `/showcase/` on the Expo preview now has the UI6 screens (Day + Night, 40 images) and the 4 clips. It is not committed.

## Compromises
- **Orbs off screen:** orbs pause when their screen isn't focused (another screen pushed) and under reduce motion. **Inside the Home scroll they keep moving.** RN has no cheap visibility API without a native module, and Home has ≤ 6 live orbs. Report, segment and tile orbs are **static** by design, so a long report never animates more than 0 orbs.
- **Refraction:** the aurora through the glass is translucency, not true refraction. Real refraction would need Skia/WebGL, which is excluded.
- **Day theme:** Glass (the default) became the pearl-lilac Day aurora, with its page text flipped to indigo. Night is the reference look. Pearl keeps its own silk.
