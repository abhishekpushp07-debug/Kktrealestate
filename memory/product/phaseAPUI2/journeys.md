# Journeys: phase AP-UI2

superseded: [JRN-830, JRN-831] (the AP-UI look; the cover's title language changes to English)

- id: JRN-834
  steps: open the app unlinked; swipe through all 5 deities, light and dark device setting
  expected: only the picture, its English name ("Mahadev", "Shri Vishnu", "Shri Krishna", "Shri Ram", "Maa Durga"), page dots and small "Link this phone"; no Hindi text, no glass panels, no boxes
- id: JRN-835
  steps: tap "Link this phone"; enter company code, phone and PIN; submit; owner approves on the website
  expected: the PIN shows in 6 boxes; the waiting screen shows the scan ring and "Waiting for the owner to approve…"; after approval a "Done ✓" pill appears, then the cover
- id: JRN-836
  steps: on the linked cover type the right PIN
  expected: Home opens with "Good morning/afternoon/evening, <first name>", company name, live dot "Updated hh:mm", 4 ring orbs, the 2×2 grid Money / Sales / Stock / Books with report counts, the "Today" card and the floating bottom bar; all text in English
- id: JRN-837
  steps: on Home compare each orb, folder headline and Today figure with the API for the same moment
  expected: 0 differences; an orb whose ratio can't be computed shows a full ring and the plain figure, no %
- id: JRN-838
  steps: tap Money; drag the sheet down; tap Stock; open a report
  expected: the card morphs open into a sheet listing its reports; dragging down closes it; the report opens
- id: JRN-839
  steps: tap the centre orb; swipe the carousel; tap a report
  expected: a sheet with all 10 reports in a cover-flow carousel with segment progress; the tapped report opens
- id: JRN-840
  steps: on the bottom bar tap Home, Money, Sales, Settings
  expected: each opens its screen; the glowing pill moves to the active tab; the bar floats on every inside screen
- id: JRN-841
  steps: open FIN-1; switch level Company → Tower → Flat; add a project filter, then remove its chip
  expected: the segmented pill slides; chips show with ×; removing the chip reloads without the filter; figures equal the API
- id: JRN-842
  steps: open FIN-1 and set the as-of date; open Cash-day and step the day with − / +; open History and go to page 2
  expected: a wheel date picker in a sheet (native picker only as fallback); the stepper changes the day with a glowing value; the step track moves to page 2; figures equal the API
- id: JRN-843
  steps: open any report while it loads; pull down to refresh on Home and a report
  expected: skeleton tiles while loading; the bulge pull indicator and the radar sweep on the centre orb while refreshing; a glass toast "✓ matches website" or the refresh result
- id: JRN-844
  steps: force a 429 and go offline (as in AP2)
  expected: the same AP2 messages, now in English, in a glass toast or bar; cached figures stay readable; the live dot turns amber
- id: JRN-845
  steps: Settings: pick System, Light, Dark; flip the theme with the pull cord on Home; reopen the app
  expected: the theme applies at once and is remembered; the pull cord flips Light/Dark
- id: JRN-846
  steps: Settings: move the text size to Small, Normal, Large; view Home and FIN-1 at 320, 360 and 412 px
  expected: text resizes; no cut-off or overlap; long figures show the short form with the full figure on long-press
- id: JRN-847
  steps: turn on "Reduce motion in app" (then the OS setting instead); repeat folder open, tab switch, cover swipe
  expected: fades only; everything still works
- id: JRN-848
  steps: Settings: swipe the unlink control
  expected: the existing unlink confirmation appears; cancel keeps the link; confirm unlinks as in AP1
- id: JRN-849
  steps: lock the company (Emergency Lock) while Home is open; then unlock
  expected: as in AP1: cached data wiped, the cover shows; after unlock the right PIN opens Home again
- id: JRN-850
  steps: scan every inside screen in both themes
  expected: every figure on a pane with contrast ≥ 4.5:1; no Devanagari text anywhere in the app (report names and labels come from the server in English)
