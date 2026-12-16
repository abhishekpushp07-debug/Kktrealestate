# Journeys: phase BKA3c (API level)

- id: JRN-905
  steps: as the Owner's phone, unlock with the PIN, then within 2 minutes create a booking (a plan, a discount with a reason, a P5 split, a co-applicant, parking) with a new key
  expected: a booking equal to its website twin (number, ledger, demands, documents, audit via owner_app); the flat is Booked
- id: JRN-906
  steps: create without a PIN stamp, and with a stamp older than 2 minutes
  expected: 401 PIN_REQUIRED; nothing written
- id: JRN-907
  steps: repeat the same create with the same key; send it twice concurrently
  expected: one booking; the repeats return the first answer
- id: JRN-908
  steps: a phone and the website book the same flat at the same moment
  expected: exactly one booking; the loser gets "was just taken" (409)
- id: JRN-909
  steps: as a Sales phone without the P5 right, ask the price and create a booking with a P5 split
  expected: the same as the website wizard for that person (the split is visible and accepted)
- id: JRN-910
  steps: lock the company during a create (lab)
  expected: either the full booking or none; the numbers stay gap-free
- id: JRN-911
  steps: after app bookings, run FIN-1/2/3 and the Universal book
  expected: the same figures as the copy where the same bookings were made on the website
