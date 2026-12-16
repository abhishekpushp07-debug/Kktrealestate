# Journeys: phase AP-PY (app)

- id: JRN-1070
  steps: open a booking → Record payment; choose NEFT, bank, reference, amount, date; watch the allocation preview
  expected: the preview equals the server's; the date can't be before the booking date
- id: JRN-1071
  steps: save with the PIN; tap twice
  expected: one receipt; "Received ✓" + its number; the receipt PDF opens
- id: JRN-1072
  steps: send without a reference; with a wrong share; with a date before the booking
  expected: the website's reasons in plain words; the form kept; nothing saved
- id: JRN-1073
  steps: drop the network right after save; restore it
  expected: "Checking…", then the true result; never a second payment
- id: JRN-1074
  steps: record a cheque (pending); clear it; record another; bounce it with a reason
  expected: the states equal the website's
- id: JRN-1075
  steps: lock the company mid-form and mid-save
  expected: the curtain; the form wiped; the server all or nothing
- id: JRN-1076
  steps: view the form and cheques in Pearl, Night and Glass; narrow and tablet; reduce-motion
  expected: readable; the approved look
