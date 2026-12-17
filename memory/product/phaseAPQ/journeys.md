# Journeys: phase AP-Q (P29)

- id: JRN-1111
  steps: as the Owner, open ZZ App Test 5's waivers and look at a waiver the Owner requested, and at one requested by accounts@kkt.in
  expected: Approve is greyed out with the website's words on the Owner's own request; it is active on the other
- id: JRN-1112
  steps: on ZZ App Test 8 (if made by --p28b), mark the agreement signed with the PIN, then correct the date; on a p5_first booking open the Actions sheet
  expected: the website's agreement read shows the same dates and the revision; the p5_first booking shows AGR1's reason with no button
- id: JRN-1113
  steps: open ZZ App Test 6 and 7 after release 12.1.2
  expected: each booking's flat label equals the flat that points at it on the website
- id: JRN-1114
  steps: cold start → unlock → Home → Sales grid → bookings list → 3 bookings → one lifecycle form, at human speed, 3 times, with the network log on
  expected: 0 answers 429; no duplicate call in flight for the same URL + params; fewer calls in the first 5 s than before
- id: JRN-1115
  steps: open the booking wizard by a direct link (not from the grid) and go to Confirm without pressing Confirm
  expected: the "Flat" line shows the flat's number, the same as when opened from the grid
- id: JRN-1116
  steps: visit every screen and sheet at 360, 390 and 412 px
  expected: no overlap or cut-off text; tap targets ≥ 44 px; body contrast ≥ 4.5:1; icon-only buttons have labels
- id: JRN-1117
  steps: force offline, empty and refused states on every screen
  expected: each shows a plain-English loading, empty, error or offline state; no blank screen; no raw code
- id: JRN-1118
  steps: open /app/mobile/qa/PHONE_CHECKLIST.md
  expected: it covers the screenshot block, recent-apps cover, native PDF open/share, camera/gallery KYC, background lock, panic unlink, 4G speed, the back button and the install-over-older-APK rule, each with steps, the expected result and a tick box, in plain English
