# Phase A2X: CUS-1 vs customer statement, the test made exact (tests only)

- Version: phase-a2x (branch `a2x` from phase-release-8; tests only; merged into main only in the R9 batch)
- Diagnosis: [../../qa/phaseA2X/a2x_diagnosis.md](../../qa/phaseA2X/a2x_diagnosis.md)

## Goal
The test `test_cus1_timeline_drill_is_the_statement` fails at random. It picks "the first billed customer". When that customer has a cancelled booking that kept money (forfeiture or deduction), CUS-1 leaves the booking out, because the documented Powerful rule is "live bookings by default". The customer statement counts it. Both engines behave as written; the test compared two different booking sets. A2X makes the test compare like with like, and adds a fixed test that locks the documented rule. **No product change.**

## Decision (orchestrator, owner's full authority; diamond rule)
- **Option (A) chosen.** The rule "Powerful reports = live bookings by default; tick Statuses to include Cancelled" stays exactly as in Release 8.
  - Reason: it is the documented, shipped rule. Changing CUS-1 totals (C) or splitting card vs drill (B) would change figures the owner already uses, and would break the FIN-1/CUS-1 ties.
  - The live-like copy shows 0 customers affected today.
- Kept as a question for the owner's next visit (not blocking): "Customer 360 should also show the money kept on a cancelled booking as a separate line, for example 'Cancelled bookings se rakha: ₹X'?" If he says yes, that becomes a separate website-first pocket.
- OA3a CUS-1 reuses the same engine, so the owner app follows the same rule. The OA3a CUS-1 commit may proceed once phase-a2x is tagged.

## Functional requirements
- REQ-1350 [always] The flaky test shall compare the CUS-1 drill with the customer statement over the same set of bookings.
- REQ-1351 [state] While a customer has an active booking plus a cancelled booking that kept money, CUS-1 with default filters shall show billed = statement total − the retained amount.
- REQ-1352 [event] When the user ticks Statuses = Live + Cancelled in CUS-1, CUS-1 billed shall equal the customer statement total.
- REQ-1353 [always] Every application file, screen and figure shall stay exactly as in Release 8.

## Quality requirements
```
Q-309  Tag: A2X.Determinism
       Scale: failures of the CUS-1 statement tests across runs and orders
       Meter: the test files × 20 runs in random orders (pytest-randomly-style seeds) + the full suites 4×1 sa + rs + shuffled seed 9
       Must: 0
       Plan: 0
```
