# Journeys: phase AP-BK (app)

- id: JRN-1050
  steps: from a flat card tap "Book this flat"; search an existing customer, then start a new one and type a phone that already exists
  expected: the duplicate warning shows while typing; the existing one can be picked
- id: JRN-1051
  steps: create a new customer with a co-applicant and a dummy KYC photo (camera or gallery)
  expected: the upload shows progress; a failed upload can retry; the customer equals the website's record
- id: JRN-1052
  steps: on Price & Plan, change the agreed price below list, pick a plan, attach parking, set the broker, sales person and date
  expected: a discount reason is required; the schedule and breakdown update and equal the server's
- id: JRN-1053
  steps: as a Sales person without P5, go through the wizard
  expected: no P5/cash field or figure anywhere
- id: JRN-1054
  steps: on Confirm, enter the PIN and confirm; tap twice fast
  expected: one booking; "Booked ✓" with its number; "Open allotment PDF" opens the PDF
- id: JRN-1055
  steps: confirm on a flat another phone or the website just booked (invalid/refusal method)
  expected: "This flat was just taken"; back to the grid; nothing created
- id: JRN-1056
  steps: drop the network right after confirm; restore it
  expected: "Checking…", then the true result; never a second booking
- id: JRN-1057
  steps: lock the company mid-wizard and mid-create
  expected: the curtain; the draft wiped; the server all or nothing
- id: JRN-1058
  steps: view all 3 steps in Pearl, Night and Glass; narrow and tablet; reduce-motion
  expected: readable; the approved look
