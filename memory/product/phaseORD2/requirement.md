# Phase ORD2 + CLN1: FIN-3 same-due-date allocation (diagnose first) + preview test-data cleanup

- Builder: web_app_dev. Release only if ORD2 ships a change (12.2.8); CLN1 is preview-data housekeeping with no code.

## ORD2 (diagnose first; no app change in this step)
- From 12.2.7: FIN-3 allocates receipts across bills that share the same due date in database read order (stable so far, but no rule fixes it). The per-bill open amounts and a debtor's oldest_bill can therefore depend on read order; totals never change.
- Measure on a fresh preview copy: how many bookings have 2+ open bills with the same due date; for those, compare FIN-3's per-bill allocation with the ledger's own FIFO order (the order the ledger/receipt allocation uses, e.g. bill number); count bookings where they differ and by how much (₹ moved between bills, never between bookings).
- Write the finding with the candidate rule (interpreted: same as the ledger FIFO, e.g. due date then bill number) and the exact FIN golden differences it would cause. Stop there and report; the orchestrator decides whether it ships.

## CLN1 (preview only)
- Remove the leftover test tower "tscheck-a6 Tower" and any other test-lineage records (tscheck-*/lab_plan/test fixtures created by testers) from the PREVIEW database only, after a full mongodump of preview kept on /var/lib/kkt_lab + an off-box copy; never production (no access anyway).
- Use the app's own soft-delete/archive paths where they exist, so ledgers stay consistent; anything with receipts/ledger lines is listed, not hard-deleted, unless the app's own cancel/void path can remove it cleanly.
- Produce a plain list for the owner of active people with Owner-app access who have no PIN set (preview copy; names + roles only, no secrets).
- Proof: before/after counts, tieout 581/581 (or the same rows as before with reasons), FIN-1/2 company totals equal before/after except removed test rows (listed).

## Functional requirements
- REQ-1863 [always] The ORD2 report shall give the count of affected bookings and the ₹ moved between bills under the candidate rule.
- REQ-1864 [always] After CLN1 the preview shall hold no tscheck-*/lab test tower or test-lineage booking, except ones listed with a reason.
- REQ-1865 [always] CLN1 shall change no non-test record.

## Quality requirements
```
Q-1735  Tag: CLN.Safe
        Scale: non-test records changed by CLN1
        Meter: before/after dump diff filtered to non-test lineage
        Must: 0
        Plan: 0
```
