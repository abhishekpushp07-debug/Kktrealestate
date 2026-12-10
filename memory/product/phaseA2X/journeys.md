# Phase A2X journeys

- id: JRN-789
  steps: in a test company, make a customer with one active booking and one cancelled booking that kept ₹20,000 (forfeiture); open CUS-1 with default filters, open that customer's drill and open the customer statement
  expected: CUS-1 billed = drill = statement total − ₹20,000; the cancelled booking is not in the CUS-1 rows

- id: JRN-790
  steps: same customer; in CUS-1 tick Statuses = Live + Cancelled
  expected: CUS-1 billed = the statement total exactly (the ₹20,000 is included)

- id: JRN-791
  steps: run the reworked test_cus1_timeline_drill_is_the_statement 20 times in random orders, including the BK3 shuffled seed-9 order, on R8 code and on bk3
  expected: 20/20 pass on both; the test never skips or xfails; it still fails if the drill and statement differ on the same booking set (shown once by a deliberate local mutation, then reverted)

- id: JRN-792
  steps: git diff --stat phase-release-8..phase-a2x; full suites sa + rs + shuffled
  expected: only backend/tests/ and memory/ paths changed; 0 failures; tag phase-a2x; the bundle is refreshed
