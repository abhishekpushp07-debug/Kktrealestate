# Journeys: phase BKA-LIFE (API level)

- id: JRN-1020
  steps: as the Owner's phone, open a booking's cancellation preview, then with a fresh PIN cancel it with a new key
  expected: the same result as its website twin (booking Cancelled, flat released, ledger, refund due, documents, History via owner_app)
- id: JRN-1021
  steps: cancel without a PIN; with an old PIN; as Sales without `sales.booking.cancel`; as a one-project person on another project's booking
  expected: 401; 401; the website's 403; 404; nothing written
- id: JRN-1022
  steps: mark the agreement signed with a fresh PIN, then correct it; open the agreement and its revisions
  expected: the same as the website; reads equal the website for that person
- id: JRN-1023
  steps: raise an other-charges demand with a fresh PIN
  expected: the same demand, number and ledger as the website (Account only)
- id: JRN-1024
  steps: request a waiver (no PIN); approve one with a fresh PIN; reject one; cancel one (as the Owner)
  expected: each equals the website; the dues change only on approve
- id: JRN-1025
  steps: transfer a booking, swap two flats, complete a booking (each with a fresh PIN)
  expected: each equals its website twin, including flats, ledger, demands, documents and History
- id: JRN-1026
  steps: open the booking's refunds and the refunds list; pay a refund with a fresh PIN
  expected: equal to the website; the refund paid once; the number gap-free
- id: JRN-1027
  steps: a phone and the website cancel (or pay the refund of) the same booking at the same moment; replay the same key 10 times
  expected: one cancel / one payment; the replays return the first answer
- id: JRN-1028
  steps: lock the company during a transfer (lab); then try any lifecycle write
  expected: the whole transfer or none; then 409 with nothing written
- id: JRN-1029
  steps: after the app actions, run FIN-1/2/3 and the Universal book
  expected: the same as the copy where the website did the same actions
