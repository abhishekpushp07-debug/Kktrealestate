# AP-UI2 build report (fix pass 2): the liquid-glass redesign and English throughout

## How this was checked
- **Where:** the Expo web preview (Chromium, 390×844 unless a file name gives a width), on the KKT preview company. A web test link was used and revoked at the end.
- **Restore points:**
  - `/root/apui2_backup/mobile_apui_src.tgz`: the code before AP-UI2.
  - `/root/apui2_backup/mobile_apui2_v1.tgz`: the code before this fix pass.
- **Screenshots:** every screenshot in this folder was retaken in this pass.

## A. The owner's review: defects fixed

| # | Defect | Fix | Proof |
|---|---|---|---|
| 1 | Uneven Explore grid in light | Each card's width is computed: two equal columns across the full width with one 12 px gap. Cards in a row are equal height. The layout is the same in both themes. | home_light_top, home_dark_top, home_360_small |
| 2 | Centre orb clipped, or a dark circle with a grey pill and no icon | A new orb, the same in both themes: a silver gradient rim, a black glossy body, a soft white highlight top-left, and a white grid icon on top. It rises 34 px above the bar. The icon was hidden because absolute-positioned layers painted over it on web; it now sits on its own top layer. | home_light_top, fin1_chips_toast_light |
| 3 | Grey blob over the icon bubbles | `GlassDisc`: an SVG disc with a soft white highlight top-left, a thin pink/cyan rim, and the icon centred on its own layer. Nothing covers the icon. | home_light_top, home_dark_top |
| 4 | Toasts stacking over the title | One toast at a time; a new toast replaces the old one. It sits at the bottom, just above the bar, and hides itself after 2.6 s as its progress line runs out. | fin1_chips_toast_light, toast_429_ring_dots |
| 5 | Old solid navy header | A glass `Header` on every inside screen: transparent over the soft gradient, a round glass back button with a chevron, a bold title (indigo in light, white in dark) and a muted line under it. It is used on reports, Settings and Link. | report_*_light, fin1_dark, settings_light, link_form |
| 6 | Content hidden behind the bar; bar showing through sheets | **Padding:** every scroll view has bottom padding of bar + gap + 16 + safe area (Home, reports, Settings). **Sheets:** every sheet (folder, all-reports, filter, wheel) and the unlink dialog hides the bar while it is open (`useSheetOpen` / `useHideBar`), and each sheet adds the safe area + 16 at its foot. | home_light_bottom, home_dark_bottom, folder_*_open_* (no bar), unlink_confirm (bar opacity 0) |
| 7 | Orb faces | Each orb is a frosted `GlassDisc` inside the gradient ring: lavender → pink → cyan in light, cyan → gold in dark. The real-ratio rule is kept. | home_light_top, home_dark_top |
| 8 | Link screens | **Background:** the glass gradient. **Cards:** glass cards with glass inputs. **PIN boxes:** the v3 6-box PIN in white glass boxes; the active box glows blue. **Scan ring:** a glowing scan ring with a gradient arc around a frosted disc. | link_form, link_waiting_scan_ring |

## B. Elements added that were skipped before

| # | Element | Implementation | Proof |
|---|---|---|---|
| 9 | "Done ✓" pill (v4) | When the owner's approval arrives (the app moves from waiting to linked), a 1.2 s "Done ✓" overlay with "This phone is linked" shows, then fades onto the quiet cover. In Settings, a "Done ✓" pill confirms every theme or text-size change for 1.2 s. | link_done_pill, cover_after_approval, settings_dark_done_pill |
| 10 | Bulge pull-to-refresh (v2 Bulge Volume) | `src/bulge.tsx`: on Home and every report, pulling down at the top stretches a glossy gradient drop and the content leans down with it. Past the mark, releasing runs the screen's own refresh: on Home, the session reload; on a report, the same first-page reload as "Try again". It then hands over to the radar sweep on the centre orb. iOS keeps the native `RefreshControl` as the fallback. | pull_mid_bulge, pull_release_radar, report_pull_mid_bulge |
| 11 | Pulse dots and ring dots (v2) | **Pulse dots:** while a folder's headline loads, and inside busy buttons (for example the link submit button). **Ring dots:** in the 429 "Server is busy…" toast. | link_submit_pulse_dots, toast_429_ring_dots |
| 12 | Folder morph | The sheet unfolds out of the tapped card: its top edge moves down from the card while it widens and grows. The contents fade in at the end. Dragging down, tapping outside or pressing back folds it back into the card. | folder_morph_mid, folder_drag_close_mid, folder_fold_back_mid |
| 13 | Staggered entry (v1) | The Home sections (header, orbs, "Explore", folders, Today) fade and rise in turn, 90 ms apart, the first time Home shows. This is off under reduced motion. | — (motion) |

## C. Full reference map (unchanged from v1 unless noted)
- **Bottom bar:** real blur and a frosted fill, Home · Money · orb · Sales · Settings, with a glowing pill on the active tab.
- **Centre orb:** breathes slowly, leans toward the finger when pressed, opens the "All reports" Cover Flow, and runs the radar sweep during any refresh.
- **Home:**
  - greeting with a text reveal, a breathing live dot, the round profile button, and the pull cord (light/dark);
  - 4 ring orbs, a ring only for a real ratio;
  - the 2×2 Explore cards with icon bubbles, count badges and chevrons;
  - the Today card with 2D glass spheres and a gradient pill button.
- **Reports:**
  - a sliding segmented level switch;
  - removable chips with "+N more", and a glass search with a clear ×;
  - the wheel date sheet, with the native calendar as a fallback;
  - the Cash-day ± stepper and the History step track;
  - count-up totals, and the FIN-3 wave bars from real buckets;
  - skeleton shimmer, glass toasts, and message-bubble errors.
- **Settings:** the theme Plan Picker (the System swatch now shows half light, half dark), the reduce-motion toggle, the 3-notch text size, the heartbeat row, and swipe-to-unlink, which opens the existing confirm.
- **Cover:** only the picture, the English name, a soft breathing glow, the page dots, the arc/parallax swipe, and "Link this phone" when unlinked.

### Left out (owner-approved only)
- Tilt Card / 3D, Star Rating, Upload and Alignment.
- Stories are used only as the segments of the Cover Flow carousel.

## D. Figures tie-out (Q-1434): **0 differences**
**Home:** 10 of 10 headline figures equal the API, with exactly 10 headline calls per session (unchanged).

**Reports:**

| Report | Tiles | Diffs | Row figures | Diffs |
|---|---|---|---|---|
| FIN-1 | 17 | 0 | 0 | 0 |
| FIN-2 | 11 | 0 | 0 | 0 |
| FIN-3 | 10 | 0 | 0 | 0 |
| CASH-DAY | 11 | 0 | 0 | 0 |
| SAL-1 | 12 | 0 | 10 | 0 |
| CUS-1 | 15 | 0 | 22 | 0 |
| INV-1 | 8 | 0 | 0 | 0 |
| PRJ-1 | 11 | 0 | 0 | 0 |
| UNI-BOOK | 12 | 0 | 0 | 0 |
| HISTORY | 0 | 0 | 5 | 0 |

**Other checks:**
- **Report pull-to-refresh:** it re-requested `/reports/prj-1?level=company&size=30` once.
- **429:** a 429 with `SLOW_DOWN` showed the ring-dots toast, waited, and retried once (2 calls in total). This is the AP2 behaviour, unchanged.

## E. Bundle size (Q-1433)
- **Method:** `expo export --platform android --no-bytecode`. Hermes bytecode cannot run in this container.
- **Before (pre-AP-UI2):** 2,776,701 B (661,266 B gzip).
- **After this pass:** 2,962,045 B (704,238 B gzip).
- **Growth:** **+6.67 %** (gzip +6.5 %). This is within the ≤8 % plan.
- **New library:** only `react-native-svg`.

## F. Contrast (Q-1431)
The text colour of every figure was composited against its pane. Glass layers were composited up the tree, taking the worse result of a white or a black base.

| Theme | Home / folders | Reports |
|---|---|---|
| Light | min **10.73 : 1** (orb "₹0" over the folder area) | min **16.78 : 1** |
| Dark | min **15.58 : 1** | min **15.04 : 1** (SAL-1 rows) |

- **Orb text on the frosted disc, from the theme tokens:**
  - light: #1E2A8A on #FFFFFF / #F5F3FF / #E6E0FA gives 11.98 / 10.92 / 9.36 : 1;
  - dark: #F1F5FF on #3B4870 / #18203D / #0E1328 gives 8.20 / 14.66 / 16.85 : 1.
- **Result:** every figure is ≥ 7 : 1.

## G. Narrow screens (Q-1436)
- **What was checked:** 320, 360 and 412 px × Small, Normal and Large text, on Home, the Money folder sheet and FIN-1. It is an automated bounds and overflow check of every figure, the orbs, the level labels and the company name.
- **Result:** **0** cut-offs after the screen settles.
- **One false alarm:** one reading taken during the screen's fade transition (360 / Small) flagged 2 elements. A settled re-check at 320, 340, 360, 380 and 412 px found nothing.
- **Screenshots:** home_320_small/normal/large, report_fin-1_320_*, folder_money_320_large.

## H. English throughout
`grep -rnP "[\x{0900}-\x{097F}]" app src app.json README.md qa/apui2/README.md` (in /app/mobile) finds nothing.

## I. Behaviour kept unchanged
- **API and limits:** API paths, the caching, the 429 single retry, and the 403, 409, 401 and offline handling are unchanged. There are no new server calls.
- **Pull-to-refresh:** it calls only the functions that already existed (the session `reload`; the report's `load(null)`).
- **Security:** the hidden PIN, link, lock, panic, unlink and wipes, FLAG_SECURE, the background shield and the 30-second re-PIN are not touched.
- **Approval:** the "Done ✓" overlay only shows on top of the approval change; the app still moves to the quiet cover exactly as before.

## J. Not verifiable here (needs an Android phone)
- **Blur and FLAG_SECURE:**
  - real `BlurView` on the bar and sheets on Android;
  - FLAG_SECURE and the recents shield (unchanged).
- **Touch gestures:**
  - the bulge pull together with the native ScrollView (`Gesture.Native` + Pan) on a touch screen;
  - sheet drag-to-close inside a `Modal` on Android;
  - swipe-to-unlink and the orb lean by touch (the web mouse drag works when moved at a normal speed).
- **Sheet morph:**
  - the origin uses `measureInWindow`; Android's translucent status bar may shift it by the status-bar height;
  - 60 fps of the morph on a real device.
- **Fonts and dates:**
  - Hermes `toLocaleString("en-IN")` during the count-up (the final text is always the server-formatted string);
  - the native date picker fallback.
- **Web preview only:** Reanimated warns that it uses linear easing.
