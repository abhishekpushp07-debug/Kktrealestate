# phase-bk2: demand, credit-note and site-visit numbers without gaps

This work is on branch `bk2`, which starts from `phase-release-7` (e82003a). It is not merged. `/app` was never touched.
Scratch work used `/root/bk2` and `/var/lib/kkt_lab`, never `/tmp`.

## Result: PASS
Every number series is now continuous:
- a refused or lost demand raise, credit-note approval or site-visit booking no longer uses up a number;
- there are no repeats, and each company keeps its own series;
- formats, existing numbers and other series are unchanged.

## What changed (REQ-1123…1132)
**New `services/gapless.py`.** This is the phase-bk booking pattern for three series:
- The saved row is the allocation. The save writes the number itself, as its last step, after every guard.
- Unique indexes on (number, company) already exist on all three series: `co_uniq_demand_number`, `co_uniq_cn_number` and `co_uniq_visit_number`, built since MC1c. If someone else saved that number meanwhile, the index refuses it and the save takes the next one.
- The counter only moves forward after the save (`$max`), so a refused save uses nothing.
- Saves of one company queue for the number inside the process. Each takes one short write, so a burst causes no retry storm.

**Demand** (`services/dues_engine.py`):
- The single path inserts with `DEMAND.insert`. A lost (booking, instalment) race is refused and uses no number.
- The bulk path takes numbers row by row, in the same order as before. A skipped instalment uses no number, and the counter is written once per FY.
- The three demand paths that only failed on server errors (`routers/demand_register.py`, `services/agreement.py`, `services/ledger.py`) use the same helper, with no other change. This is lower risk than leaving them on the old counter: an old `$inc` path could pick a number the new path had just saved, which would be a new duplicate-key 500.

**Credit note** (`routers/waivers.py`):
- The guarded approval `update_one({status: Pending})` writes the number itself.
- An approval that loses to another decision changes nothing and uses no number.
- `services/waivers.credit_note_number` is removed.

**Site visit** (`routers/visits.py`):
- The slot is claimed and re-counted first, without a number, exactly as in Release 7. A full slot is deleted and uses no number.
- Only after the slot is won is the number reserved atomically (`$inc`) and written on the row. This is safe across server processes.

**Not touched:** the demo/test visit generator, project codes, the other server-error-only series, receipt and booking numbering, and all formats.

**Duplicates check (preview, read-only):**

| Series | Rows | Duplicates | Unique index |
|---|---|---|---|
| demands | 768 | 0 | present |
| waivers.cn_number | 71 | 0 | present |
| site_visits | 99 | 0 | present |

No new index was needed, so boot time is not affected. The live-like boot measured 5.1 s for BK2 against 13.4 s for the first Release 7 boot, which does the one-time stamp.

## Q-229 / Q-230 / Q-231 race proof
Both companies, TS7101 and TS7202, ran at once. Each company got:
- **Demand:** 10 bursts of 5 dues raises at once over the same 50 bookings, so each of 50 different instalments is contested 5 times. Then the bulk path (a stage completion) raced 4 single raises of the same instalment.
- **Credit note:** 10 bursts of 5 approvals plus 1 rejection racing on one waiver, beside 10 normal approvals. Then 50 approvals at once.
- **Site visit:** 10 bursts of 5 bookings on a 1-place slot, beside 20 open slots. Then 50 bookings at once.

| Run | Demand new / gaps / repeats | Credit note | Visit | Other checks | Result |
|---|---|---|---|---|---|
| BK2 standalone | 550 / 0 / 0 (each company) | 151 / 0 / 0 | 254 / 0 / 0 | every instalment raised exactly once, every Approved waiver has exactly one credit note, no slot over capacity, no unnumbered visit, 0 5xx | **PASS** |
| BK2 replica set | 550 / 0 / 0 | 151 / 0 / 0 | 254–256 / 0 / 0 | same | **PASS** |
| BK2, 2 server processes on one DB | 550 / 0 / 0 | 151 / 0 / 0 | 255–257 / 0 / 0 | same | **PASS** |
| Release 7 control, standalone | 550 / **132–159** / 0 | 151 / **8–10** / 0 | 255–258 / **35–43** / 0 | same correctness | gaps, as expected |
| Release 7 control, replica set | 550 / **133–145** / 0 | 151 / **6–8** / 0 | 256–259 / **35–38** / 0 | same | gaps, as expected |

How the lab made pending waivers: an owner's own waiver request is approved at once (REQ-251). So the lab copies the shape of each company's real request as a pending row in the lab database. Approvals and rejections then go through the real API.

Side effect: a contested 1-place slot now always gets exactly one winner. Release 7 sometimes refused all five racers.

## Q-232 speed (interleaved, 3 runs, p95 ms, Release 7 → BK2)
| Action | Run 1 | Run 2 | Run 3 | Median of runs |
|---|---|---|---|---|
| Demand raise (manual demand) | +2.0 % | -1.7 % | -0.6 % | -0.6 % |
| Waiver approve | +3.8 % | +1.1 % | +3.7 % | +3.7 % |
| Visit book | +12.6 % | +1.5 % | +5.1 % | +5.1 % |

The details are in `speed/speed{1,2,3}.json`. The Must target (no more than +10 % in at least 2 of 3 runs) is **met** for all three actions.

The Plan target (+3 %) is **not met** for two actions: waiver approve (median +3.7 %) and visit booking (median +5.1 %, about +1.5 ms). That is the extra round trip of reserving the number after the slot is won.

Earlier designs were 14–28 % slower and were dropped during the pocket:
- a number walk on every save;
- an insert-then-number update under a lock.

## Q-233: KKT unchanged
| Check | Result |
|---|---|
| KKT harness, 384 responses vs phase-release-7 | 0 differences, 0 added fields, 14 order-only lists. The Release 7 vs Release 7 control also gave 14. |
| FIN, 396 responses vs phase-release-7 | 0 differences, 0 added fields, 189 order-only lists. The control gave 212. |
| Q-96 | IDENTICAL in both suite modes |

An earlier FIN control in this pocket, Release 7 against its own recording, gave 66 282 differences. They were demand numbers shifted by numbers Release 7 burned during the harness's concurrent dues raises. A rerun gave 0. BK2 gave 0 differences every time.

## Q-234: isolation proof on a BK2 server
- 378 GET routes, 100 % covered.
- 0 leaks, 0 5xx.
- `/api/openapi.json` returns **200** (736 792 bytes).

## Full suites (4 shards × 1 worker)
| Mode | Shards passed | Failed |
|---|---|---|
| Standalone | 380 + 412 + 339 + 461 | 0 |
| Replica set | 382 + 412 + 339 + 461 | 0 |

## Boot on a live-like Release 7 copy, run as production
Release 7 boots the live-like copy, then restarts it once as a control. Then BK2 boots it with `ERP_PUBLIC_URL=https://billpe.com`. Result: **PASS**.
- **Indexes:** all four unique number indexes are present: booking, demand, credit note and visit.
- **No renumbering:** before = after for every series' numbers (hash), count and counters. KKT counters for FY 2627:
  - booking: 3374
  - demand: 25682 (highest DM-2627-25466)
  - credit note: 70 (highest CN-2627-0070)
  - visit: 1988 (highest SV-2627-1988)
- **Counters continue:** each series' next number is its counter + 1. Old gaps from before BK2 stay as they are.
- **Writes beyond a plain Release 7 restart:** none. No unintended writes and no permission-registry changes.
- **Other boot checks:** KKT's 24 surfaces are identical with 0 non-200, Q-96 is identical, the demo loop is refused, 112 collections are on enforce, and Site Reports shows "Not connected".

## Environment note
The container restarted at about 19:11 UTC during the first suite run. Preview came back on e82003a and its database is intact. `/var/lib/kkt_lab` was wiped: those were scratch files only, and everything was re-created. All results above come from the complete rerun.
