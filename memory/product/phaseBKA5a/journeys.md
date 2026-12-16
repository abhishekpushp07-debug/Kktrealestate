# Journeys: phase BKA5a (API level)

- id: JRN-950
  steps: as the Owner's phone, unlock with the PIN, preview the allocation, then within 2 minutes record an NEFT payment (bank + reference) with a new key
  expected: a receipt equal to its website twin (number, allocation, ledger, dues, audit via owner_app)
- id: JRN-951
  steps: record a CASH payment as a person with the P5 right, and the same as a Sales person without it
  expected: each gets exactly what the website gives that person (the P5 share recorded / the website's refusal)
- id: JRN-952
  steps: record without a PIN stamp, and with one older than 2 minutes
  expected: 401 PIN_REQUIRED; nothing written
- id: JRN-953
  steps: send a non-cash payment without a bank or reference; one dated before the booking; one with a wrong share
  expected: the website's exact errors; nothing written; no receipt number used
- id: JRN-954
  steps: repeat the same payment with the same key; send it twice at once
  expected: one receipt; the repeats return the first answer
- id: JRN-955
  steps: a phone and the website pay the same booking at the same moment
  expected: the same outcome as two website payments; no double allocation; receipt numbers gap-free
- id: JRN-956
  steps: record a pending cheque, then clear it; another, then bounce it; a third, then reverse it (each with a fresh stamp)
  expected: the same states, ledger and audit as the website
- id: JRN-957
  steps: lock the company during a payment (lab); then try a payment while locked
  expected: the whole payment or none; then 409 with nothing written
- id: JRN-958
  steps: open payments list, detail, demands, summary and cheques-in-hand as Owner, Accounts, Sales and a one-project person
  expected: each equals the website's answer for that person; another project's payment gives 404
- id: JRN-959
  steps: after the app payments, run FIN-1/2/3 and the Universal book
  expected: the same figures as the copy where the same payments were made on the website
