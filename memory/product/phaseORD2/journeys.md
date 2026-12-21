# Journeys: phase ORD2 + CLN1

- id: JRN-1246
  steps: read memory/qa/phaseORD2/ord2_report.md
  expected: the count of bookings with 2+ open same-due-date bills, the per-bill difference vs the ledger FIFO, the candidate rule and its exact FIN golden diff; no app change made
- id: JRN-1247
  steps: after CLN1, search preview for "tscheck", lab towers and test-lineage bookings
  expected: none left, or each listed with its reason; a dump of preview from before CLN1 exists on- and off-box
- id: JRN-1248
  steps: compare FIN-1/FIN-2 company totals and tieout before vs after CLN1
  expected: equal except the removed test rows (listed); tieout as before
- id: JRN-1249
  steps: open the missing-PIN list
  expected: names and roles of active Owner-app people without a PIN on preview; no secrets
