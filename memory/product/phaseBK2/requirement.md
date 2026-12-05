# Phase BK2: Demand, credit note and site visit numbers without gaps

- Version: phase-bk2 (built on phase-release-7, in a separate copy until Release 7 is published)

## Goal
Three more printed number series stop losing numbers when a save is refused or loses a race: demands (bills), credit notes and site visits. Each uses the proven receipt/booking pattern, in which the saved row is itself the allocation, with a unique index and retry. Numbers then run 1, 2, 3… for every company.

Source: /app/memory/qa/phaseBK/number_series_finding.md (rows 4, 5, 6). The owner gave full authority on 2026-12-04; this follows from his approval of the booking fix.

## Decisions (orchestrator)
- **Demand:** two raises of the same instalment at once give exactly one demand, and the loser uses no number. This covers both the single and the bulk path in dues_engine. The server-error-only paths (demand_register, agreement, ledger) move to the same pattern only if it is the same helper, with no extra risk; otherwise they are listed and left alone.
- **Credit note:** the number is taken only after the approve guard succeeds, inside the same unit of work.
- **Site visit:** the slot is checked and claimed before a number is taken. A full slot (409 SLOT_FULL) uses no number. The demo/test generator path is left alone.
- **Not touched in this pocket:** project code (a suggestion field), and the server-error-only series (customer, lead, refund, waiver, service request). They stay on the backlog.
- **Never renumbered:** existing numbers and existing gaps stay as they are. The format, prefix and display stay exactly the same.
- **Same rules as phase-bk:** built in /root, lab DB only, merged only after the owner publishes Release 7.

## Functional requirements
- REQ-1123 [unwanted] If two raises of the same instalment happen at once, then the system shall save exactly one demand and the losing raise shall use no demand number.
- REQ-1124 [unwanted] If a bulk demand run hits an instalment that already has its demand, then the system shall skip it without using a demand number.
- REQ-1125 [unwanted] If a waiver is decided by someone else before an approval completes, then the approval shall return the existing 409 without using a credit-note number.
- REQ-1126 [unwanted] If a site-visit slot is full, then the system shall return the existing 409 SLOT_FULL without using a visit number.
- REQ-1127 [always] Demand, credit-note and visit numbers shall stay unique within a company under concurrent saves.
- REQ-1128 [always] Each company's series shall continue from that company's own counter.
- REQ-1129 [always] Existing demand, credit-note and visit numbers, including old gaps, shall stay unchanged (interpreted).
- REQ-1130 [always] Number format, prefix and display on screens, PDFs, e-mails, the portal and history shall stay exactly as today.
- REQ-1131 [always] Receipt, tax-invoice, P5-receipt and booking numbering shall stay exactly as in phase-release-7.
- REQ-1132 [always] KKT's figures, screens, PDFs and API answers shall show 0 differences against phase-release-7, apart from allocation timing.

## Quality requirements
```
Q-229  Tag: Numbers.Gaps
       Scale: missing numbers per series after race bursts
       Meter: scratch copy, per series 10 bursts (demand: 5 raises of one instalment + 20 different; credit note: 5 approvals racing a decide + 10 normal; visit: 5 bookings on a 1-slot + 20 open), 2 companies at once
       Must: 0
       Plan: 0
Q-230  Tag: Numbers.Duplicates
       Scale: duplicate numbers per series within a company
       Meter: same scripts + 50 concurrent normal saves per series
       Must: 0
       Plan: 0
Q-231  Tag: Numbers.Correctness
       Scale: instalments with ≠1 demand, waivers with ≠1 credit note when approved, slots over capacity
       Meter: same scripts
       Must: 0
       Plan: 0
Q-232  Tag: Speed.Saves
       Scale: p95 ms of demand raise, waiver approve, visit book vs phase-release-7 (interleaved, 3 runs)
       Meter: lab speed run
       Must: ≤ +10 % in at least 2 of 3 runs
       Plan: ≤ +3 %
Q-233  Tag: KKT.Unchanged
       Scale: differences in KKT harness 384, FIN 396 (with control), Q-96 vs phase-release-7
       Meter: existing tools
       Must: 0
       Plan: 0
Q-234  Tag: Isolation.Proof
       Scale: leaks / 5xx in tools/isolation_proof.py
       Meter: existing tool
       Must: 0
       Plan: 0
```
