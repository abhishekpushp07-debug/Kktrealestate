# Phase B1b: per-report access (REQ-907…910, Q-168, JRN-496/497)

Baseline: `phase-release-2` (052f52f). Built on `phase-b1` (9c9411f). Tag: `phase-b1b`.

## The rule
A report opens when the user holds its **own** code (new) **or** today's shared code. Existing roles hold no own code, so every existing role opens exactly what it opened before. This change only adds an extra way in at the enforcement points.

## What was built
- **Own codes (REQ-907).** `backend/report_codes.py` defines 129 codes:
  - 30 Powerful view codes, `reports.fin1.view` … `reports.sal5.view`;
  - 49 classic v3 view and export pairs, `reports.r_<key>.view|export`;
  - Universal, `reports.universal.view`.
  - Cash-vs-account (P5) gets **no** own code, so the P5 rules are unchanged.
  - The codes are registered in the permission registry with the flag "checked by the report gate" (not reserved). They are also recorded in `security/report_own_codes.json`, which lists each of the 81 reports with its own and shared codes, and in `security/permission_matrix.json`.
  - The matrix vs release-2: Powerful and Universal routes accept their own codes. 25 routes changed, and every change is a pure addition of own codes. The OpenAPI check found no breaking diff.
  - No system role gets an own code by default. Super Admin's and Admin's defaults exclude them, and the legacy migration uses Super Admin's defaults. At runtime Super Admin still holds every code, as it always has.
  - Route registration no longer creates a phantom `.export` code for an own view code.
- **One gate (REQ-908).** `services/report_access.py` holds `may_open(user, report)` and `may_export(user, key, spec)`. Every report check goes through it:
  - Powerful: view, drill, export, headlines, sections, meta and lead options, all via `_may` → `may_open`. The section-level `VIEW` = Powerful shared codes plus Powerful own codes.
  - Classic v3: `_spec`, the hub tiles, `can_export` and export.
  - Universal: every route uses `UNI` = outstanding OR universal.
  - Hub cards follow the same rules.
  - `tests/test_b1b_reports.py::test_no_report_gate_bypasses_may_open` fails if any report gate bypasses it.
- **Building a report opened by its own code.** Some classic providers call the older report routes in-process, and those still check the shared code. So `opened_as(...)` lends the shared code(s) for that one build only: the user copy, plus an in-request context variable that deps adds to the in-process call's permissions. Nothing is stored. The figures are exactly what a holder of the shared code sees.
- **Section access (REQ-909/910).**
  - Report nodes grant the own codes.
  - A role holding a shared code shows the whole family ticked, with the line "Open through the shared access '…'".
  - Unticking one report swaps the shared code for the own codes of the rest of the family.
  - The save summary says so in plain words, for example: "'View outstanding & ageing' was shared by 24 reports, so it is swapped: FIN-1 …, Customer status … stay open with their own access; FIN-2 Collections close."
  - A new "Shared report codes" group keeps each shared code tickable on purpose. Ticking one opens the whole family, plus the older screens that use it.
- **Frontend.** The Powerful route guards are now `reports.*`, because the API gates each report. The Universal hub card accepts `reports.universal.view`.

## Proof
- **Q-168 per-report identity.** For every user, the old rule (shared only) and the new rule (own OR shared) are compared over all 81 reports, for both open and export.
  - Preview: 32 roles, 34 users × 81 reports, **0 differences**, 0 roles holding an own code.
  - Release-2 copy (kkt_volume archive, booted on this build so R1 sync ran): 8 roles, 8 users × 81, **0 differences**, 0 own codes added.
  - Boot sync on that copy changed only codes that are newer than the archive (release-2's own sync, for example `inventory.hold.release_any`). It added no own code. See `q168_restored.log`.
- **Q-168 random ticks.** 10 random report-tick sets (seed 168), with over 200 checks per run: 0 mismatches across:
  - Powerful run, drill and export;
  - Powerful cards (`/powerful/sections`) and headlines;
  - every classic hub tile;
  - classic open, `can_export` and xlsx export.
- **Family swap test.** The family is ticked through the shared code. After unticking one report, the others keep their own codes and the summary note is in plain words.
- **Leak scans** (`test_erp_leak_scan`, `test_portal_leaks`, P5 rendered/wording, A1b/A2 leak tests) pass. P5 rules are unchanged.
- **Harness vs phase-release-2:** 384 responses. The only differences are 74 entries in `/api/bootstrap` `permissions`: the Super Admin list, 252 → 381. As a set, the new list = the old list + exactly the 129 own codes, with nothing removed. 0 added fields, 14 order-only lists.
- **FIN golden:** 396 responses, 0 differences.
- CI BUILD CLEAN · SERVED == FRESH (main.aabb84ef.js).
- **Targeted suites** (access/RBAC/R1, Powerful A1–A6, classic v3/3F, hub, RC, matrix, OpenAPI, leaks, audit): 284 passed. Remaining failures:
  - f5, historic;
  - `test_hub_tiles_tie`, which fails only when run in isolation because of its own `_env` import path (`tools/golden.py`; file unchanged since release-2);
  - `test_cus1_book_pages…`, which saw a page count of 123 vs 121 under parallel load and passes when run alone.
- **Standalone sharded full suite:** see the end of this report.

## Tester
`tscheck.b1b@kkt.in` / Kkt@12345, role "tscheck-b1b One report" = `reports.fin2.view` + `reports.r_customer_status.view` (`tools/seed_b1b.py`, `--purge` deactivates it). Checked results:
- FIN-2 200, FIN-1 403;
- Powerful cards show Financials only;
- Customer status opens, with export 403;
- Customer statement 403;
- Universal 403.

## Files
backend: `report_codes.py`, `services/report_access.py`, `permissions.py`, `deps.py`, `services/rbac.py`, `routers/{powerful,reports_v3,universal,access_sections}.py`, `tests/test_b1b_reports.py`, `tests/test_b1_sections.py` (hub status assert), `tools/{gen_report_matrix.py,seed_b1b.py}`, `tools/lab/b1b_q168.py`, `tools/lab/b1b_q168_restored.sh`, `security/{report_own_codes.json,permission_matrix.json}`, `route_perms.json` / `route_perms_data.py`. The regenerated route perms also pick up the B1 routes and the existing `flat-card` route, which the record had missed.
frontend: `components/access/SectionAccess.jsx`, `pages/Roles.jsx`, `pages/ReportsV3.jsx`, `apps/erp/ErpApp.jsx`.

## Full suite
Standalone, run at c3f8b0d in 4 shards with -n 1: 432 + 318 + 396 + 301 = **1,447 passed**, 13 skipped. The only failure is the historic f5 (`test_f5_project_statement_needs_project`). Q-96 IDENTICAL. Peak memory 8,128 MB, no pod restart. Logs are in `gates/sa/`.

## B1b-r1 (iteration 58 fixes) — tag phase-b1b-r1
- **Review dialog (Roles → Section access).** `role-diff-dialog` is capped at 85vh. The summary body (`role-diff-body`) scrolls (overflow-y auto). The header and the Back / Save role buttons stay pinned. Checked with the long FIN-3 untick from the project-statement family on tscheck-b1 Collections, without saving:
  - 1280×720: dialog 612 px, Save role at y 604–644;
  - 1366×768: dialog 653 px, Save role at y 648–688;
  - 390×800: dialog 680 px, Save role at y 638–678.
  - In all three the body scrolls (scrollHeight 820 vs clientHeight 476–516).
- **No calls that can only 403.** The 4 calls were not report fetches. They were `/notifications/unread-count` (×2, bell) and `/home/bundle` (×2, Home warm-up at sign-in), and both require `masters.project.view`. The bell now queries only when the user holds that code, and sign-in warms Home only for such users. Gating is unchanged. The own-code tester's Reports hub and Powerful landing now make 0 calls returning 4xx.
- Gates: B1b + Section access + rbac + matrix tests pass (25). CI BUILD CLEAN. SERVED == FRESH (main.0f42e4f7.js). Only frontend changed: no backend or gating change, so no full suite was run.
