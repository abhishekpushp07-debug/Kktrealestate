# Phase AP1: हिंदू app: the cover, linking, PIN, lock/panic and the Home cards (Expo, private variant)

- Builder: the Expo specialist (e1_expo_frontend_dev), in /app/mobile, against the PREVIEW backend (main ≥ phase-release-10.2). The web builder does not touch /app/mobile. The Expo specialist does not touch backend/ or frontend/.
- The contract is the single source of truth: /app/docs/owner-app/README.md (cover, PIN, link, unlink, EL §6, panic §5, security §8, errors §10), contract.json and REPORTS.md. Where this file and the README disagree, the README wins. Report the difference.
- Owner decisions: MASTER_GUIDE "Owner app (हिंदू)" + the 2026-12-09 override (5 deities).

## Goal
The first real phone build of the owner's private app. It opens as a devotional picture with nothing else on screen. The right PIN typed "into nothing" opens a clean business Home with the 10 report cards. The Emergency Lock and panic work as in the README. AP2 later adds the report screens and the drill.

## Decisions (orchestrator)
- **Private variant only** (the deity cover). The transparent Play-Store variant is a later pocket (AP3), from the same code with a build flag. Build so that the flag is the only difference (one `VARIANT` constant), and do not build AP3 now.
- **Pictures:** 5 devotional pictures, generated (royalty-free): Shiv ji, Vishnu ji, Krishna ji, Ram ji, Mata Durga.
  - Respectful, traditional, aesthetic; full-bleed portrait; no text inside the picture.
  - Bundled as WebP, small (each ≤ 300 KB).
  - The title is the Devanagari name only (महादेव / श्री विष्णु / श्री कृष्ण / श्री राम / माँ दुर्गा).
  - The day's picture = date mod 5; swipe to change.
- **Hidden PIN entry** exactly as in the README: an invisible focused input; digits are sent after a 1.5-s pause at 6, or at once at 10; wrong = nothing visible; silent ignore after 5 wrong tries for 15 min.
- **Link flow:** README §4 ("Link this phone" small text at the bottom only when not linked; company code + phone + PIN; poll every 15 s; the device key is stored once in expo-secure-store).
- **Home:** README §3: company name, "as of", the 10 cards from GET /catalog (headline figure + name).
  - In AP1, tapping a card opens a simple "जल्द आ रहा है" placeholder; the AP2 screens come later.
  - ₹ in Indian grouping.
- **Lock:**
  - GET /lock-state on open, on foreground and every 15 s inside;
  - 409 LOCKED anywhere → wipe the cache and filters (keep the device key) → cover;
  - the 6/10-digit codes go through POST /unlock as in README §6.
- **Unlink / panic:**
  - Settings → "Unlink this phone";
  - for an Owner or Super Admin link it is the panic: one confirm "पूरी कंपनी लॉक करें?" → POST /panic → wipe → the empty cover;
  - for others it is the normal POST /unlink → wipe → the empty cover;
  - 401 LINK_REVOKED → wipe silently.
- **Security:**
  - expo-screen-capture prevents screenshots after the PIN;
  - an AppState cover in recents/background;
  - the PIN is asked again after the app has been in the background > 30 s;
  - the cache is encrypted or kept in SecureStore-backed memory only;
  - no logs of the PIN or the key.
- **Expo web preview** is used for automated tests. Android-only items (FLAG_SECURE, the recents preview) are listed as "needs a device APK check" in the report, never claimed as tested.
- **Simplicity:** few files, typed (TypeScript), no state library unless it is needed, the README's error table as one map.

## Functional requirements
- REQ-1401 [always] The unlinked cover shall show one deity picture, its Devanagari name and one small "Link this phone" text, and nothing else.
- REQ-1402 [always] The linked cover shall show only the day's deity picture and its name.
- REQ-1403 [event] When the user swipes the cover, the app shall show the next of the 5 pictures.
- REQ-1404 [event] When the right app PIN is typed on the cover, the app shall open Home.
- REQ-1405 [unwanted] If a wrong PIN is typed, then the cover shall show no visible change.
- REQ-1406 [event] When the link is approved on the website, the app shall store the device key in secure storage.
- REQ-1407 [event] When any call answers 409 LOCKED, the app shall wipe its cached data and show the cover.
- REQ-1408 [event] When an Owner or Super Admin confirms "Unlink this phone", the app shall call panic, wipe everything and show the empty cover.
- REQ-1409 [event] When another role confirms "Unlink this phone", the app shall call unlink, wipe everything and show the empty cover.
- REQ-1410 [state] While Home is open, the app shall show the 10 report cards from the catalog.
- REQ-1411 [state] While the app is in the background, it shall show the cover in recents.

## Quality requirements
```
Q-323  Tag: AP1.Hidden
       Scale: visible hints of a PIN, a company or business words on the cover (linked state)
       Meter: screenshots of the cover (web preview) + the DOM/text dump
       Must: 0
       Plan: 0
Q-324  Tag: AP1.Size
       Scale: bundled picture bytes
       Meter: the sum of the 5 WebP files
       Must: ≤ 1.5 MB
       Plan: ≤ 1 MB
```

## Journeys
- id: JRN-821
  steps: fresh install (web preview), open the app
  expected: one deity picture + its name + a small "Link this phone"; nothing else; a swipe shows another of the 5
- id: JRN-822
  steps: Link this phone → KKT company code + the Owner's phone + PIN → the website Owner approves (Settings → Owner app card) → the app polls
  expected: the "waiting" text until the approval; then the cover without "Link this phone"; the key is in secure storage
- id: JRN-823
  steps: type a wrong PIN; then the right PIN
  expected: wrong = nothing changes; right = Home with company name, "as of" and 10 cards from /catalog with ₹ figures
- id: JRN-824
  steps: lock the company from the website (EL lock code); look at the app inside Home; then unlock with the 10-digit code typed on the app cover
  expected: the app shows the cover within ~15 s (or at once on the next call); after the unlock code, the right PIN opens Home again
- id: JRN-825
  steps: as the Owner link: Settings → Unlink this phone → confirm "पूरी कंपनी लॉक करें?"; then unlock from the website sign-in (10 digits)
  expected: the company is locked; the app is wiped to the empty cover; after the unlock, the phone must be linked again
