# phase-BK3 — gap-free numbering for the last 5 series (+ the demo visit seed)

Branch `bk3` (cut from `phase-release-8` 4dd911f), tested tip **8ef26d5**, tag `phase-bk3`. NOT merged into main (R8 freeze).
REQ-1321…1326, Q-300…301, JRN-776…778.

## What changed (application code +41 −42, 0 new branches, 0 new indexes)
Every one of these saves now takes its number by the insert itself, through `services/gapless.py` `Series.insert`, the
same as BK2 (a refused or failed save uses no number; a clash with another server process takes the next number):

| Series | Field | Call sites |
|---|---|---|
| customer (`CUSTOMER`) | `customers.customer_code` | customers.py create, leads.py convert |
| lead (`LEAD`) | `leads.lead_number` | leads.py create, bookings.py walk-in, public.py web enquiry, visits.py visit-with-new-lead |
| refund (`REFUND`) | `refunds.refund_number` | money_ops.py ×2 |
| waiver (`WAIVER`) | `waivers.waiver_number` | routers/waivers.py (services/waivers.new_request no longer takes a number; `next_waiver_number` removed) |
| service request (`SERVICE_REQUEST`, format `SR-{FY}-{SEQ}`) | `service_requests.ticket_number` | portal.py |
| visit (BK2's `VISIT`) | `site_visits.visit_number` | visits.py:1227 demo seed (`seed_phase9`) — root's addition, own commit |

The number string is identical to before (same `_fmt`, same counter scope `<kind>_number` and FY key; SR keeps its fixed
`SR-` format; the demo seed keeps `SV-{FY}-{SEQ}`). The field keeps its place in the document (`None` placeholder).
The demo seed path is unreachable on live: `seed_phase9` runs only as a DEMO_STEP (skipped when demo seeding is off)
or from the reseed endpoint, whose hard guard refuses outside the preview demo. Fixed anyway (same one-line pattern).
No numbered series is left on take-then-insert: `generate_number(` has 0 callers outside `services/numbering.py`.

Commits: f03eb0f (5 series) · 18a30d5 (test: none left) · 9435629 (demo visit seed) · 8ef26d5 (format gate: waiver
`new_request` without a number parameter).

## Unique indexes / duplicates
All 5 series already had a per-company unique index (`services/company_indexes.py`: co_uniq_customer_code,
co_uniq_lead_number, co_uniq_refund_number (+bucket), co_uniq_waiver_number, co_uniq_ticket_number), so no new index.
Duplicate check anyway (per company, `/root/bk3/bk3_dups.py`): kkt_r5_src 0/0/0/0/0, volume copy 0/0/0/0/0.

## Tests first (`tests/test_bk3_numbers.py`, 6 tests)
- each series has its per-company unique index; `_clash` tells a number clash from another unique rule;
- **forced failure**: a temporary unique rule makes the 2nd lead save fail → on R8 the next lead skips a number
  (FAILS on R8: `test_a_failed_lead_save_uses_no_lead_number`), on bk3 the next lead gets the very next number (PASS);
- 20-way concurrent lead saves → 20 distinct consecutive numbers; 2 companies at once → each its own unbroken run;
- no `generate_number(` caller left (FAILS on R8 listing 12 sites incl. visits.py:1227; PASS on bk3).
R8 proof: the R8 shuffled control run shows exactly these 3 failing on phase-release-8; bk3: all 6 pass in every run.

## Gates on 8ef26d5 (JRN-778)
| Gate | Result |
|---|---|
| boot on kkt_r5_src (bk2_boot) | PASS — 0 unintended writes, KKT diff vs release {} , Q-96 identical |
| isolation (volume, 3 companies) | PASS — leaks 0, 2xx on other-company writes 0/1960, ownership 0 cross-company, numbering gapless |
| harness 384 vs phase-release-8 | 0 differences (17 order-only lists, same as R8) |
| FIN 396 vs phase-release-8 | 0 differences |
| suites sa 4×1 | 1668 passed, 14 skipped, 0 failed |
| suites rs 4×1 (replica set, strict txn) | 1670 passed, 12 skipped, 0 failed |
| shuffled (Random(9), 1 worker) | 1666 passed, **1 failed** (see Known R8 defect) |
| static | 93 passed (EXIT 0) |
| speed ×3 vs R8 (24 rounds, n=240) | p50 medians within ±2 % except wizard grid (+1.5 %); p95 swings both ways (e.g. booking detail +7.0/+13.2/−7.8 %) |
| speed control R8 vs R8 ×3 | p95 −11.6 … +5.6 % (wizard −44 … +0.9 %), p50 −5.8 … +70 % → BK3's spread is inside the bench's own noise; BK3 changes no read path |

Run history (honest): the first gate run (9435629) was aborted once (an orphaned earlier run overlapped) and once
killed by the pod restart (~11:42 UTC). Its harness/FIN record step failed its same-code base2 dump because my F2M
lab server used port 8065 = fin_golden's own port (cause understood, R8 tree, not BK3 code). Everything above was
re-run on 8ef26d5 with nothing else running; base2 dumps then succeeded.

## Known R8 defect exposed (not fixed here) — CUS-1 drill/billed vs customer statement
`test_phase_a2_cus1.py::test_cus1_timeline_drill_is_the_statement` failed once in the bk3 shuffled run (drill
₹6,93,50,789 vs statement ₹6,93,96,789, gap ₹46,000, "the first billed customer"). The same order on phase-release-8
passed; re-running the bk3 order (files 1–244, DB kept) passed too → the test is order/timing-dependent: which customer
is "first billed" changes from run to run.
On the kept DB of that re-run, **both trees give the same answer**: 4 of 120 billed customers have CUS-1 billed = drill ≠
statement — R8 and bk3 identical (`/root/bk3/cus_r8_testdb.jsonl`, `cus_bk3_testdb.jsonl`):

| Customer | CUS-1 billed = drill | Statement bill | Gap |
|---|---|---|---|
| 1264556a… | ₹1,11,49,332 | ₹1,11,69,332 | ₹20,000 |
| 06e81f21… | ₹1,07,89,088 | ₹1,07,90,588 | ₹1,500 |
| 2259212f… | ₹53,23,710 | ₹56,14,710 | ₹2,91,000 |
| 202ed1de… | ₹1,07,09,950 | ₹1,09,54,950 | ₹2,45,000 |

Entries (customer 1264556a): booking BK-2627-3377 is **Cancelled**; its ledger has DEMAND ₹10,00,000 + OTHER_CHARGE_DEMAND
₹4,000 + CANCELLATION −₹9,84,000 (= ₹20,000 kept, the payment received). The statement counts the cancelled booking's
net bill (₹20,000); CUS-1 (billed and drill) leaves cancelled bookings out. Same on R8 → BK3 only changed which
customer comes first. Live-like copy (kkt_r5_src): 0 of 79 billed customers differ on R8 and 0 of 79 on bk3.
Per root's rule: test unchanged (no skip/xfail); diagnosis/fix → pocket **A2X**; the OA3a CUS-1 commit waits for A2X.

## Evidence
`/root/bk3/` (steps.md, gate/, repro/, cus_*.jsonl, bk3_dups.py, dups.txt); handoff `/root/HANDOFF_bk3.md`.
