# Phase BK2 journeys: demand, credit note, site visit numbers

- id: JRN-624
  steps: Two staff raise the demand for the same instalment of one booking at the same moment.
  expected: Exactly one demand exists for that instalment, with the next demand number N. The next demand raised anywhere in the company gets N+1.

- id: JRN-625
  steps: Run a bulk demand raise that includes instalments already raised, alongside a normal raise.
  expected: Already-raised instalments are skipped. The new demands get consecutive numbers with no hole.

- id: JRN-626
  steps: One person approves a waiver while another rejects or approves the same waiver at the same moment.
  expected: One decision wins. The other gets the existing 409 message. If the approval won, exactly one credit note with the next number exists; otherwise no credit-note number is used. The next credit note gets the expected next number.

- id: JRN-627
  steps: Five people book the last free place in one site-visit slot at once.
  expected: One visit saves with the next visit number. Four get the existing SLOT_FULL message. The next visit booked anywhere gets the next number with no hole, and the slot is not over capacity.

- id: JRN-628
  steps: Two companies run all three races at the same time.
  expected: Each company's three series continue from their own counters with no gaps and no duplicates.

- id: JRN-629
  steps: Open KKT's existing demands, credit notes and visits, and a demand PDF, a credit-note PDF and a visit confirmation.
  expected: Every existing number, including old gaps, and its format is exactly as before.

- id: JRN-630
  steps: Save a receipt, a tax invoice, a P5 receipt and a booking after BK2.
  expected: Their numbering behaves exactly as in phase-release-7.

- id: JRN-631
  steps: Compare the KKT harness, FIN (with control) and Q-96 against phase-release-7, and run the isolation proof.
  expected: 0 differences, 0 leaks, 0 5xx.
