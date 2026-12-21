# Journeys: phase AP-UI7

- id: JRN-1215
  steps: unlock, open Money, open a report and apply it (Night, 390 px)
  expected: the first totals figure sits in one wide glass card: its label left, the figure large on the right, slow silk light ribbons in the section colour; the value and label are exactly the ones 1.0.2 showed; the other totals and the result cards look as in AP-UI6
- id: JRN-1216
  steps: the same report in Day
  expected: the same headline card on the light background; every text readable (≥ 4.5:1)
- id: JRN-1217
  steps: open a report on a slow connection
  expected: glass skeleton rows with three breathing dots while it loads; no bare spinner; then the figures fade and rise in once, never counting through other numbers
- id: JRN-1218
  steps: open the link screen while it checks the server (slow connection)
  expected: the glass skeleton / breathing dots instead of a bare spinner; the link form and its rules unchanged
- id: JRN-1219
  steps: look at Home's "Updated hh:mm" line for a few seconds
  expected: the small dot breathes; the time text is unchanged
- id: JRN-1220
  steps: do something that shows a toast today (e.g. save or copy where the app already shows one)
  expected: a glass toast slides in with the same text as 1.0.2 and leaves after the same time; two quick toasts stack; no new Undo/Open button
- id: JRN-1221
  steps: complete an action whose button already ends in success (on the lab booking, preview only)
  expected: the button shows a short "✓" morph, then the same next step as 1.0.2
- id: JRN-1222
  steps: press and release a Home folder tile, a pill and a button
  expected: each squishes softly and springs back; on a phone, opening a folder gives one light haptic tick
- id: JRN-1223
  steps: in a report filter sheet, change the segmented choice
  expected: the lens drop glides (AP-UI6) and the phone gives one light haptic tick
- id: JRN-1224
  steps: switch to Day and look at Settings, the booking search and a report filter sheet
  expected: pills, buttons, segmented controls, toggles and search fields are white liquid glass with a soft shadow; the primary action is a glowing blue-violet pill that tilts slightly while pressed; a search with text shows a glass ✕ that clears it
- id: JRN-1225
  steps: long-press each icon-only button on Home, a report and a booking
  expected: its name appears in a small glass pill for about 1.5 s and fades; nothing else happens
- id: JRN-1226
  steps: tap the same icon-only buttons
  expected: each does exactly what it did in 1.0.2 (same screen, same sheet, same action)
- id: JRN-1227
  steps: open the filters with checkboxes and the Actions sheet / menus
  expected: glass checkboxes with a glossy spring check; dark glass menus with a band under the pressed item; same items, same order
- id: JRN-1228
  steps: look at the Home Downloads card at 360, 390 and 412 px
  expected: the whole line "Prepare a book" is visible; nothing ends in "…"
- id: JRN-1229
  steps: visit every screen at 360, 390 and 412 px in Day and Night
  expected: no meaningful text ends in "…"; figures keep the AP-RC no-squeeze rules (interpreted for list-row names: one line allowed only if the full name is one tap away)
- id: JRN-1230
  steps: turn on reduce-motion and open Home and a report
  expected: the same look, all still: no ribbons moving, no shimmer, no squish, no rise
- id: JRN-1231
  steps: scroll Home and a long report quickly
  expected: smooth: frame drop ≤ 5 %; off-screen animations paused
- id: JRN-1232
  steps: open the same report 10 times on 1.0.2 and on 1.0.3
  expected: the median time to the first figure on 1.0.3 is no more than 5 % slower
- id: JRN-1233
  steps: compare Home, the report cards, a flat card and a booking with the website and with 1.0.2
  expected: identical figures, rows, order and actions; P5 only for P5 users; the same network calls
- id: JRN-1234
  steps: open the cover, hold 3 s, let the water fill, type the PIN
  expected: exactly the AP-UL behaviour; the PIN entry stays invisible (no box, no dots, no digits); wrong PIN and 20 s idle drain as before
- id: JRN-1235
  steps: read the app's package list and the build size diff
  expected: no new library or native module; JS + assets growth ≤ 150 KB; version 1.0.3 / versionCode 4; package in.bharat.hindu; no KKT logo or company name added to the app
