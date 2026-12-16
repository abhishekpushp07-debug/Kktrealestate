# Journeys: phase AP-BL (app)

- id: JRN-1060
  steps: open Bookings; search a customer; filter by status; scroll to the end
  expected: the same bookings as the website for this person; pages load smoothly
- id: JRN-1061
  steps: open a booking with payments
  expected: header, plan timeline, ledger, demands and documents equal the website
- id: JRN-1062
  steps: open a document from the booking
  expected: the PDF opens; Share works
- id: JRN-1063
  steps: as the NoP5 fixture, open the list and a booking with a P5 split
  expected: no cash band; no P5 or cash words anywhere
- id: JRN-1064
  steps: from a report, tap a drill row that names a booking
  expected: that booking opens
- id: JRN-1065
  steps: lock the company on the detail screen
  expected: the curtain; nothing left in memory
