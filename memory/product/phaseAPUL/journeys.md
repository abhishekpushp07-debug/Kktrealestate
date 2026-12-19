# Journeys: phase AP-UL

- id: JRN-1183
  steps: open the cover on a linked phone and look without touching
  expected: the deity picture, its name and a faint glass box about 1.5 inch tall near the bottom with a thin iridescent rim; nothing written; no "Link this phone"
- id: JRN-1184
  steps: hold the cover for 2 seconds and lift
  expected: no water (or only a faint rim shimmer); typing does nothing; the next hold starts from zero
- id: JRN-1185
  steps: hold for 3 seconds and keep holding
  expected: water flows into the box and fills it (about 1.5 s) with a glossy surface wave and small droplets; when full, the keyboard opens for the hidden PIN
- id: JRN-1186
  steps: hold past 3 seconds, lift when the box is half full
  expected: the water drains back smoothly; the next hold needs the full 3 seconds again
- id: JRN-1187
  steps: after a full box, type a wrong PIN; then hold again, fill, type the right PIN
  expected: the wrong PIN clears silently, the keyboard closes and the water drains; the right PIN opens Home
- id: JRN-1188
  steps: on an unlinked phone, hold 3 s until full
  expected: the link form opens with Company code, Email, PIN; "Send request" goes to /link with the email body; on a server without 12.2.4 a plain "Update needed on the server" message shows
- id: JRN-1189
  steps: swipe sideways through the covers, including during a hold
  expected: 7 deities incl. Shri Ram Darbar and Shri Hanuman (clean pictures, no taskbar or overlay); a swipe cancels the hold
- id: JRN-1190
  steps: turn on reduce-motion and hold 3 s
  expected: a calm plain fill without droplets; the same timings and rules
