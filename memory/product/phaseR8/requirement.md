# Phase R8: Release-8 gate (as deep as R6/R7, compared against phase-release-7)

- Version: phase-release-8 (gate only: measuring and proving. A fix is made ONLY in its owning pocket's way, if the gate finds a real defect)

## Goal
Release 8 = Release 7 plus these pockets, all merged on main and each gated on its own:
- **BK2:** gap-free demand, credit note and site visit numbers.
- **OA1:** link, approve and unlink the Owner app phone.
- **OA2 + r1…r5:** the 5 owner-app reports; the owner app never slows the website; error registry; its own lane; a fair lane.
- **KA:** uvicorn 0.27.1, no dropped calls.
- **CM:** a read-model flush never consumes another company's marks.
- **TO:** test-order leak fixed.

This gate proves, on lab copies and the preview, that the whole of main is correct, isolated, as fast as R7, and safe to Republish over the live billpe.com data. It ends with "safe to publish" in plain words for the owner. Live is never touched by the gate.

## Decisions (orchestrator)
- **When:** after TO is merged AND the orchestrator's 3rd e2e owner-app cycle on preview has passed. The gate runs on main as it is then. From that point main is FROZEN: no commit except the gate's own docs/evidence, plus any gate fix done the pocket way (own branch, MG merge, re-run of the affected gate rows).
- **Baseline:** phase-release-7 (= cd3112c, the R7 app code), and its R7-vs-R7 control for every diff-type check, so order-only/environmental noise is told apart.
- **The checks** (the same depth as release7_report.md; every row gets numbers):
  1. Full suites, 4 shards × 1 worker, sa AND rs: 0 failures. Plus 1 shuffled-order run (TO method). §8 load flakes are rerun alone.
  2. Q-96: the preview is unchanged by the suites, in both modes.
  3. The KKT harness (384 responses) and FIN (396 responses) vs phase-release-7, with an R7-vs-R7 control.
     - Expected differences are ONLY those caused by Release-8 pockets, and each is listed and explained. For example: `/api/roles` Super Admin gains `ownerapp.phone.link`; new owner-app routes in openapi; Settings payload fields of the Owner app card for the Owner/Super Admin.
     - Any other value difference is a defect.
  4. Volume tie-outs: CUS-1 1500 × 8, Q-137/Q-151, the dues job over 1500 bookings.
  5. Isolation proof on the preview (every GET route, including owner-app and site-reports) and on the volume copy (GET + writes, file links): 0 leaks, 0 × 5xx.
  6. MC4 wording scans on the Standard-English companies (TS7303/TS7404/TS7505, API + screens): 0 forbidden words.
     - The owner-app card, owner-app words and Site Reports pieces are invisible there.
     - Owner-app routes answer the non-home company as designed (404 on /link).
  7. Money tie-outs over 5 companies (Q-211/Q-210): 0 disagreements.
  8. Interleaved speed vs phase-release-7, 3 runs, the same screens as R7 (bookings list, booking detail, project page, inventory grid, Home, reports hub, booking wizard grid, sign-in).
     - Flag: p95 over +10 % in 2 of 3 runs → explain with an R7-vs-R7 control.
     - Also re-watch the CM flush tail (Q-284): flush p95 and booking-to-Home p95 vs R7.
     - Also Q-252 (website p95 change while 20 phones load the owner app) ≤ its limit.
  9. Owner-app overload on the volume copy: KA 20 phones × 60/min (0 dropped, 0 × 5xx); r4 burst 140 from 1 device (only 200/429, website 2xx); r5 fake flood (real phone ≥ 95 % 200).
  10. Matrix alone ×3 green (never started at 18:25–18:30 UTC).
  11. Boot on a live-like R7 copy (kkt_r5_src) as production (ERP_PUBLIC_URL=https://billpe.com, DEMO_AUTO_REFRESH=true, 1 worker, no reload, uvicorn 0.27.1 from requirements.txt). Expected writes, listed exactly:
      - the `ownerapp.phone.link` permission row; the Super Admin role gains it; the empty `owner_app_links` collection + its 5 indexes;
      - any BK2 gapless counter docs/indexes as the bk2 report says;
      - the daily start-up `reconcile` if its watermark is > 24 h old (ledger ids/ledger_rev only, no figure change);
      - no renumbering; counters continue; the demo loop is not registered; sign-up 404; Site Reports "Not connected" without a key; owner-app /v1/health 200.
  12. CI clean; SERVED == FRESH on the preview; /api/openapi.json 200.
  13. The deployment readiness check: every finding is NEW or PRE-EXISTING versus phase-release-7. NEW blockers = 0 (any NEW finding is fixed the pocket way, or proven harmless in words).
  14. No new REQUIRED env var. OWNER_APP_* lane settings and SITEPE_* are optional with safe defaults (prove a boot without them).
  15. requirements.txt / package.json vs R7: only uvicorn 0.25.0 → 0.27.1; `pip check` clean on a clean install from requirements.txt.
- **Outputs:**
  - tag `phase-release-8` on main;
  - `memory/qa/release8/release8_report.md` (the release7 report's shape: result line, check table, order-only lists, boot table, speed table, fixes during the gate, housekeeping, deployment readiness);
  - `memory/qa/release8/owner_notes.md` in plain words (Hinglish-friendly) with: what Release 8 brings, Republish NOT Replace, 3 post-publish checks, how the Owner links his हिंदू phone on live (set his own staff phone + PIN, then approve), and what stays "Not connected" until the SitePe key is added;
  - refresh the forkpack + bundle;
  - a FORK_GUIDE §C row → DONE.
- **Housekeeping on preview:** list every tester-made record (TS7101/TS7202/TS4821 writes, the KKT preview Owner phone/PIN, the 3 owner-app cycles' owner_app_links rows). Do NOT delete preview data without need. If a tester residue would show on a KKT screen, archive it first, then remove it via the product's own delete, as in R7.

## Functional requirements
- REQ-1300 [event] When the gate runs, the system shall pass the full backend suites in both database modes and one shuffled order with 0 failures.
- REQ-1301 [event] When the harness and FIN responses are compared with phase-release-7, the gate shall list every value difference as caused by a named Release-8 pocket.
- REQ-1302 [event] When the isolation proof and the MC4 scans run, the gate shall find 0 leaks, 0 forbidden words and 0 server errors.
- REQ-1303 [event] When main boots on a live-like R7 copy as production, the system shall make only the listed expected writes.
- REQ-1304 [event] When the deployment readiness check runs, the gate shall classify every finding as NEW or PRE-EXISTING and leave 0 NEW blockers.
- REQ-1305 [always] The Release-8 build shall need no new required environment variable.
- REQ-1306 [event] When the gate passes, the system shall tag phase-release-8 and write release8_report.md and owner_notes.md.

## Quality requirements
```
Q-295  Tag: Release8.Correct
       Scale: suite failures (sa, rs, shuffled); unexplained harness/FIN value diffs; isolation leaks; forbidden words; money disagreements; unexpected boot writes; NEW deploy blockers
       Meter: the 15 checks above
       Must: all 0
       Plan: all 0
Q-296  Tag: Release8.Speed
       Scale: screens with p95 over +10 % in 2 of 3 interleaved runs vs phase-release-7 that an R7-vs-R7 control does not explain; Q-252; the CM flush/booking-to-Home p95
       Meter: the R7 speed tooling on the volume copy
       Must: 0 unexplained flags; Q-252 within its limit; booking-to-Home p95 ≤ R7 + 3 %
       Plan: 0
```
