# Phase AP-UL: the water hold-to-unlock cover, the email link form, two new covers (Expo, /app/mobile)

- Version: phase-apul. Builder: e1_expo_frontend_dev. The installed test APK is versionCode 2; this pocket ships as **versionCode 3 / version 1.0.2**.
- Owner decisions (2026-12-20, from his first look at the APK):
  1. **Unlock:** hold the screen at least **3 seconds**; then water flows and fills a **1.5-inch rectangular box** near the bottom. Only when the box is FULL does the PIN entry open. The PIN stays hidden, as now (no visible box/keypad; the keyboard comes up).
  2. **Finger lifted before the box is full:** the water drains back, and the 3 seconds start again.
  3. **Link a new phone:** company code + **email** + PIN (server pocket LE1; it ships in 12.2.4).
  4. **Covers:** add **Ram Darbar** and **Hanuman ji** (from the owner's screenshots) to the existing 5 deities.
  5. "Everything should be lucid like Apple, with water droplets and sprinkles." The inside is already Liquid Satin Glass (AP-UI5). The water on the cover must look like real liquid glass: clear, glossy, refracting, with small droplets/sprinkles.
  6. **Every time the app is opened again** (after it was closed, killed, backgrounded past the lock timer, or after a lock): the beautiful 3-second water hold, then ONLY the PIN. The company code and email are asked **once**, at the first link of that phone, and never again.
- Owner's reference: /root/design_ref/owner_20261220/
  - `ram_darbar_012742.webp`, `hanuman_012745.webp` and `hanuman_012804.webp` are screenshots from his phone of another app ("Dharm"). They show the deity picture, and near the bottom a full-width rounded rectangle with a thin iridescent top rim: the box.
  - The phone's taskbar shows at the very bottom of these screenshots and is not part of the design.
  - Earlier liquid-glass references: /root/design_ref/v1–v4.mp4 (FLUX "Hold to Unlock": a glass tile that fills while held, with a soft ripple and a glossy droplet).

## Behaviour (cover)
- **Box:**
  - Size: about 1.5 inch tall (≈ 1.5 × the device's dp-per-inch, ≈ 240 dp on a normal phone; compute from PixelRatio/density, clamp 200–260 dp). Full width minus the screen margins, rounded corners, bottom-anchored above the system bar.
  - At rest it is a faint glass outline with the thin iridescent top rim, as in the screenshot. It must never look like a form, so no label, no icon and no text.
- **Gesture:** a press anywhere on the cover starts a 3.0 s timer. The swipe between deities keeps working: a horizontal move > 12 dp cancels the hold and swipes.
  - During the 3 s, nothing obvious happens, at most a very faint shimmer on the rim (interpreted).
  - At 3.0 s, water starts flowing into the box (from the top rim down, then rising from the bottom) and fills it in about 1.5 s (interpreted; make both timings constants).
  - Lifting the finger at any moment before full drains the water back over about 0.6 s, and the next press starts from 0.
  - On full: a light haptic tick (only if expo-haptics is already in the app; no new native module), and the PIN opens.
- **Linked phone, on full:** the hidden PIN input focuses (the keyboard comes up) with exactly today's PIN rules (6 digits + 1.5 s pause, or 10 digits at once; wrong = silent clear; server lock). After a wrong PIN (silent clear) or 20 s without typing, the keyboard closes and the water drains: hold again to retry.
- **Unlinked phone, on full:** the link form opens. The small "Link this phone" text is REMOVED from the cover.
- **Link form:** company code + email + PIN (glass inputs), "Send request", then today's "waiting for approval" polling.
  - Until 12.2.4 is on the server, the server answers a schema error for the email body. Show a plain "Update needed on the server" message, and do NOT fall back to the phone silently (interpreted).
  - Behind a constant, the form can show the old phone field only for the lab.
- **Water look:** clear liquid glass (refraction/gloss highlights, a moving meniscus wave at the surface, a few small droplets/sprinkles splashing as it fills, iridescent rim catching light).
  - 60 fps target on a mid-range Android; Reanimated + react-native-svg / expo-linear-gradient / expo-blur only (already in the app).
  - Reduce-motion: a calm, plain fill with no droplets.
- **Lock/background/timeout:** back to the cover with an empty box, same timers as today. Emergency Lock and panic are unchanged.
- **Accessibility:** the screen-reader label stays the deity name only. No hint that a box or PIN exists (security), the same as today.

## Covers
- Add 2 deities to the 5: "Shri Ram Darbar" and "Shri Hanuman", English titles as for the others, in the same style.
- Image source: the owner's screenshots. Make clean portrait images without the phone taskbar and without the screenshot's rectangle overlay.
  - First, crop, if enough of the picture remains.
  - Otherwise, recreate them faithfully with image editing, using the screenshots as references: same composition, colours and style; no text; no added logos.
- Ship them as optimised assets (webp/jpg, ≤ 400 KB each), the same as the existing covers.

## Rules
- /app/mobile only. No server change (LE1 is the server's). English only. No new native module. The identity is unchanged (Hindu / in.bharat.hindu) apart from versionCode 3 / version 1.0.2.
- The KKT preview is read-only. Phones only via kit.py; revoke at the end.
- Commit by pathspec, mobile/ only, with a secret scan. Proof in /app/mobile/qa/apul/ (screen recordings/screenshots of: hold < 3 s and release, a full fill, the PIN opening, a wrong PIN draining, the unlinked link form, reduce-motion, the 7 covers). Tag phase-apul.

## Functional requirements
- REQ-1812 [state] While the cover shows, the app shall show the deity picture, its name and the faint 1.5-inch glass box, and no text inside the box.
- REQ-1813 [event] When the person holds the cover for 3 seconds, the app shall start filling the box with water.
- REQ-1814 [unwanted] If the finger lifts before the box is full, then the app shall drain the water and restart the 3-second count on the next press.
- REQ-1815 [event] When the box is full on a linked phone, the app shall open the hidden PIN entry.
- REQ-1816 [event] When the box is full on an unlinked phone, the app shall open the link form with company code, email and PIN.
- REQ-1817 [state] While the box is not full, the app shall accept no PIN digits.
- REQ-1818 [event] When a PIN is wrong or idle for 20 seconds, the app shall close the keyboard and drain the box.
- REQ-1819 [always] The cover shall offer 7 deities, including Shri Ram Darbar and Shri Hanuman.
- REQ-1820 [event] When the person swipes sideways on the cover, the app shall change the deity and cancel any hold.

## Quality requirements
```
Q-1711  Tag: Water.Smooth
        Scale: dropped frames during the fill on a mid-range Android (or the web preview's frame meter as proxy)
        Meter: perf monitor over 5 fills
        Must: <= 5 %
        Plan: <= 1 %
Q-1712  Tag: Water.Look
        Scale: owner's score (0–100) of the water fill vs "Apple-like liquid glass with droplets"
        Meter: owner on the phone
        Must: >= 80
        Plan: >= 90
```
