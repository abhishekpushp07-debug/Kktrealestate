# Phase BK: Booking numbers without gaps

Version: phase-bk (built on phase-release-6)

## Goal
A booking number is given out only once the flat is secured and the booking is really saved. A booking that fails, for example because two staff booked the same flat at the same moment, never uses up a number. Every company's booking numbers then run 1, 2, 3… with no holes, the way receipt numbers already do.

Found by the Release-6 gate (2026-12-04): `POST /bookings` takes the number before the flat-claim transaction (bookings.py ~line 425). 3 bookings at once on one flat → 201/409/409, numbers 50 and 51 missing. The same code is live in Release 5. Receipts are not affected.

Owner decision (2026-12-04): "Yes, fix it first, then add the owner-app guide."

## Decisions (orchestrator)
- **Where it is built:** a separate copy of the code. `/app` stays frozen at `phase-release-6` until the owner confirms Release 6 is published. Then this pocket merges, followed by OA0, and both go into Release 7.
- **How the number is given out:** inside the same unit of work as the flat claim and the booking insert, after the flat claim succeeds, from the same per-company counter as today. If the unit of work aborts, the counter step is undone with it.
- **Existing numbers are never renumbered.** Numbers already printed on agreements, receipts and letters stay as they are, including old gaps. Only new bookings change.
- **Cancelled or transferred bookings keep their numbers.** A cancellation is not a gap.
- **Other number series:** check the other 12 shared number series for the same "number taken before the save is certain" pattern. Write down what is found. Fix only bookings in this pocket. Each other series found becomes its own later pocket.
- **Demo-story chronology test:** it checks KKT's own story only. Test companies made by testers no longer fail it. A tester-made "tscheck" company may be removed only with `tools/purge_tester.py` (archive first).

## Functional requirements
- REQ-1079 [event] When a booking is saved, the system shall give it the next booking number of its company only after the flat claim has succeeded inside the same unit of work.
- REQ-1080 [unwanted] If a booking fails because the flat is already taken, then the system shall return the existing "flat already booked" 409 message without using up a booking number.
- REQ-1081 [unwanted] If a booking fails for any other reason (validation, server error, aborted transaction), then the system shall leave the company's next booking number unchanged.
- REQ-1082 [always] Booking numbers shall stay unique within a company under any number of bookings saved at the same moment.
- REQ-1083 [always] Each company's booking numbers shall continue from that company's own last number, never from another company's counter.
- REQ-1084 [always] The system shall leave every existing booking's number unchanged, including existing gaps (interpreted).
- REQ-1085 [always] Booking number format, prefix and display on screens, PDFs, the agreement, the demand letter, the portal and history shall stay exactly as today.
- REQ-1086 [always] Receipt numbering shall stay exactly as today.
- REQ-1087 [always] KKT's figures, screens, PDFs and API answers shall show 0 differences against phase-release-6, apart from the booking-number allocation timing.
- REQ-1088 [always] The demo-story chronology check shall check the home company (KKT) only (interpreted).
- REQ-1089 [always] A written finding shall list, for each of the other 12 shared number series, whether a failed save can use up a number.

## Quality requirements
```
Q-213  Tag: Bookings.NumberGaps
       Scale: missing booking numbers after a race burst (N concurrent bookings, some on the same flat)
       Meter: scripted race on a scratch copy, 10 bursts × (20 different flats + 5 bookings on 1 flat), 2 companies at once
       Must: 0
       Plan: 0
Q-214  Tag: Bookings.Duplicates
       Scale: duplicate booking numbers within a company
       Meter: same race script + 50 concurrent saves on 50 different flats
       Must: 0
       Plan: 0
Q-215  Tag: Bookings.DoubleSale
       Scale: flats with more than one active booking after the race
       Meter: same race script
       Must: 0
       Plan: 0
Q-216  Tag: Bookings.SaveSpeed
       Scale: p95 ms for a booking save, vs phase-release-6
       Meter: 24 rounds on volume data, quiet machine
       Must: ≤ +10 %
       Plan: ≤ +3 %
Q-217  Tag: KKT.Unchanged
       Scale: differences in the KKT harness (384 responses incl. PDF text), FIN golden (396) and Q-96 checksum vs phase-release-6
       Meter: existing harness tools
       Must: 0
       Plan: 0
Q-218  Tag: Isolation.Proof
       Scale: cross-company leaks / 5xx in the MC3 isolation proof
       Meter: tools/isolation_proof.py
       Must: 0
       Plan: 0
```
