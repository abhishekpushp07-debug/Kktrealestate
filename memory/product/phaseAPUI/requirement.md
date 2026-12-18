# Phase AP-UI: हिंदू app look and feel (glass, light + dark)

- Builder: the Expo specialist, /app/mobile only. A UI-only pocket: no API, contract or logic change. AP1/AP2 behaviour stays identical.
- The owner's inspiration (2026-12-11; 3 videos + 2 screenshots, "only for the app, not the website", "your decision"):
  - a "liquid glass" UI: frosted translucent panes, soft pastel gradients (lavender, pink, mint), generous rounded corners, soft shadows, slow liquid background motion, subtle press and slide-in micro-motion;
  - glass folders with stacked cards peeking out (Field Studies / Proofs / Night Reels);
  - card arcs, photo strands and wave grids for picture galleries.

## Decisions (orchestrator)
- **The cover stays devotional and quiet.** It must look like a simple prayer-picture app, so there is no glass or business-style UI on it.
  - The only upgrade is the swipe between the 5 deities: a gentle card-arc / parallax transition (the next picture slides in with a slight depth and tilt, ≤ 350 ms) and a soft fade of the Devanagari title.
  - No other element is added. "Link this phone" stays a small text.
- **Inside (after the PIN) = glass:**
  - **Home:** a slow, soft animated gradient background. The report cards are frosted glass panes (expo-blur where the device can; otherwise a semi-opaque fallback), radius 20–24, soft shadow, press = a slight scale (0.98) and dim. The cards are grouped into 3–4 **glass folders** (e.g. पैसा / Finance: FIN-1..3 + CASH-DAY; बिक्री / Sales: SAL-1, CUS-1; माल / Inventory: INV-1, PRJ-1; किताब / Books: UNI-BOOK, HISTORY). The cards peek out of each folder; a tap opens it with a smooth slide; the headline figures show on the cards.
  - **Report screens:** the totals in glass tiles; the lists on solid surfaces for readability; a slide-in when a level opens.
- **Themes:** Light (pastel lavender/mint, white glass, dark text) and Dark (deep navy/indigo gradient, smoky glass, light text, gold accents of the ERP). Settings has System / Light / Dark (default System). An accent from one theme may be used in the other.
- **Rules that beat beauty:**
  - every figure has ≥ 4.5:1 contrast and is never placed straight on a moving gradient (always on a pane);
  - motion is 150–350 ms, respects the OS "reduce motion", 60 fps (react-native-reanimated, already in Expo);
  - on low-end Android, no live blur behind long lists;
  - no new heavy libraries: expo-blur, expo-linear-gradient and reanimated only;
  - JS bundle growth ≤ 10 %.
- AP2 facts stay true: the ₹ never cut off (short form + long-press), headlines once per session, the error map.

## Requirements
- REQ-1424 [always] The cover shall show only the deity picture and its name, with a gentle transition on swipe.
- REQ-1425 [state] While unlocked, Home shall show the report cards as glass cards inside grouped folders.
- REQ-1426 [event] When the user picks Light, Dark or System in Settings, the app shall apply that theme at once and remember it.
- REQ-1427 [always] Every figure shall have at least 4.5:1 contrast with its pane in both themes.
- REQ-1428 [state] While the OS asks for reduced motion, the app shall use no animation beyond fades.

## Journeys
- id: JRN-830
  steps: swipe through the 5 deities on the cover (light and dark device setting)
  expected: smooth arc/parallax transitions; nothing but the picture + its name (+ "Link this phone" if unlinked)
- id: JRN-831
  steps: unlock; look at Home in Light, then Dark (Settings); open each folder; open a report; open a level
  expected: glass cards in folders, readable figures (contrast measured), smooth slides; the same figures as AP2
- id: JRN-832
  steps: turn on reduce motion; repeat
  expected: fades only; everything still works
