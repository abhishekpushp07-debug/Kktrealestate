# Phase BK3: Gap-free numbering for the 5 "server-error-only" series

- Version: phase-bk3 (branch `bk3` from phase-release-8; merged into main only after the owner confirms Release 8 is published, then the R9 gate)
- Parent: phaseBK/ (the finding: qa/phaseBK/number_series_finding.md) and phaseBK2/ (REQ-1123…1130, services/gapless.py)

## Goal
BK2 made demand, credit-note and site-visit numbers gap-free, using services/gapless.py: the insert is the allocation, behind a unique (number, company) index, with the next number tried after a clash.

Five series still take the number first (counter `$inc`) and insert afterwards. So a server crash or a DB error in that short window burns a number:

| # | Series | Where |
|---|---|---|
| 1 | Customer code (`customer_code`) | `routers/customers.py` create, and lead conversion in `routers/leads.py` |
| 2 | Lead (`lead_number`) | `routers/leads.py`, `routers/public.py`, `routers/visits.py`, and the walk-in lead in `routers/bookings.py` |
| 3 | Refund (`refund_number`) | `services/money_ops.py` (forfeit and refund) |
| 4 | Waiver (`waiver_number`) | `routers/waivers.py` / `services/waivers.py` |
| 5 | Service request (`service_request_number`) | `routers/portal.py` |

The line numbers are in the finding file and must be re-checked on phase-release-8.

The owner wants an auditable, gap-free system (the CA audit), so all five go through the same proven gapless path. Project code stays out: it is a suggestion field, not a printed series.

## Behaviour
1. **Same mechanism as BK2.** Each series uses `services/gapless.py` (`insert` / `set_on` / `assign`, whichever fits that call site), with a unique (number field, company) index, so a failed or refused save never consumes a number. No new mechanism.
   - Simplicity first: one small series definition per kind, reusing the class.
2. **Format unchanged:** number format, prefix, padding, FY and display (screens, PDFs, e-mails, the portal, history, exports) stay exactly as today.
3. **Old numbers unchanged:** existing numbers, including old gaps, stay as they are. Each company continues from its own counter (a `$max` backstop, as in BK2).
4. **Concurrent saves:** numbers stay unique within a company, and each company's series is independent.
5. **Indexes:** a new unique index is created only where none exists. First prove that no live-like data has duplicates (use the kkt_r5_src copy plus the volume copy). If duplicates exist, STOP that series, list them in the report and move to the next series. Never rename old data.
6. **Call sites:** every call site is listed in the finding. Each one moves to the gapless path, with proof (grep) that no `next_number`/`generate_number` call is left for these 5 series.

## Decisions (orchestrator)
- **Branch and files:**
  - branch `bk3` from phase-release-8, worktree /root/bk3wt;
  - only the listed call-site files, `services/gapless.py` (only if a tiny addition is truly needed), and the index setup in the place BK2 used;
  - tests: `backend/tests/test_bk3_numbering.py`.
- **Tests first:** for each series, a forced failure between "number taken" and "row saved" burns a number on phase-release-8 (FAIL) and burns none on bk3 (PASS). Plus a 20-way concurrent create (unique, no gaps), and the per-company independence check.
- **Gates (lab, never the preview):**
  - the full suites 4×1 sa + rs + 1 shuffled;
  - the KKT harness 384 + FIN 396 vs phase-release-8 (expected 0 value differences; only the new rows' numbers, which are next-in-line);
  - isolation 0 leaks;
  - the live-like boot on kkt_r5_src (expected writes = the new unique indexes only; no renumbering);
  - speed interleaved ×3 on the create paths (p95 within 3 %);
  - static gates; LOC/branches ±.
- **No merge to main yet:** see FORK_GUIDE "AFTER RELEASE 8". Tag `phase-bk3`, write the report and refresh the bundle (branches included).

## Functional requirements
- REQ-1321 [unwanted] If a customer, lead, refund, waiver or service-request save fails after its number is chosen, then the system shall not consume that number.
- REQ-1322 [always] Customer codes, lead, refund, waiver and service-request numbers shall stay unique within a company under concurrent saves.
- REQ-1323 [always] Each company's series shall continue from that company's own counter.
- REQ-1324 [always] Existing numbers in these 5 series, including old gaps, shall stay unchanged.
- REQ-1325 [always] Number format, prefix and display everywhere shall stay exactly as today.
- REQ-1326 [unwanted] If live-like data already holds duplicate numbers in a series, then the pocket shall leave that series unchanged and report the duplicates.

## Quality requirements
```
Q-300  Tag: Numbers.GapFree5
       Scale: numbers burned by a forced failure between allocation and save, per series; duplicate numbers under 20-way concurrency
       Meter: test_bk3_numbering.py on a lab copy, phase-release-8 vs bk3
       Must: 0 / 0 on bk3 (and > 0 burned on phase-release-8, proving the test bites)
       Plan: 0 / 0
Q-301  Tag: Numbers.NoChange
       Scale: harness/FIN value differences vs phase-release-8; create-path p95 change; unexpected boot writes
       Meter: the golden harness, the speed tooling, bk2_boot on kkt_r5_src
       Must: 0 / ≤ 3 % / 0
       Plan: 0 / equal / 0
```

## Journeys
- id: JRN-776
  steps: for each of the 5 series, force a failure between "number chosen" and "row saved" on phase-release-8 and on bk3, then save normally
  expected: on phase-release-8 a number is burned (FAIL); on bk3 the next saved row gets the very next number (PASS)
- id: JRN-777
  steps: 20 concurrent creates per series in one company, and in 2 companies at once
  expected: all numbers are unique and consecutive per company; each company continues its own counter
- id: JRN-778
  steps: run the harness/FIN, isolation, the boot, the suites, speed ×3 and the static gates on bk3
  expected: 0 value differences; 0 leaks; boot writes only the new unique indexes; 0 failures; p95 within 3 %; tag phase-bk3; bk3_report.md with LOC/branches ±
