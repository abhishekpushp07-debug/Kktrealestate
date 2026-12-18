# Release 12.2.0

Served from `main` at `(this commit)` (tag **phase-release-12.2.0**). Health version 12.2.0.

12.2.0 = **SEC1 + SEC2 + TRF1R + LED1 + ACC1 + UPL1 + FLK1**, merged in that order.

## What changes for people

- **App KYC photos over 2 MB upload again (UPL1).** The app sends KYC files in 5 MB parts, as the server tells it to. But the server's early size check only gave 5 MB to the website's upload path, so the app's path got the 2 MB limit. As a result, every KYC photo over 2 MB from the app failed with "too large". Most camera photos are 2–4 MB. The app's exact upload-part path now gets the same 5 MB part limit; every other path keeps its limit. Proven with a real 4 MB file end to end; the stored file's checksum matches.
- **A direct "deny" can no longer slip away during an access save (ACC1).** Saving a person's access used to remove the old direct permissions before writing the new ones. For a moment, a permission check could miss a deny and allow something it shouldn't. Probe before the fix: 18 wrong allows (replica set) and 16 (standalone). After: 0 and 0. The save is now one unit of work where the database supports transactions, in a safe order everywhere: write new and changed permissions first, then roles, then remove what is no longer wanted.
- **Receipts and reports no longer see a booking's ledger blink empty (LED1).** Rebuilding a booking's ledger deleted its rows and then wrote them again; a reader in between saw nothing. On a receipt PDF that meant a different file now and then. On live (replica set, transactions) the rebuild is now one transaction, and readers see the old rows or the new rows, never none. Rebuilds also got faster.
- **Six bookings showed the wrong flat after a transfer or swap (TRF1R).** Their stored display (flat number, floor, type, areas, tower) is refreshed from the flat that now points at them. Prices and agreement figures are never touched. This runs as a startup migration under the migration lock, so **it also runs on live at the next deploy**, once. It logs counts only. On the preview copy it found exactly 6 (all Shree Ganesh Heights), repaired 6, and changed 0 on the second run. `BK-2627-3380` now shows `C-1103` and `BK-2627-3381` shows `C-1202`.
- **Owner-app security matrix (SEC2).** Every owner-app write route (40 live, 39 in the API document; `POST /panic` is live-only by design) was attacked by class: no device, revoked link, wrong project, missing right, missing or stale PIN, idempotency replays, oversized and chunked bodies, rate buckets, and so on. **637 probes, 0 failed, and no refused request wrote anything.** Each route also has a control: the same request without the attack, which must succeed, and all 37 do. The API document now says "else 401 PIN_REQUIRED" for cheque clear/bounce/reverse, like payment record.
- **SEC1:** accepted earlier (tag `phase-sec1`), shipped now.
- **PPH1 (preview only, no code):** project photos answered 503 on preview after a fork, because the preview's public address (ERP_PUBLIC_URL, test slot) was stale. Supabase's self-check failed and storage switched itself off. The owner updated the value; photos and documents read again. FORK_GUIDE §8 now says to update it after every fork.

## Declared limits (unchanged by choice)

- **Standalone rebuild gap (preview only).** The standalone preview database has no transactions. There, a reader can still see a booking's ledger empty for a moment during a rebuild. Live runs on a replica set and is covered. Proven: on standalone, 0 of 500 report pairs differed when quiet, and 165 of 500 differed during rebuilds, every one within that booking's own amounts. On a replica set: 0 and 0.
- **Customers are company-wide (website parity).** A person who works on one project may create and edit customers in the app, exactly as on the website. Backlog (launch track, WPF2/SaaS): review whether customer create/edit should follow project scope.

## Tests (FLK1) and how the gate was counted

- Four flaky tests were fixed at the root, test-only. The receipt test now uses its own booking. The connection matrix waits for the database to be quiet before each action (a 60 s cap is a fail) and measures once, with no retry. The a3 count check waits up to 20 s for the derived counts. The report pair waits for quiet and names the booking if it ever differs.
- A collision was found: concurrent test sessions shared one purge-scan file. Each session now has its own, and the purge guard is unchanged.
- **Gate:** 5 full runs on a standalone database plus 5 on a replica set, alone, on the final candidate `a195b345`. After each one, `test_phase3f_engine.py` also ran on its own. Rule: runs finished on an earlier candidate SHA would have kept counting for every file except the one that changed. What that meant here:
  - From 04c97264 (only test_phase_s1_templates.py changed after it), sa1, rs1, sa2 and their f3 alone runs were carried, for every file except that one.
  - On a195b345 ran rs2–rs5 and sa3–sa5 in full, test_phase_s1_templates.py alone 5 sa + 5 rs, and the f3 alone runs for those.
  - The last full sa + rs (sa5, rs5) are on the final SHA.
- Test-only fixes found by the gate: the f3 test's parametrize marks had slipped off (my edit). The s1 agreement test now picks its booking the TFX1 markable way (starting snapshot, Active, unsigned, not p5_first, lowest number) instead of "the newest unsigned booking". A grep found no other test that picks the first or newest booking and marks it via the old agreement action. Results: every counted run is clean except one: rs2 hit the a3 count-drift finding below. test_phase3f_engine.py alone passed 10/10 (80/80 each) and test_phase_s1_templates.py alone passed 10/10 (4/4 each).
- Memory (container limit 8 GiB): memwatch logged every 10 s; peak 8,192 (the limit, reached once, at 15:40, by the frontend build) MB, no OOM. The highest point is the suite's frontend build. Follow-up pocket MEM1: build the test the way the deploy does.

## Finding declared: block unit counts can drift (pre-existing; fixed next in CNT1)

- In rs2, one block's counts ended at hold −1 / available +1 against its flats.
- Cause: booking create checks that the flat is "Available or Hold", but computes the count change from the status it read before that check. If a status change flips Hold ↔ Available in between, the wrong bucket moves. Transfer/swap has the same pattern.
- **Pre-existing, proven both ways:**
  1. By probe on a fresh replica-set copy, with the same race in a loop where the writers flip only Hold ↔ Available: **main drifted in 14 of its first 15 loops, 8 of them with a negative count.**
  2. By code: candidate vs main on booking create's flat guard/delta path and `_move_flat` differs only by TRF1R moving `_flat_display` into `services/flat_display.py`; `counters.py`, `flat_status.py`, `after_commit.py`, `uow.py` and `inventory.py` are identical.
- Staff may see wrong Available/Hold numbers on a tower after busy moments. CNT1 (next) fixes it and repairs drifted blocks on live with a migration.

## Release checks

version 12.2.0 · owner_app_docs --check clean · OpenAPI regenerated · merge_check: SERVED == FRESH, FRONTEND == HEAD · tag phase-release-12.2.0 · OB2 off-box stamp 20261218T002818Z, restore-check clean (64 files, 200 refs, 0 missing, newest tag phase-release-12.2.0).

## Next

LOAN1 → 12.2.1: a loan's repayment schedule could be read empty while it was regenerated. 56 of 473 reads were empty before the fix, and 0 of 2,071 on standalone after it.
