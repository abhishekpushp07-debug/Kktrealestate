# Phase SEC (MASTER_PLAN P15): owner-app write security + website scope gaps (WPF2b) + flaky tests (FLK1)

- Phase version: phase-sec. Builder: web_app_dev. Starts after release **12.1.0** (P14 L1–L3 + TFX1 on main). Backend + tests only. No website screen changes, no app (/app/mobile) change.
- Three pockets, each on its own branch from main (12.1.0), its own worktree, tag and off-box backup. They touch different files and never depend on each other:
  - **SEC1** `sec1`: the website scope gaps that remain (WPF2b), probed first and fixed only where the probe proves them open.
  - **SEC2** `sec2`: one attack matrix over every owner-app write route. It fixes only what the matrix proves open.
  - **FLK1** `flk1`: the three flaky tests (test-only).
  - Then release **12.2.0**: SEC1 + SEC2 + FLK1 into main.
- Read first:
  - FORK_GUIDE §8 "WPF2-scope" (the ranked list);
  - qa/phaseWPS/wps_report.md and qa/phaseWPF2a/wpf2a_report.md (the probe method, `tools/lab/wps_ab.py` pattern);
  - docs/owner-app/README §9, §10, §16 (rules, errors, the writer lane);
  - contract_design.md D3 (the PIN stamp) and D5 (errors);
  - the BKA-LIFE L1/L2/L3 reports (the L1 refusal-order fix; the L2-r1 stamp ruling).
- **Out of scope:**
  - the 623-load company-filter sweep (WPF2 proper): it is mandatory before outsiders, so it goes to the launch track;
  - IDEM1 (the website's middleware; backlog);
  - TIE2;
  - any new feature;
  - any money/P5/ledger/approval rule change.

## SEC1: website scope gaps (WPF2b)
- Targets, in this order (writes outrank reads):
  1. **WB-L2a:** the credit-note PDF route checks the company but not the project;
  2. the unprobed writes that take a project id: construction payment-plan-assignments POST, construction stage-sequence PATCH, visits POST, support notices POST;
  3. `flat_cost.apply_many`: a pricing write that loads flats by ids with no company filter;
  4. the reads: construction upcoming-dues, files list, waivers waiver-register, messaging reminder-log, demands calendar and visits availability (send their date params), cms `/{coll}`.
- Method (same as WPS/WPF2a):
  - On a fresh copy, seed real records in two projects with the website's own routes. Then probe each target as a one-project person, a two-project person and an all-projects person, in and out of scope.
  - Fix ONLY the targets the probe proves open. Write the proven-closed ones into the report with their evidence.
- Fix rule: right after the record is loaded and before any write or answer, call the website's own `ensure_project_access` for the record's project. For `apply_many`, use `core.company_scope.company_match`. Outside the scope → 404 (reads: nothing of the other project). Inside → exactly as before.
- A record with no project by design (a company-level row) gets no invented rule. List it with the reason.
- The owner-app credit-note document route: follow what L2-r1 found. If the app already answers 404 out of scope, it stays that way, and the website now matches it.

## SEC2: the owner-app write attack matrix
- **Routes:** every POST/PUT/PATCH/DELETE under `/api/owner-app/v1`, taken from the live route table (`/api/openapi.json`), not from memory. The report lists them, with their count.
- **Attack classes**, one probe each per route, on a fresh copy:
  - **Who:**
    - a. no token;
    - b. an expired or garbage token;
    - c. a revoked/unlinked phone (normal unlink AND panic);
    - d. another company's linked phone acting on this company's ids.
  - **PIN stamp** (stamp-required routes):
    - e. none;
    - f. older than 120 s;
    - g. already used;
    - h. another link's stamp.
  - **Idempotency key:**
    - i. no Idempotency-Key;
    - j. the same key with a different body (must never replay the first answer as if it were this body).
  - **Request shape:**
    - k. an oversize body;
    - l. the wrong content type;
    - m. the right type with extra unknown fields that try to set server-owned fields (ids, company_id, amounts the server computes, status).
  - **Limits and scope:**
    - n. the company locked;
    - o. above the phone's write rate;
    - p. a one-project person on another project's record;
    - q. Sales without the website right.
- **Expected:** every probe is refused with the documented code (401/403/404/409/413/415/422/428/429) and **0 writes**: no record, ledger, document number, audit row or notification change. Classes n, p and q follow the website's own refusal order (L1 fix).
  - Some classes don't apply to a route (e.g. no stamp on waiver reject). Mark those "n/a", with the reason.
- **No limit invented:** if a class has no limit today (e.g. no body-size limit on owner-app writes), report it as a finding for an orchestrator ruling. Don't add one in SEC2.
- **Fix** only what the matrix proves open, each in its own small commit with a test that fails before and passes after.

## FLK1: flaky tests (test-only)
- Tests:
  - `test_connection_matrix_all_green` (a stray booking write from another test during a shard changes Home counters);
  - the `test_a3_status` flat race;
  - the "Event loop is closed" xdist pairing.
- Find the root cause of each. Make the test independent of row order, other tests' data and the worker pairing. The assertions and intent stay unchanged; never skip or weaken.
- If the root cause is in app code (not the test), STOP and report it: that becomes its own app pocket.

## Release 12.2.0
- A --no-ff merge of sec1, sec2 and flk1 into main, keeping the mobile commits.
- Then ONE full suite (4 shards × 1 worker), merge_check FRONTEND == HEAD, the tag `phase-release-12.2.0`, an off-box backup + restore-check, and the release report.
- Version 12.2.0 in /api/health.

## Requirements
- REQ-1723 [unwanted] If a person whose scope excludes a record's project calls a SEC1 route proven open, then the server shall answer 404 and write or return nothing of that project.
- REQ-1724 [event] When a person whose scope includes the project calls a SEC1 route, the server shall answer exactly as before SEC1.
- REQ-1725 [unwanted] If an owner-app write arrives with no valid token, from an unlinked or panic-unlinked phone, or from another company's phone, then the server shall answer 401 or 404 and write nothing.
- REQ-1726 [unwanted] If a stamp-required owner-app write arrives with no stamp, a stamp older than 120 s, a used stamp or another link's stamp, then the server shall answer 401 and write nothing.
- REQ-1727 [unwanted] If an owner-app write has no Idempotency-Key, then the server shall answer 428 and write nothing.
- REQ-1728 [unwanted] If an owner-app write reuses a key with a different body, then the server shall refuse it with the writer lane's documented code and write nothing.
- REQ-1729 [unwanted] If an owner-app write body carries fields that try to set server-owned values, then the server shall ignore or refuse them, and the stored record shall hold only server-computed values.
- REQ-1730 [unwanted] If the company is locked, or the phone is above its write rate, then every owner-app write shall answer 409 LOCKED or 429 and write nothing.
- REQ-1731 [always] The three FLK1 tests shall pass in every full sharded run, whatever the order or the other tests' data, with their assertions unchanged.
- REQ-1732 [event] When SEC1, SEC2 and FLK1 are accepted, the release shall put them on main as 12.2.0 with one full suite green, FRONTEND == HEAD, the tag and a verified off-box backup.

## Quality requirements
```
Q-1666  Tag: Exposure.CrossProject
        Scale: out-of-scope successes (any 2xx write, or any row of the other project in a read) over every SEC1 target
        Meter: lab on a fresh copy with seeded records in 2 projects; one-, two- and all-project people × in/out of scope; after the fix
        Must: 0
        Plan: 0
Q-1667  Tag: Trust.Unchanged
        Scale: differences for in-scope calls before vs after SEC1 (status, body without request_id, records, ledger, audit)
        Meter: two identical copies (12.1.0 vs sec1), ≥ 5 in-scope calls per changed route, Owner + Accounts + a one-project person
        Must: 0
        Plan: 0
Q-1668  Tag: OwnerApp.AttacksAccepted
        Scale: probes in SEC2's matrix (routes × applicable classes a–q) that got a 2xx or caused any write
        Meter: the matrix on a fresh copy; write check = record/ledger/doc_series/audit/notification counts before vs after each probe
        Must: 0
        Plan: 0
Q-1669  Tag: Tests.Stable
        Scale: failures of the three FLK1 tests over 5 consecutive full sharded runs (4 shards × 1 worker)
        Meter: the standard sharded wrapper on a private mongod, 5 runs
        Must: 0
        Plan: 0
Q-1670  Tag: Release.Green
        Scale: full-suite failures on main after the 12.2.0 merge; FRONTEND == HEAD
        Meter: one full suite + merge_check
        Must: 0 failures, MATCH
        Plan: 0 failures, MATCH
```
