# Journeys: phase REF1

- id: JRN-1250
  steps: on the fixture, cancel a booking, raise one refund, pay it in 2 parts; open Universal (company, finance, towers, advances sections), the classic Cancellations report, the owner app UNI-BOOK and the xlsx exports
  expected: refund owed ₹0 and refund paid = the full refund everywhere, on plain and reversed reads
- id: JRN-1251
  steps: a booking with one Pending refund
  expected: refund owed = the refund amount everywhere
- id: JRN-1252
  steps: a booking with two non-Paid refunds
  expected: the status follows the written rule (latest by created time, ties by refund number) on every read order
- id: JRN-1253
  steps: create more rows than each old cap (cancellations > 500, leads > 5000, plan assignments > 500, a project with > 20000 flats or the documented page size) and open each list
  expected: every row is reachable; where a page size applies, the screen says "showing N of M" and sorting happens before the cut
- id: JRN-1254
  steps: compare FIN golden + Universal 12.2.11 vs 12.2.12
  expected: differences only on split/multiple-refund bookings and capped lists, each listed with its cause; 0 other differences
