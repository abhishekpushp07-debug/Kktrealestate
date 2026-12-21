# Hindu: owner app (private variant), phases AP1 · AP2 · AP-UI · AP-UI2

Expo SDK 58 + expo-router + strict TypeScript. It talks only to `${EXPO_PUBLIC_BACKEND_URL}/api/owner-app/v1/*` (contract: `/app/docs/owner-app/README.md`). There is no backend code here.

## Run
```bash
cd /app/mobile
yarn install            # yarn only
yarn expo start --port 3001
```
- Web preview: `https://<pod>.expo.preview.emergentagent.com`.
- Android: open it in Expo Go, or build it with `npx eas build -p android`.
- `.env`: `EXPO_PUBLIC_BACKEND_URL` is the preview backend (the same value as `REACT_APP_BACKEND_URL` in `frontend/.env`).

## Files
| File | What it does |
|---|---|
| `src/config.ts` | `VARIANT` ("private"; AP3's Play-Store build only changes this flag), the API base, the timings (1.5 s / 15 s / 30 s) and the 5 deities, with the day's picture = day number mod 5 |
| `src/api.ts` | `call()`: fetch with Bearer auth; on 429 it waits `Retry-After` and retries silently. `ERRORS` is the README §10 table as one map, read through `reactionOf()` |
| `src/session.tsx` | The one context: phase `loading / unlinked / pending / linked / inside`; the link poll; lock-state (on open, on foreground, every 15 s inside); the AppState shield; the PIN again after 30 s away; unlock; unlink or panic; wipes |
| `src/cover.tsx` | The deity cover: full-bleed picture, Devanagari name, swipe, the hidden PIN input, and "Link this phone" when not linked |
| `src/cards.ts` | The 10 Home cards: the headline figure per catalog report (read from the report head, `size=1`), 3 calls at a time |
| `src/format.ts` | ₹ in Indian grouping (from paise), counts, "As of …" |
| `src/ui.tsx` | Navy header and buttons |
| `app/_layout.tsx` | Stack with `Stack.Protected` guards (cover/link vs inside), FLAG_SECURE inside (native), the background shield |
| `app/index.tsx` `link.tsx` `home.tsx` `soon.tsx` `settings.tsx` | The screens |
| `assets/deities/*.webp` | 5 generated pictures, 1080×1920, 878,558 bytes in total |

## Storage
- The device key, the one-time poll secret and the device id go through `src/utils/storage` `secure*`: expo-secure-store on the phone, AsyncStorage on web.
- Report answers stay in memory only. A wipe drops them.

## Web screenshots
They are in `qa/`.

## AP2: the 10 report screens
| File | What it does |
|---|---|
| `app/report/[id].tsx` | The one report screen. It is driven by the catalog entry (filters, dates, levels) and `LEVEL_LISTS`. Order: headline totals → insights → folded head lists → level rows. It pages on `page.next` ("aur dikhao" or scroll to the end). A row with `project_id` / `tower_id` takes you down one level. |
| `src/reports.ts` | Contract knowledge, as pure functions: `level_lists`, filter/date/level names, labels, money vs count vs %, the query (only listed filters and known option ids are sent), the HISTORY and CASH-DAY adapters |
| `src/report-view.tsx` | Tiles, Insights, Fold, Row |
| `src/filters.tsx` | The filter bar and a multi-select sheet (search, "Select all", "Clear"); towers narrow to the picked projects |
| `src/datefield.tsx`, `.web.tsx` | The native date picker; the web preview uses `<input type=date>`. Chips show DD MMM YYYY. |
| `src/fit.tsx` | Fitting figures: shrink step-wise, then "₹13.67 Cr" with the full value on long-press (also in the accessibility label) |

- **Errors:** handled through the one map in `src/api.ts`.
  - 429: wait Retry-After, retry once; the screen shows "thoda ruko…".
  - 403: "Ye report aapke liye band hai".
  - 409 / 401: the AP1 paths.
  - Offline: the last answer stays on screen with the band.
- **Home:** report headlines are fetched once per unlock; Home focus and pull-to-refresh do not repeat them.

Screenshots for AP2 are in `qa/ap2/`.

## AP-UI: look and feel (no API or logic change)
- **`src/motion.tsx`:**
  - `Glass`: expo-blur on iOS and web; a semi-opaque pane on Android, with no blur.
  - `PressScale`: press scales to 0.98 and dims, in 150 ms.
  - `LiquidBackground`: a slow gradient; it stays still when reduced motion is on, and on report screens.
  - `slideIn` / `slideOut`: slides, or fades when reduced motion is on.
- **Cover (`src/cover.tsx`):** a card-arc swipe (320 ms: slide, tilt and depth, with a little parallax while dragging) and a fade of the title. Each picture has its own layer, and the neighbours load ahead. With reduced motion it is a cross-fade.
- **Home:**
  - Glass folders: Money (FIN-1/2/3, CASH-DAY), Sales (SAL-1, CUS-1), Stock (INV-1, PRJ-1), Books (UNI-BOOK, HISTORY), plus Other for any new report.
  - The cards peek out of each folder, and the pocket shows the first card's headline.
  - Tapping a folder slides it open with glass cards; Android back closes it.
- **Reports:** the totals are glass tiles over a still gradient; the lists stay on solid rows. The first rows of a level slide in.
- **Themes:**
  - System, Light or Dark in Settings; the default is System.
  - The choice is remembered in AsyncStorage (`theme_pref`).
  - It is applied at once through `useTheme()`, and on native also through `Appearance`.
- Screenshots are in `qa/apui/`.

## AP-UI2: the liquid-glass redesign + English everywhere
- **English:** every word is English. The app name is "Hindu"; the deities are Mahadev, Shri Vishnu, Shri Krishna, Shri Ram and Maa Durga; the folders are Money, Sales, Stock, Books and Other.
- **`src/kit.tsx`:** the shared parts: Icon, Spring (0.97 press), GlowButton, Ring, WaveBars, Heartbeat, LiveDot, Skeleton, Segmented, ChipX, Stepper, StepTrack, toasts, Sheet (a Modal you can drag down), Toggle, PinBoxes and ScanRing.
- **`src/bar.tsx`:** the floating blurred bottom bar, the breathing magnetic centre orb, and the "All reports" Cover Flow sheet.
- **Home:** the greeting, live dot, pull cord, 4 SVG ring orbs (a ring only for a real ratio), the 2×2 Explore folders opening as sheets, and the Today card.
- **Reports:**
  - a sliding segmented level switch;
  - removable filter chips, and a search with a clear ×;
  - a wheel date sheet, with the native calendar as a fallback;
  - the Cash-day ± stepper and the History step track;
  - count-up totals, FIN-3 wave bars, skeletons, glass toasts and message-bubble errors.
- **Settings:**
  - theme cards; reduce motion (`app_calm`); a 3-notch text size (`text_size`, which scales every fontSize);
  - the heartbeat connection row;
  - swipe-to-unlink, which opens the existing confirm.
- **Unchanged:** the API, caching, security and AP2 logic. The build report and screenshots are in `qa/apui2/`.

## AP-UI3: 2-column grids, section colours, Universal
- **`src/accents.ts`:** the six sections (Money, Cash, Sales, Stock, Books, Universal) with their accent families, label inks and on-fill text. It also holds `sectionOf()` and the orb accents.
- **Home:** a 2×3 grid of taller tiles; a tile is hidden when the person has nothing in it, and an odd last tile spans the full width. Tapping Universal opens `app/universal.tsx` (the Universal Book entry plus "Downloads arrive in the next update"; the `downloads` slot is for AP-DL).
- **Sheets:** folder sheets show 2-column cards; the orb sheet is a 2-row Cover Flow.
- **Reports:** a hero headline tile, then 2-column tiles that fall back to full width when a figure can't fit. The section accent is on the segmented pill, the bars and the "Show more" button. The website check is a pill under the as-of line, not a toast.
- **Background:** a pastel mesh in light and an aurora in dark (`LiquidBackground`, SVG radial blobs).
- **Report:** the build report is `qa/apui3/README.md`.

## AP-UI4: navy page, pastel glass in front
- **Themes:**
  - **Glass** (the default, stored id "light"): a navy page with the reference's iridescent pastel glass in front, and white text on the page.
  - **Night** (stored id "dark"): the AP-UI3 smoky dark glass.
  - **System:** follows the phone, using Glass when it is light and Night when it is dark.
- **Glass material:** `GlassSheen` (in `src/motion.tsx`) draws it: an iridescent blend plus a white top highlight. `Glass` panes and the Home tiles and cards use it.
- **Per-section blends:** in `BLENDS` (`src/accents.ts`).
- **New theme colours:** `onBg` / `onBgMuted` for text straight on the page, and `iris*` for the default blend.
- **Report:** the build report is `qa/apui4/README.md`.

## Variants (AP-V): private and store from one codebase

`EXPO_PUBLIC_APP_VARIANT` = `private` (default, also used when the value is unset or unknown) | `store`.
`src/config.ts` is the only file that reads it (`VARIANT`). Everything else imports `VARIANT`.

| | private | store |
|---|---|---|
| App name / slug | Hindu / mobile (from app.json, unchanged) | KKT Owner / kkt-owner |
| Android package | current id from app.json (unchanged) | `com.kkt.owner` |
| Icon / splash | current | `assets/store/` KKT monogram (rendered from `/app/frontend/public/kkt-monogram.svg`, that file only read) |
| Opening screen | deity cover, hidden PIN (unchanged) | `src/store.tsx` StoreLogin: monogram, "KKT Owner", **Link this phone** |
| After linking | hidden PIN on the cover | visible 6-box PIN pad; same `unlock()` server call and attempt limits; plain "Wrong PIN" |
| Background shield | deity cover | navy screen with the monogram |
| Settings | unchanged | extra card: **Privacy policy** → `<website>/privacy`, **Delete my account** → `<website>/account-deletion` (`<website>` = `EXPO_PUBLIC_BACKEND_URL`) |
| Deity images | bundled | **not bundled** |

How the deity images stay out: `DEITIES` in `src/config.ts` is
`process.env.EXPO_PUBLIC_APP_VARIANT === "store" ? [] : [ ...require(...) ]`. Expo inlines the variable at build
time and Metro's production constant folding removes the dead branch before dependencies are collected, so the
images never enter the store graph. This holds for release builds and `expo export` (the dev server keeps all files).

`app.config.js` takes app.json and overrides name, slug, icon, splash, adaptive icon and `android.package` when the
variant is `store`. Private returns app.json untouched. eas.json is not changed; set the variable on the EAS
build profile or the shell, e.g. `EXPO_PUBLIC_APP_VARIANT=store npx expo export --platform android`.

Proof (`qa/apv/`): store export has 27 assets, 0 deity images; private export has 32, including the 5 deity images
(`store_export_assets.txt`, `private_export_assets.txt`).

## AP-UI7 / AP-UI7b (1.0.3) material notes
- Day ("glass" variant) controls come from `src/ui/liquid/Controls.tsx`: `DAY_GLASS` / `DAY_TRACK`, `GlassSearch` (glass ✕ empties the field), `GlassX`, `GlassCheck`, `useBand` (the band under a pressed menu item), `DoneMark` + `useDoneFlash` (the short "✓ Done" before an existing next step; `Button done`). Night keeps the AP-UI6 look.
- Icon-only buttons say their name on a long press: `useNameTip(name, at, above)` in `src/ui/liquid/Orb.tsx`; the tap stays `onPress`; accessibilityLabel = the same name. Inventory: `qa/apui7/report.md`.
- Toasts stack (≤ 3), each leaving after its own 2.6 s.
- `/lab-ui` is a development-only controls demo (mocked successes, no network); release bundles drop it like `/lab-write`.
