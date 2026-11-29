# Phase A4 · Powerful Projects (PRJ-1 … PRJ-5): report

Base: phase-a3-r2. Archive: /root/kkt_qa_archive/phase-a4 (lab, shots, gate).

## A3-r2 (done first, tagged phase-a3-r2, not frozen)
See memory/qa/phaseA3/a3_report.md § A3-r2. The flat card is portalled, measured, flipped and clamped inside the viewport. Escape closes it, and it never enters history. Browser proof: 22/22 (edge tiles at 1280/1440, Escape, Back).

## What was built
- `reports_powerful/prj.py`: PRJ-1…5. Money and units come only from existing sources:
  - Ledger money: FIN-1's own build (`fin1.build`). Deal, billed, received and due, with FIN-1's no-P5 rule: Account-only viewers see the Agreement value.
  - Units and area: INV-1's display-layer flat list (`inv._flats`).
  - Instalment state: only the dues engine. `dues_engine.schedule()` gives the 3O/3A rule preview of every not-yet-billed row (P5 first, Account overflow, 10 % cap) and the expected Account/P5 split. `dues_engine._raised_state()` gives the billed set: raised, absorbed, and reached-and-billed-with-next. Unbilled = the stage is Completed and the instalment is not in the engine's billed set. Nothing is re-implemented.
- **PRJ-1 Snapshot.** Tabs: Overview, Towers, Actions, Trend, Insights.
  - Cubes: Sold %, ₹ sold, Collected %, Due, Construction %, Next stage, Agreement pending.
  - Top-5 action facts: unbilled completed stages, ₹ overdue > 90 days, holds expiring this week, agreements pending beyond 10 %, stages past their planned date. Each one drills to its own rows (`k_cube`), and the test checks drill rows = fact n.
- **PRJ-2 Construction vs Billing.** A dual bar per tower (built % vs billed %), the unbilled list (booking, stage, instalment, expected ₹), and completed stages with their bills.
- **PRJ-3 Next Demands.** The next stage per tower with ₹ to bill and its Account/P5 split, a pending-stage timeline with bubbles sized by ₹, and months by planned date. Stages without a date show "Not yet scheduled — no planned date"; no date is guessed.
- **PRJ-4 Comparison.** Towers and projects on Sold %, ₹ sold, Collected %, Due, Construction % and Average rate (P5 view only), with ahead/behind chips against the towers' average and a ranking.
- **PRJ-5 Milestones & Delays.** The baseline is the first `construction.planned_date` audit entry (its before-value, else its after-value), otherwise the current date.
  - "Re-planned N times", delay, and states On time / Delayed / Running late / Not yet scheduled.
  - ₹ waiting = the engine preview of running-late stages.
- **Permissions (REQ-862).** PRJ-1/4 need project_statement.view, PRJ-2/5 construction_vs_plan.view, PRJ-3 outstanding.view.
- **No-P5 (REQ-863).** Account ₹ only. ₹ sold reads "Agreement value", Average rate is hidden, and the definitions and tie labels use no P5 words. P5 keys are stripped by the router as for FIN/CUS/INV.
- **Hub (REQ-865).**
  - A Projects section on the Powerful landing, in Amethyst & rose-gold, with RC photos: PRJ-1 aerial, PRJ-2 construction, PRJ-3 forecast, PRJ-4 tower, PRJ-5 hourglass.
  - Live headlines: PRJ-1 Sold % and PRJ-2 Unbilled ₹, which reads "All billed ✓" at 0.
  - A "Powerful Projects" card on the classic Reports hub.
- **Freshness (REQ-866).** PRJ builds are cached on the shared data stamp. Stage complete, planned-date set and demand raise/void all write audits that move the stamp. `test_baseline_replanned_and_fresh` re-plans and reads PRJ-5 at once.
- **Exports (REQ-864).** Royal PDF and Excel with cubes, tables and the Data sheet for all five reports. INV keeps "Ties to inventory"; PRJ keeps "Ties to ledger".
- **Contrast** (`tools/lab/hub_contrast.py`, worst case against the lightest 10 % of background pixels, day and night):
  - PRJ card figure 11.86:1, caption 11.98:1, heading 11.70:1, sub 11.11:1.
  - Tone (computed): #fffaf0 on --g2 #4a2370 = 11.43; accent #e7b9a6 on --g2 = 6.73; --ac2 on --g2 = 10.11; the white section tab on #4a2370 = 11.89.

## Seed (tools/seed_a4.py; idempotent, `--purge` retires it; preview only)
"tscheck-a4 Tower" in Shree Ganesh Heights has 2 floors × 2 flats and no bookings, so no money moves. Stage completion on preview happened on this tscheck tower only. The tests' conftest ignores exactly this fixture name.

| Stage | Fact (PRJ-5) | ₹ (paise · ₹) |
|---|---|---|
| 1. Foundation | Completed 2026-11-29, planned 2026-11-29: **On time**, delay 0 | waiting 0 · ₹0 |
| 2. Plinth | Pending, planned 2026-10-20 then re-planned to 2026-11-09: baseline 2026-10-20, **Running late 40 days, "Re-planned 1 time"** | waiting 0 · ₹0 (no bookings on the fixture) |
| 3. 1st Slab | No planned date: **Not yet scheduled** | 0 · ₹0 |

Preview figures (admin, all data; paise · ₹):

| Report | Figure | Paise | ₹ |
|---|---|---|---|
| PRJ-1 | ₹ sold (= FIN-1 deal) | 58,747,370,900 | ₹58.75 Cr |
| PRJ-1 | Due (= FIN-1 due) | 13,670,571,400 | ₹13.67 Cr |
| PRJ-1 | Sold % · Collected % · Construction % | — | 35.7 % · 73.7 % · 45.3 % |
| PRJ-1 | > 90 days overdue | 127,… (fact line) | ₹1.27 Cr |
| PRJ-2 | Billed stage instalments | 41,882,593,000 | ₹41.88 Cr |
| PRJ-2 | Unbilled completed | 0 | ₹0, "All billed ✓" |
| PRJ-3 | Next stage ₹ to bill (Account · P5) | 1,488,052,500 (602,929,500 · 885,123,000) | ₹1.49 Cr (₹60.29 L · ₹88.51 L) |
| PRJ-3 | All pending stage instalments | 5,768,149,000 | ₹5.77 Cr, all "Not yet scheduled" (no stage carries a planned date except the fixture) |
| PRJ-5 | On time 1 · Running late 1 · Re-planned 1 · Not scheduled 40 | — | — |

## Proof
- **Tests** `tests/test_a4_prj.py`: 8 passed. They cover:
  - all five open and tie;
  - REQ-862 permissions for accounts.ao and sales;
  - no-P5 text and figures;
  - unbilled named, from engine state;
  - the top-5 facts drill to exactly n rows;
  - baseline, re-planned and running late shown fresh on a throwaway tower;
  - headlines (= the report, absent where not permitted);
  - PDF and xlsx with the Data sheet.
- RC headline test extended to PRJ-1/PRJ-2. Permission matrix and OpenAPI regenerated.
- **Volume DB.** `kkt_volume` was empty in this environment, so earlier "volume copy" tie-outs ran on no data. It was re-seeded through the real API with `tools/volume_seed.py` (scale 1.0): 6 projects, 36 towers, 2,170 flats, 1,958 customers, 1,500 bookings, 19,508 payments. Integrity ok.
- **Q-153 tie-out** (`tools/lab/a4_tieout.py`, volume copy, dues run first): 136/136 ties hold, 0 paise. Preview: 74/74.
  - PRJ-1/PRJ-4 ₹ sold, due and received = FIN-1, for all data and for each project.
  - PRJ-3 pending ₹ per tower = classic Construction-vs-plan expected.
  - PRJ-2 billed per tower + the named reconciling item = classic Construction-vs-plan demanded. The reconciling item is the unvoided stage bills of Cancelled bookings, which the classic report counts and PRJ-2 (live bookings) does not: Villa Block V 630,000,000 paise (₹63.00 L) on the volume copy. On preview it is two towers, not one: see the A4-r1 section (corrected; the first version named only Tower A and converted paise to ₹ 10× too high).
  - Every report's own ties.
  - accounts.ao has no login on the volume copy, so the Account-only side was checked on preview (74/74).
- **Q-154** (`tools/lab/a4_q154.py`): PRJ-2 vs the engine's own `_raised_state()` per booking, over all live bookings.
  - Volume: 683 stage instalments (131 billed, 0 unbilled, 552 pending), **0 disagreements**.
  - Preview: 669, 0 disagreements.
- **Q-156 leak scan** (`tools/lab/a4_leak.py`, no-P5 copy of the admin, through the router's `_public`): **0** P5 words and 0 P5-only figures in PRJ-1…5, on preview and on volume.
- **Q-155 API timings**, volume copy, 30 trials, server time. Cold = every cache stale (stamps bumped before each call); warm = repeat.

| Report | Cold p50 / p95 ms | Warm p50 / p95 ms |
|---|---|---|
| PRJ-1 | 423.6 / 442.0 | 9.7 / 10.2 |
| PRJ-2 | 293.5 / 298.9 | 9.7 / 10.4 |
| PRJ-3 | 290.9 / 299.3 | 9.5 / 10.0 |
| PRJ-4 | 223.2 / 229.0 | 12.5 / 13.1 |
| PRJ-5 | 290.7 / 297.1 | 9.5 / 10.5 |

  - Warm meets the Plan (≤ 150 ms) everywhere. Cold PRJ-2…5 meet the Must (≤ 300 ms), PRJ-2/3/5 only just.
  - **Cold PRJ-1 misses the Must (442 ms).** It composes a full FIN-1 build (≈ 280 ms cold by itself) and the INV-1 flat list (≈ 240 ms cold) beside the engine pass. They run concurrently but are CPU-bound.
  - Already done: parallel chunked reads, a lighter booking projection, and one pass for the over-90 and Construction-vs-plan figures.
  - Next step, if wanted: cache the FIN-1 and INV-1 parts on the data stamp, so a cold PRJ-1 reuses a FIN-1/INV-1 build of the same data.
- **Screenshots** (`tools/lab/a4_shots.py`): every tab of PRJ-1…5 and the Projects hub, for admin (day + night × 1440, day × 390 every tab, night × 390 overview) and accounts.ao (PRJ-1/4 show the no-access state). No page errors.
- Gates: see the section below.
EOF
## Gate (archive: phase-a4/gate, base phase-a3-r2)
| Gate | Result |
|---|---|
| Harness golden (384 responses, includes the Inventory sections and the INV golden) | **0 differences, 0 added fields** (7 order-only lists) |
| FIN/CUS golden (396 entries) | 2 differences, both the intended additive `meta.sections` 3 → 4 rows (the new Projects section) for admin and accounts.ao; 0 added fields |
| Tie-out (`run_tieout_copy.sh`, now on the re-seeded volume copy: 2,170 flats, 1,500 bookings) | 0 failed |
| oldmodel · CI · served==fresh | 8/8 · CI BUILD CLEAN · SERVED == FRESH (re-checked at e7c297f) |
| Q-96 | before/after recorded in the gate archive |
| Standalone full suite (e1790f7) | 1413 passed, 15 skipped, 5 failed |

The 5 full-suite failures:
1. The historic `test_f5_project_statement_needs_project` (accepted).
2. `test_no_pre_gst_total_labelled_agreement`: a bare "Agreement value" JSX label. It now reads "Agreement value (Account)".
3. `test_sections_in_meta_and_aliases`: the expected section list now includes `prj`.
4. `test_format_gate`: one line in prj.py over 160 characters, now split.
5. `test_a_receipt_shows_at_once_in_fin1_fin2_fin3`: a FIN ties read under full-suite concurrency. It passes alone (15 passed with the three fixed tests) and touches no A4 code.

2–4 were fixed in e7c297f and re-run green: A4, RC and permission-matrix tests 21 passed.

## A4-r1 (iteration 55 follow-up), tag phase-a4-r1, not frozen

1. **PRJ-2 reconciling item, now named** on screen (Definitions, an ⓘ line under the Billed cube, Insights), in the API (`reconciling {total, rows[], text}`, `totals.reconciling`) and in both exports (a PDF/Excel table "Reconciling item"). It is computed live: cancelled bookings, unvoided stage-triggered demands, stage Completed, summed per tower.
   - Preview, admin: **Tower B 258,350,000 paise (₹25.84 L) + Tower A 155,139,000 paise (₹15.51 L) = 413,489,000 paise (₹41.35 L)**.
   - Correction: my first report named only Tower A and wrote "₹1.55 Cr". 155,139,000 paise is ₹15.51 lakh, not ₹1.55 crore. The orchestrator's ₹1.55 Cr / ₹2.58 Cr / ₹4.13 Cr came from that same 10× slip. The earlier ₹ column of this report was 10× too high too; it has been corrected above (e.g. PRJ-1 ₹ sold 58,747,370,900 paise = ₹58.75 Cr). The app's own `inr()` was always right; only my hand conversions were wrong.
   - No-P5 user: the amount includes P5 share, so only the Account part shows, labelled "Account share": Tower B 103,340,000 (₹10.33 L) + Tower A 62,055,600 (₹6.21 L) = 165,395,600 paise (₹16.54 L).
2. **REQ-863 tester.** `tools/lab/seed_a4_nop5.py` (idempotent, via the API) creates the role "tscheck-a4 No-P5 Projects" (the Accounts role's permissions plus reports.project_statement.view, no P5) and the user **tscheck.nop5@kkt.in / Kkt@12345** (in test_credentials.md). PRJ-1/PRJ-4 for that user: 200, account_only true, ₹ sold reads "Agreement value" (26,373,667,500 paise = ₹26.37 Cr), no Average rate key or column. API leak scan over PRJ-1…5 for that user: P5 words 0, avg_rate 0 (`r1-lab/q156_nop5_api.log`). New test `test_no_p5_with_project_statement_sees_agreement_value`.
3. **Q-155.**
   - PRJ-1 now reads FIN-1 through FIN-1's own cache entry (`routers.powerful._key("FIN-1", …)`, same TTL, same data stamp), so it never runs a second FIN-1 build. The INV-1 flat list was already shared (reports_v3 `rpt3:flats` per inventory stamp).
   - Two speed changes: PRJ-1 asks the engine's `schedule()` only where a Completed stage is not billed (the billed set comes from `_raised_state`), and it reads INV-4's "expiring within 7 days" rule (`inv.holds_7d`, one shared `_in_7d`) instead of building all of INV-4. FIN-1 now reads lookups and bookings together.
   - Volume copy (restored from the canonical archive), 30 trials each:

     | Protocol | Cold p50 | Cold p95 | Warm p95 |
     |---|---|---|---|
     | Every stamp moves, PRJ-1 first | 306.6 | **320.0** | 9.8 |
     | Only the money stamp moves (a receipt) | 311.2 | 326.3 | 11.1 |
     | Change → FIN-1 opened first (shared memo hit) | 265.9 | **303.3** | 11.5 |
     | Change → hub (FIN-1 + INV-1 built) → PRJ-1 | 209.4 | **245.8** | — |

   - **Deviation:** a fully cold PRJ-1, opened first after a change, is p95 320 ms against Must ≤ 300. The rest is Mongo reads (flats about 240 ms, bookings and demands about 250 ms, running in parallel on one mongod). On the hub path (headlines build FIN-1 and INV-1 first) it is 246 ms.
   - Goldens after the change: harness 384 responses, 0 differences. FIN/CUS 396, only the 2 intended A4 `meta.sections` rows. Ties 136/136, Q-154 0, Q-156 0.
4. **Volume tie-outs on the wrong data.** `tools/run_gates_3v_lowpar.sh` drops every non-preview database after the full suite, kkt_volume included. `run_tieout_copy.sh` then copied whatever kkt_volume was left. Every archived `tieout.log` whose flats total reads 3,480,535,000 paise (a tiny leftover set, not the 4,719 Cr volume) ran on that. I re-ran this pocket's checks on kkt_volume freshly restored from `/root/kkt_db_backups/kkt_volume.archive.gz`. For the release-2 gate, the FIN/CUS/INV/PRJ tie-outs need re-running after a restore from the archive.
