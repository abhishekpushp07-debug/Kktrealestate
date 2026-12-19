# Journeys: phase AP-RC

- id: JRN-1191
  steps: open FIN-1, apply Project = Ganesh Green Villas, level Tower; scroll to the result cards on a 360 px phone
  expected: each tower card has a bold name, then titled segments (e.g. Deal · Billing · Received · Due) with one field per line, values right-aligned and in full; nothing cut or shrunk; dividers between segments
- id: JRN-1192
  steps: repeat for every report in the catalog at its deepest level (company → customer where it exists), Light and Dark
  expected: the same segmented layout; long names wrap; status chips don't squeeze the name
- id: JRN-1193
  steps: set Settings → text size Large and open the same cards
  expected: the cards grow taller; no figure is cut, ellipsised or auto-shrunk
- id: JRN-1194
  steps: compare the cards' figures with the website and with the app before this pocket
  expected: identical figures and row order; P5 lines only for P5 users
- id: JRN-1195
  steps: look at the totals tiles on FIN-1 at 360 px
  expected: a long label wraps to 2 lines; a figure that can't fit in half width makes its tile full width; nothing cut
