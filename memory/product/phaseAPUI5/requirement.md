# Phase AP-UI5: "Liquid Satin Glass" across the whole app (Expo, /app/mobile only)

- Phase version: phase-apui5
- Builder: the Expo specialist. UI layer only; no API/logic change.
- **When:** the FIRST pocket of Block 2 (MASTER_PLAN P18.00), after the ERP block (owner's binding order: ERP first, then the app). It comes before any new app screen, so every later screen (downloads, Present, booking, payments) is born in this material.
- Owner (2026-12-13, with 4 screenshots of a "liquid dark-mode toggle"):
  - "I am not asking you to just see the toggle… see the lucidity, the effect… this I want in my whole application. Every tab will be different, every colour will be different, but this beautification, this lucidity, this liquidity is needed across the app."
  - Earlier rules still stand: no 3D (keep the app light); the approved AP-UI4 layout and navy base stay ("continue with this UI", 60/100).
- References (private, for the builder's eyes only, never in the app): /root/design_ref/liquid_toggle/t1–t4.webp, /root/design_ref/ (the AP-UI videos/frames).

## What the reference shows (the design language to adopt; build an original version, copy no asset)
1. **Satin-silk background:** big soft flowing waves, like folded silk or brushed metal, with a very fine diagonal brushed micro-texture and one slow light sweep.
   - Light: pearl/champagne.
   - Dark: black-bronze.
2. **Recessed pill track:** a slightly sunken capsule with a thin bright bevel rim (a light top-left edge, a darker bottom-right edge), an inner soft shadow, and the background faintly visible through it.
3. **The liquid-glass lens (the knob):**
   - a thick clear "drop of glass" with strong edge refraction (the rim darker and thicker, the centre clearer);
   - a crescent specular highlight top-left, plus a small secondary highlight bottom-right;
   - a warm rim light (gold/bronze caustic) on one edge;
   - the icon under it slightly magnified.
4. **The eclipse moment:** in the dark state, a glowing thin gold ring (an eclipse corona) in a dark lens.
5. **Motion:** the knob glides with a slight liquid stretch (it squashes along the travel and settles with a soft spring). The sun → eclipse ring → moon cross-fade happens during the glide.

## Reference 2: the "FLUX · Liquid Glass · 4 Controls" video (owner, 2026-12-14)
- Owner: "This type of lucidity is needed… how transparent they are. This is the level I need: no compromise, 100% UI/UX same, 100% capable." He also said: "You can not do it immediately. Add it to other videos and do it afterwards, but the quality should be the same." So it is built inside AP-UI5, at the same time slot (after the ERP block), and at the same bar.
- Source: the private upload, artifact_id `d16f8acc-8f35-4782-aacc-1fd1f62a64ea` (GFGeDoZu0xDv-KeR.mp4). Get a fresh link with get_assets_tool when building. Never in app code, never copied into /app.
- What it shows (build an original version):
  1. **Liquid Switch:** a recessed dark-indigo capsule track (#221E33→#3A354D), a thin **iridescent rim** (cyan/pink/a hint of gold), an inner pale-blue glow, and a dense glossy lens knob (white core, lilac #CC99FF / sky #99CCFF edges) that refracts the track under it. The knob stretches like liquid along the travel (≈0.5–0.8 s, ease-in-out), and its iridescence shifts with its position.
  2. **Lens Tabs:** a dark capsule bar with a fine blue-violet top rim. Each tab is a round clear **glass lens** (bright white/pale-cyan centre, pink #FF99CC → violet #AA88FF → teal #88DDFF outer rings, a soft halo) that magnifies its white icon. The active tab "breathes" (1–2 s scale/glow pulse). A tap makes the glow brighter and lifts the tab slightly.
  3. **Elastic Slider:** a glowing thread (pink→cyan→pale-gold) that sags under a glass sphere. Dragging bends the thread, and on release the sphere springs back with overshoot.
  4. **Hold to Unlock:** a thick rounded-square glass tile with a strong iridescent rim, a soft drop shadow and an embossed glowing lock icon. Holding fills it over 1–2 s while the surface ripples softly, the icon morphs to unlocked, and a small glossy droplet sits at the edge.
- Shared traits to add to the material: **an iridescent rim** (a thin cyan→pink→violet→gold sweep) on top of each section's own accent colour, sharp **specular points**, **lens magnification** of the icons under glass, and the black void that makes the glass glow.
- Mapping, visual only, onto controls the app already has. No new behaviour, gesture or step is added:
  - Liquid Switch → the theme switch and every toggle;
  - Lens Tabs → the bottom bar tabs and the centre orb;
  - Elastic Slider → only where a slider or range control already exists (none is added for show);
  - Hold to Unlock → the look of the existing confirm and danger actions (an existing hold or confirm keeps its exact rule, timing and security; e.g. Emergency Lock and Unlink change only in appearance);
  - the iridescent rim and lens → all cards, tiles, chips and sheets.
- The navy base and the three themes stay. In **Night**, the background goes closest to the video's black void.
- The same lightness rules apply: gradients/SVG + expo-blur + Reanimated, no 3D/WebGL/new native module, inside the same bundle budget.

## Decisions (orchestrator)
- **One material system, "Liquid Satin Glass"**, built once in `src/ui/liquid/` and used by every component: cards, number tiles, folder cards, report cards, buttons, chips, tabs, the bottom bar + centre orb, sheets, inputs, toggles, the PIN pad (Store), progress rings and toasts. Each surface gets:
  - a tinted lens body (its section colour at low opacity over the blurred background);
  - the bevel rim (2 hairlines: light top-left, dark bottom-right);
  - the crescent specular highlight;
  - a soft inner refraction gradient (a darker rim, a clear centre);
  - a faint caustic rim glow in the section's accent colour;
  - a soft drop shadow.
- **Section colours stay** (AP-UI3/4: Money mint→sky, Cash peach→pink, Sales pink→lilac, Stock lilac, Books sky→mint, Universal gold-peach). Every tab keeps its own colour, all in the same liquid material.
- **Themes:**
  - **Glass** (default, approved): a navy **satin-silk** background (the approved navy, now with silk waves + the brushed micro-texture), with pastel liquid glass in front.
  - **Night:** black-bronze satin silk, dark smoked lenses, gold rim lights and the eclipse ring accents.
  - **Pearl** (new, from the light reference): champagne/pearl satin silk, clear lenses with bronze-grey icons. Text contrast must still meet the rule.
  - **System:** Glass by day, Night by night (unchanged rule).
- **The hero control:** the theme switch in Settings (and the Home header switch that replaces the pull cord) becomes the liquid toggle itself, a sun/moon lens gliding in a satin track with the eclipse transition. Pearl ↔ Night on the switch; Glass is chosen in the Settings list.
- **Lightness (no 3D, no WebGL, no Skia unless already present):**
  - Silk backgrounds are original generated images, one per theme, WebP ≤ 120 KB each, plus a tiny tiling brushed-texture PNG ≤ 8 KB.
  - Lenses are built from gradients/SVG + the existing expo-blur + Reanimated.
  - Budget: the bundle grows ≤ +600 KB over AP-V. No new native module.
  - The light sweep and silk drift are very slow (≥ 12 s loops) and off under reduce-motion.
- **Readability first:** every number/text on glass ≥ 4.5:1 contrast in all three themes, with large figures ≥ 7:1. Highlights never sit behind digits.
- **Unchanged:** the cover (deity) screens, the PIN behaviour, the security behaviour, every figure and the layout/grid (2×3 Home etc.).

## Requirements
- REQ-1499 [always] Every interactive surface shall use the shared Liquid Satin Glass material from src/ui/liquid/.
- REQ-1500 [always] Each section shall keep its own accent colour inside the shared material.
- REQ-1501 [event] When the user flips the theme switch, the lens shall glide with a liquid stretch and cross-fade sun → eclipse ring → moon.
- REQ-1502 [state] While a theme is active, the background shall be that theme's satin-silk image with the brushed micro-texture.
- REQ-1503 [state] While reduce-motion is on, the app shall show no drift, sweep or stretch, only fades.
- REQ-1504 [always] All text shall meet the contrast rule in Glass, Night and Pearl.
- REQ-1505 [always] All figures shall equal the server values (tie-out unchanged).

## Quality
```
Q-1461  Tag: Look.Owner
        Scale: the owner's score out of 100
        Meter: the owner reviews the screenshots/preview
        Must: ≥ 70
        Plan: ≥ 80
Q-1462  Tag: Size.Bundle
        Scale: bundle growth over AP-V
        Meter: expo export, both variants
        Must: ≤ 600 KB
        Plan: ≤ 400 KB
Q-1463  Tag: Read.Contrast
        Scale: text/background pairs below 4.5:1 (figures below 7:1)
        Meter: an automated contrast check on screenshots of every screen × 3 themes
        Must: 0
        Plan: 0
Q-1464  Tag: Trust.TieOut
        Scale: differences between app figures and the server
        Meter: the AP-UI4 tie-out method
        Must: 0
        Plan: 0
Q-1495  Tag: Look.Reference2
        Scale: owner's side-by-side score (0–100) of the app's switch, bottom tabs, a danger action and a card vs the FLUX video's lucidity/transparency/gloss
        Meter: human (owner, on his phone), side-by-side screenshots + a short screen recording
        Must: 80
        Plan: 95
Q-1496  Tag: Speed.Motion
        Scale: dropped frames during the switch glide, tab press and hold fill on a mid-range Android
        Meter: the Expo specialist's frame check (Reanimated on the UI thread), 3 runs
        Must: ≤ 5 %
        Plan: ≤ 1 %
```

## Requirements added with Reference 2
- REQ-1540 [always] Every glass surface shall carry the thin iridescent rim over its section accent colour.
- REQ-1541 [event] When the user taps a bottom-bar tab, the tab's lens shall brighten and lift, and the active tab shall breathe slowly.
- REQ-1542 [event] When the user presses an existing confirm or danger action, its tile shall show the hold-fill/ripple look while keeping its exact current rule and timing (interpreted).
- REQ-1543 [unwanted] If reduce-motion is on, then the breathing, ripple and stretch shall be replaced by fades.
