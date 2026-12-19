# Phase AP-UI6: "Aurora Liquid Orbs", the owner's new quality bar for Home, report segments and cards (Expo, /app/mobile)

- Version: phase-apui6. Builder: e1_expo_frontend_dev. UI layer only: no API, logic or figure change. It ships in the same test APK as AP-UL + AP-RC (versionCode 3 / 1.0.2, not built yet).
- Owner (2026-12-20, 5 pictures): "More inspirations for your segments / reports / cards. **This is the level I want.**"
- References (private, builder's eyes only, never in the app): /root/design_ref/owner_20261220b/
  - r1_orb_tiles.jpeg: 4 clear glass tiles, each holding a glass ORB half-filled with glowing coloured liquid (blue / green / violet / gold), a wavy surface, sparkles or bubbles, a thin white line-icon inside the liquid, and the label above and below.
  - r2_quiz_orb_waterbar.jpeg: a clear glass sphere with red liquid splashing (a crest, a droplet and rising bubbles), a gold serif label, and under it a horizontal clear-water glass BAR with a glowing waterline.
  - r3_lens_tabbar.jpeg: a glass segmented bar where the active segment is a thick clear glass DROP that magnifies its label (iridescent edge), plus a glossy red jelly pill "★ Important".
  - r4/r5_home_bubbles.jpeg: "Good evening", 4 clear glass bubbles with icons (quick actions), 4 large frosted-clear glass tiles over an aurora, and a bottom bar = a glass capsule with a centre bubble orb.
  - The background is everywhere: a deep navy/black void with soft aurora ribbons (teal, green, violet, magenta).
- Earlier references still apply: AP-UI5 (Liquid Satin Glass, FLUX video, /root/design_ref/v1–v4, liquid_toggle). UI6 raises them to this level: the glass becomes clearer and the liquid becomes real.

## Design language (build an original version; copy no asset or text)
1. **Aurora void background** (Night/Dark):
   - deep navy-black (#05081A → #0B1030), 2–3 large blurred aurora ribbons (teal #2EE6C5, green #3BD16F, violet #8A5CFF, magenta #D45CFF) drifting very slowly (≥ 20 s loop), with a fine star dust at low opacity.
   - Day/Light: the same composition on a pearl-lilac sky, with the aurora pastel at low saturation (interpreted).
   - All existing themes keep working.
2. **Clear glass tiles:** a high-clarity panel (very light frost), a bright thin top-edge highlight, an iridescent hairline rim, a soft inner glow, a subtle drop shadow, and the aurora visibly refracted through it.
3. **Liquid orbs:** a glass sphere with:
   - a thick refracting rim and a crescent specular highlight;
   - glowing liquid inside with an animated wavy surface (2 phase-shifted waves);
   - small bubbles rising or sparkles;
   - a soft colour glow under the orb;
   - the section's thin white line-icon floating in the liquid.
   - Each Home folder/section gets its own liquid colour: Money = gold, Sales = green, Stock = blue, Books = violet, and the others from the palette.
   - **A liquid level is decorative (fixed ≈ 55 %)** unless the screen already shows a percentage from the server (e.g. a progress %). Then the level may follow that exact value. No new figure is derived.
4. **Glass bubbles** for the quick actions / round icon buttons: clear spheres, a crescent highlight, the icon magnified inside, and the label under them.
5. **Lens drop** for every segmented control and the bottom bar: the active item is a thick clear glass drop that magnifies its label/icon and has an iridescent edge. It glides between items with a liquid stretch (AP-UI5 motion).
   - Bottom bar: a glass capsule with a centre bubble orb (the existing centre action).
6. **Jelly pills** for alert/attention chips (Overdue, Important, Due today, Locked): glossy coloured jelly (red, amber, green), an inner highlight, readable white text.
7. **Report result cards (AP-RC layout kept):**
   - each card is a clear glass tile;
   - each SEGMENT (Deal · Billing · Received · Due · Counts · Progress · Other) is a recessed glass band with its own small liquid orb, in the segment's colour, beside the segment caption;
   - the field lines stay exactly as in AP-RC (label left, full value right, no squeeze).
   - Totals tiles become glass tiles with a small orb.
8. **Cover box (AP-UL):** restyle the 1.5-inch box like r2's water bar: clear glass slab, glowing waterline, refraction. The fill behaviour, timings and security stay exactly as in AP-UL.

## Where (all existing screens; no new screen, no moved button)
- Home: greeting, quick-action bubbles, folder tiles with liquid orbs, the Money/P5 tiles as glass + orb.
- Folders (Money/Sales/Stock/Books): tiles with orbs.
- Reports: the filter sheet's segmented controls → lens drop; the result totals + cards → glass + segment orbs.
- Sales grid / flat card / bookings / booking detail / Actions sheet / payment form / Present / Settings: the same materials (glass tiles, jelly status pills, lens segments, bubble buttons). Hold-to-confirm actions keep their exact rules and only change look.
- Tab bar: the glass capsule + lens drop + centre bubble orb.

## Lightness + quality rules
- Reanimated + react-native-svg + expo-linear-gradient + expo-blur only. No WebGL/3D/Skia. No new native module.
- Orb art: build it in SVG (gradients + masks + animated wave paths). Use pre-rendered images only where SVG can't reach the look (e.g. a highlight texture), generated originals (WebP, small).
- JS + assets growth ≤ 400 KB total.
- 60 fps target on a mid-range Android.
  - At most ~8 animated orbs on screen at once. Orbs off screen pause.
  - The aurora is one shared background layer.
  - Reduce-motion: the waves, bubbles and drift stop; a static still look.
- Contrast: every text on glass ≥ 4.5:1 (the white text gets a subtle shadow or a darker glass where needed). Figures stay ≥ 16 sp. AP-RC's no-squeeze rules hold.
- Figures, order, P5 gating, network calls (AP-Q1 calm rules) and every behaviour stay unchanged.

## Rules
- /app/mobile only. English only. Identity unchanged (Hindu / in.bharat.hindu, versionCode 3 / 1.0.2).
- KKT preview read-only; kit.py link/revoke.
- Commit by pathspec, mobile/ only, with a secret scan. Proof: before/after screenshots of each screen in Day + Night at 390 px, plus 3 short clips (Home orbs moving, a lens drop glide, a report card) in /app/mobile/qa/apui6/. Tag phase-apui6.

## Functional requirements
- REQ-1825 [always] Every Home folder tile shall show a glass orb filled with its own coloured liquid and the folder's line-icon.
- REQ-1826 [always] Each report result-card segment shall carry a small liquid orb in the segment's colour next to its caption.
- REQ-1827 [event] When the person changes a segmented choice or tab, the glass drop shall glide to the new item and magnify its label.
- REQ-1828 [state] While reduce-motion is on, the app shall show the orbs, aurora and drops without motion.
- REQ-1829 [always] An orb's liquid level shall be decorative unless the screen shows a server percentage, which it then follows exactly.
- REQ-1830 [always] The app shall show the same figures, rows and actions as before this pocket.

## Quality requirements
```
Q-1715  Tag: UI6.Smooth
        Scale: dropped frames on Home and a report screen while scrolling (orbs animating)
        Meter: frame meter on the web preview (proxy) + the owner's phone
        Must: <= 5 %
        Plan: <= 1 %
Q-1716  Tag: UI6.Look
        Scale: owner's score 0–100 vs his 5 references ("this is the level I want")
        Meter: owner on the phone / showcase
        Must: >= 85
        Plan: >= 95
Q-1717  Tag: UI6.Contrast
        Scale: text elements on glass under 4.5:1
        Meter: contrast scan on the screenshots
        Must: 0
        Plan: 0
Q-1718  Tag: UI6.Weight
        Scale: KB added (JS + assets)
        Meter: bundle/asset diff
        Must: <= 400
        Plan: <= 250
```
