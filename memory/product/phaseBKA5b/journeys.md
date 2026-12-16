# Journeys: phase BKA5b (API level)

- id: JRN-990
  steps: as the Owner's phone, open a booking's receipt, demand letter, statement, cost sheet and allotment
  expected: each PDF has the same text and pages as the website's for the Owner
- id: JRN-991
  steps: as Sales without the P5 right, open the statement and cost sheet of a booking with a P5 split
  expected: exactly what the website gives that person; no extra P5 text
- id: JRN-992
  steps: as Sales without `finance.ledger.export`, ask for a statement; as a one-project person, ask for another project's allotment
  expected: the website's 403; 404; no file
- id: JRN-993
  steps: take a file link and fetch it from another phone, from another company's phone, and after 2 minutes
  expected: refused each time; no bytes
- id: JRN-994
  steps: lock the company (lab), ask for any document; unlock and ask again
  expected: 409; then the document
- id: JRN-995
  steps: share an allotment for the customer; send the same share again with the same key; open the link; open it after 15 minutes
  expected: one share link (the website's own); the PDF opens; after 15 minutes it is refused as on the website
- id: JRN-996
  steps: open the document register, then download one document
  expected: the website's list for that person; the same file
