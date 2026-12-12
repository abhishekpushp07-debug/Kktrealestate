# Phase AP-UI2: the app's full liquid-glass redesign + English everywhere (Expo, /app/mobile only)

- Phase version: phase-apui2
- Builder: the Expo specialist (`e1_expo_frontend_dev`). UI and copy only: no backend, API, contract, cache, security or data-logic change. AP1/AP2 behaviour stays identical (link, hidden PIN, lock/panic, wipes, FLAG_SECURE, background shield, report figures, filters, pagination, error map, offline banner).
- Supersedes the look from AP-UI (phaseAPUI). The owner rejected it on 2026-12-11: "laughable… no bottom bar… nothing". It must now use **every element from his references except 3D/heavy ones**, and the whole app must be in **English**.
- References (the owner's private uploads, extracted for the builder, never copied into the app):
  - `/root/design_ref/ref_screen.jpeg`: "Wit Cards" home. Greeting header, round profile button, a row of 4 **glass orbs with gradient rings**, a 2×2 **Explore** grid of glass cards (glossy icon bubble, bold title, sub line, chevron), a large feature card, and a **floating glass bottom tab bar with a raised dark glossy centre orb**.
  - `/root/design_ref/v1.mp4` (+ `sheet_v1.jpg`, `f_v1/`): the "Liquid Glass UI Kit" (light). Gradient pill buttons with glow, a glass search input with a `+` bubble, a row of round glass action icons, a checkbox row, a glass select/dropdown, removable chips (`×`) with a "+3 more" chip, a segmented tab bar with a sliding pill, a toast with an icon, a progress line and `×`, a promo card with soft bubble spheres, and staggered fade/slide-in of sections.
  - `/root/design_ref/v2.mp4` (+ `sheet_v2.jpg`, `v2_big.jpg`, `f_v2/`): "UI/UX Studio, 36 interactions" (dark glass tiles with glowing edges).
  - `/root/design_ref/v3.mp4` (+ `v3_big.jpg`, `f_v3/`): 6-box passcode, a secret field with a strength bar, a fingerprint scan ring, a multi-select tag field, a **cylindrical (wheel) date picker**, and a ± stepper with a glowing value. Light and dark versions.
  - `/root/design_ref/v4.mp4` (+ `v4_big.jpg`, `f_v4/`): a glossy toggle, a segmented control, a glass slider thumb, a "Done ✓" pill, a glowing "Get Started" button, and search with a clear `×` bubble.

## Decisions (orchestrator; the owner said "you decide, don't ask")
- **English everywhere.** Every word the app shows is English: folders, labels, buttons, empty/error texts, toasts, Settings, link screens, placeholders.
  - The cover deity titles become English too: "Mahadev", "Shri Vishnu", "Shri Krishna", "Shri Ram", "Maa Durga". The app's display name becomes "Hindu".
  - Report names and figure labels stay exactly as the server sends them (they are already English).
  - Update /app/docs/owner-app/README.md §2 wording to match (only the title strings and language; no behaviour change).
- **The cover stays a quiet prayer picture** (security: it must not look like a business app). Allowed on it: the existing arc swipe, a soft breathing glow behind the deity name, and page dots. It gets no glass panels, no PIN boxes, no keypad and no business words. "Link this phone" stays small text.
- **Element map.** Every reference element gets a real job, using only data the app already has. No made-up numbers, and no new server calls.
  - **Bottom bar (screenshot, v2 Tab Bar):** a floating frosted glass bar on every inside screen: Home · Money · (centre raised dark glossy orb) · Sales · Settings. The active tab has a glowing pill under its icon.
    - The centre orb (v2 Magnetic + Breath Orb + Orbit) means **"All reports"**: it opens a bottom sheet with all 10 reports in a Cover Flow carousel (v2 Cover Flow).
    - It breathes slowly when idle and pulls slightly toward the finger on press.
  - **Home header (screenshot, v2 Text Reveal, Breath Rings):** "Good morning/afternoon/evening" with a text reveal, the linked person's first name, and the company name. A small breathing live dot shows "Updated hh:mm"; it turns amber when showing cached data. A round glass profile button opens Settings.
  - **Orb row (screenshot, v2 Arc Breath):** 4 glass orbs with gradient rings, each a real ratio from data already loaded:
    - Collected % of billed;
    - Flats sold % of total;
    - Overdue % of balance due;
    - Booked this month vs last month.
    - Tapping an orb opens its report.
    - If a ratio can't be computed from the loaded data, the ring is a full decorative ring with the plain figure, never a guessed percentage.
  - **Explore grid (screenshot):** 2×2 glass folder cards: Money (4 reports), Sales (2), Stock (2), Books (2).
    - Each card has a glossy icon bubble, a title, "N reports", its headline figure, a chevron, and a count badge (v2 Cart Badge).
    - A tap morphs the card into the open folder (v2 Morph) as an expanding sheet that slides **down** from the card. The sheet can be dragged down to close.
  - **Feature card (screenshot Rank card, v1 promo card):** a large "Today" glass card with soft 2D bubble spheres. It shows the Cash-day (Roznamcha) headline for today (P5 users only, same gating as today) or else the FIN-2 headline. A gradient pill button opens it.
  - **Report screens:**
    - The level switch (Company/Project/Tower/Flat/Customer) becomes a v1/v4 segmented control with a sliding glass pill.
    - The active filters become removable chips (`×`) with "+N more" (v1, v3 tags).
    - The project/customer pick becomes a glass select/dropdown and a glass search with a clear `×` bubble (v1, v4).
    - The as-of date becomes a wheel date picker in a bottom sheet (v3); the native Android picker stays as a fallback where the wheel can't run.
    - The Cash-day day moves with a ± stepper with a glowing day value (v3 stepper, v2 Quantity).
    - History paging uses a step track (v2 Step Track).
    - Totals sit in glass tiles with a count-up on first show (v2 Like counter). Lists stay on solid surfaces.
    - The FIN-3 ageing buckets show as small wave bars (v2 Wave Bars), from the real bucket values only.
  - **States:**
    - Loading uses skeleton shimmer tiles (v2 Skeleton), with pulse dots or ring dots for small waits (v2 Pulse Dots, Ring Dots).
    - Pull-to-refresh uses a bulge drop indicator (v2 Bulge Volume) and a radar sweep on the centre orb while refreshing (v2 Radar).
    - "✓ matches website" and refresh results show as glass toasts with an icon, a progress line and `×` (v1 Feedback, v2 Toast).
    - The 429 "slow down" and offline messages use the same toast or a compact glass bar (v2 Mini Player style).
    - Errors use a message bubble style (v2 Message).
  - **Link flow:**
    - The PIN field on the "Link this phone" form uses the 6-box passcode (v3).
    - The phone field uses a glass input.
    - The "waiting for approval" screen uses the fingerprint/Face-ID scan ring animation (v3, v2 Face ID) with "Waiting for the owner to approve…".
    - Approval ends with a "Done ✓" pill (v4).
    - This is only after the user taps "Link this phone"; the cover itself never shows boxes.
  - **Settings:**
    - Theme uses a Plan Picker of 3 glass cards (System/Light/Dark, v2 Plan Picker) and a quick v2 Pull Cord on the Home header to flip Light/Dark.
    - "Reduce motion in app" is a glossy toggle (v4 toggle, v2 Theme Switch). Turning it on gives the same fades-only behaviour as the OS reduce-motion setting.
    - The app-text size uses a glass slider with 3 notches (Small/Normal/Large) (v4 slider, v2 Notch/Elastic Slider). It scales text only; figures still never cut off.
    - The server connection row uses a heartbeat line (v2 Heartbeat) while the server answers. It turns flat grey when offline.
    - "Unlink this phone" is a swipe-to-confirm control (v2 Swipe Actions) with the existing confirm text.
  - **Buttons everywhere:** gradient glow pills (v1 Get Started, v4), "Done ✓" pills, round glass action icons (v1 actions: refresh, share-as-image is NOT added; use only existing actions), and a press scale of 0.97 with a spring.
  - **Not used (3D/heavy, per the owner):** Tilt Card (3D tilt), real 3D spheres or shaders. Star Rating, Stories, Upload and Alignment have no honest job in an owner report app; use the Stories-style segmented progress only for the Cover Flow sheet, and leave the other three out. Each skipped item and the reason go in the build report.
- **Themes:** Light = the references' white/lavender/mint glass, deep indigo text (#1E2A8A-like headings as in the screenshot). Dark = v2/v3 black-navy, smoky glass tiles with thin glowing edges, cyan-blue glow accents and ERP gold for the active state. System is the default.
- **Lightness rules (beat beauty):**
  - real blur (expo-blur) only on the bottom bar, sheets and the header. Every other "glass" is simulated with translucent fills, a 1 px top highlight border, inner gradients and soft shadows;
  - no live blur behind long lists;
  - animations on the UI thread (reanimated), 150–400 ms, springs for press and sheets;
  - allowed new libraries: `react-native-svg` (rings, wave bars, heartbeat) and `react-native-gesture-handler` if not present. Nothing else;
  - no Lottie, no 3D, no video, no remote fonts;
  - every figure sits on a pane, never straight on a moving gradient.

## Requirements
- REQ-1430 [always] The app shall show every user-facing word in English.
- REQ-1431 [always] The cover shall show only the deity picture, its English name, page dots, and "Link this phone" when unlinked.
- REQ-1432 [state] While unlocked, every inside screen shall show the floating glass bottom bar with Home, Money, All reports, Sales and Settings.
- REQ-1433 [event] When the user taps the centre orb, the app shall open a sheet listing all 10 reports as a carousel.
- REQ-1434 [state] While unlocked, Home shall show a greeting with the person's first name, 4 ring orbs, a 2×2 folder grid and a "Today" card.
- REQ-1435 [unwanted] If an orb's ratio cannot be computed from loaded data, then the orb shall show a full ring with the plain figure and no percentage.
- REQ-1436 [event] When the user taps a folder card, the app shall open that folder as a sheet listing its reports.
- REQ-1437 [event] When the user drags an open folder sheet down, the app shall close it.
- REQ-1438 [event] When the user changes the level on a report, the segmented pill shall slide to that level.
- REQ-1439 [event] When the user removes a filter chip, the report shall reload without that filter.
- REQ-1440 [event] When the user opens the as-of date, the app shall show a wheel date picker.
- REQ-1441 [unwanted] If the wheel picker cannot run on the device, then the app shall fall back to the native date picker.
- REQ-1442 [state] While a report loads, the app shall show skeleton tiles.
- REQ-1443 [event] When the user pulls down on Home or a report, the app shall refresh the data.
- REQ-1444 [event] When the user picks System, Light or Dark in Settings, the app shall apply it at once and remember it.
- REQ-1445 [event] When the user turns on "Reduce motion in app", the app shall use fades only.
- REQ-1446 [event] When the user moves the text-size slider, the app text shall change to Small, Normal or Large.
- REQ-1447 [unwanted] If a figure does not fit at any text size, then the app shall show the short form with the full figure on long-press.
- REQ-1448 [event] When the user completes the unlink swipe, the app shall ask the existing unlink confirmation.
- REQ-1449 [event] When the user enters the PIN on the link form, the app shall show it in 6 boxes.
- REQ-1450 [state] While waiting for link approval, the app shall show the scan-ring animation with "Waiting for the owner to approve…".
- REQ-1451 [always] Every figure shown shall equal the figure from the server for the same report and filters.

## Quality
```
Q-1430  Tag: Look.Fidelity
        Scale: reference elements present with a real job (from the element map)
        Meter: the builder's mapping table + screenshots, checked by the orchestrator
        Must: every mapped element present
        Plan: same, each matching its reference closely
Q-1431  Tag: Look.Readability
        Scale: contrast ratio of every figure/label against its pane, both themes
        Meter: computed from the theme tokens and screenshots
        Must: 4.5:1
        Plan: 7:1
Q-1432  Tag: Speed.Motion
        Scale: dropped frames during folder open, sheet drag, tab switch (web preview + Android if available)
        Meter: reanimated on UI thread, 3 trials each
        Must: no visible stutter on the web preview
        Plan: 60 fps
Q-1433  Tag: Size.Bundle
        Scale: JS bundle growth vs AP2/AP-UI build
        Meter: expo export size, before/after
        Must: ≤ 15 %
        Plan: ≤ 8 %
Q-1434  Tag: Trust.Figures
        Scale: figures differing from the API for the same report/filters
        Meter: the AP2 tie-out script re-run on Home + all 10 reports
        Must: 0
        Plan: 0
Q-1435  Tag: Security.Cover
        Scale: business words, glass UI, boxes or hints visible on the cover (linked + unlinked)
        Meter: screenshots of all 5 deities in both themes
        Must: 0
        Plan: 0
Q-1436  Tag: Device.Narrow
        Scale: cut-off text or overlapping controls at 320, 360 and 412 px widths, with all 3 text sizes
        Meter: screenshots
        Must: 0
        Plan: 0
```
