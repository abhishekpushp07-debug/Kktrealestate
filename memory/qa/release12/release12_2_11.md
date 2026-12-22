# Release 12.2.11: ORD5, the remaining list engines end in a total order; Home "Overdue" is the true top 8

Candidate `ord5` (worktree /var/lib/kkt_lab/ord5wt) on top of main 7a789566 (12.2.10 + ORD5 report); merged as 4bcf7109.
- 6dda9c4c: ORD5 (24 order-only routes, the tower-template label, Home overdue).
- 9777de0b: version 12.2.11 + openapi.
- 81f8f80f, 0bd86c37, 23df9d28, 6c010110: two follow-ups the gate probe found on fixed routes, plus test and format.
  - /api/projects/{id} `team_members` now follows the project's team order.
  - receivables-forecast lines are put in booking order before grouping, so a stage row's month no longer follows
    the read order.

Evidence: /root/c1211 (gate), /root/ord2/ord5*_probe.py (probes). Requirements: memory/product/phaseORD5/requirement.md
(REQ-1870, REQ-1871, Q-1738; renumbered 2026-12-22, REF1 took 1866..1869).

## What changed
- **Order-only (24 routes).** Each list ends in its sort keys plus a final unique tie-breaker, or the read itself is
  sorted. Amounts, row sets and totals are unchanged. The tie-breakers:
  - booking number: outstanding, ranked overdue, advances, cancellations, upcoming dues, agreement desk,
    receivables-forecast per booking.
  - group name: cash-vs-account, other-charges, sales-team. The same key was also added to collections-v2,
    outstanding-v2, site-visits and discount-register. Those four were clean in the probe (no tie today); the same
    pattern, a no-op today.
  - full group key: DVC and DVC-instalment (block, seq, name, pct, live; adjustments in block order).
  - action / email: activity.
  - category: service-SLA.
  - project, tower, id: construction progress.
  - name, id: project setup / plans / structure (blocks, stage and plan catalogues, assignments), payment-plan
    assignments, dashboard widgets (projects / blocks by code, id), Universal meta options (projects, towers, sales,
    plans).
  - the project's own order: project amenities and team.
  - type, subtitle, refs: customer timeline (events at the same instant).
  - collection, kind: admin scope.
  - source / user: sales-leads.
- **Label (1).** The tower-template preview lists its payment plans in the template's own order
  (`default_payment_plan_template_ids`), not read order.
- **Home "Overdue" attention list (GO, REQ-1871).** The top 8 is chosen in the database read itself:
  - `$match` open + due before today, `$addFields` balance, `$sort` balance desc, due date asc (older = more urgent),
    bill number, then `$limit 8`.
  - The unsorted `.to_list(2000)` read and the Python sort by balance only are gone.
  - Membership changes only on exact balance ties.

## Dashboard
- Membership of the Home "Overdue" 8 changes only on exact balance ties; then the older due date, then the bill number,
  decides.
- Lab 12.2.10 → 12.2.11 on the same copy: the overdue list is identical. The only other Home difference is
  `greeting_date`.

## Fixed routes, 12.2.10 → 12.2.11 on one copy (/root/c1211/routes_cmp.py)
- 16 routes order-only, 6 identical.
- 3 with declared non-amount differences:
  - **activity:** only `last_login`, the gate's own sign-in time.
  - **admin/scope:** the company guard's own `users / unscoped` read counter, 5130 → 5131.
  - **customer timeline:** on page 1 the 50th slot holds one of two events at the same instant, 2025-04-02 05:00.
    12.2.10 showed "Site visit completed" (lead); 12.2.11 shows "Visit completed · Liked the sample flat" (visit).
    No amount. The page-2 cursor fault (same-instant events skipped) is listed as latent in the ORD5 report and is not
    fixed.
- 3 boots of 12.2.11 on fresh copies: identical, except `last_login`.

## Gate
| Check | Result |
|---|---|
| FIN golden 12.2.10 → 12.2.11 | 396 responses: **0 differences, 0 order-only** |
| Universal 23 (+ as-of) 12.2.10 → 12.2.11 | **0** |
| 3-boot twin 12.2.11 (FIN / Universal / fixed routes) | FIN 0 / 0 / 0 differences and order-only; Universal 0; routes identical (last_login only) |
| Reverse-read probe on the fixed routes (fresh copy) | 12.2.11: **0** (62 none, 2 noise-clean incl. Home). 12.2.10: 19 order-only + 2 VALUE + 4 noise-REV. Left on a not-fixed route: reports/inventory realised_rates (order-only, listed) |
| Tieout (fresh copy, 12.2.11) | PASS 584, FAIL 0 |
| Boot both ways with a full rebuild per boot | 12.2.10 → 12.2.11 → 12.2.11 → 12.2.10: every boot ok, 12/12 pages; FIN 0 / 0 / 0; full rebuild identical (0 status, paid-parts, allocation or receipt-plan changes) |
| Frontend | Jest 11 / 11, build EXIT 0 (no frontend change) |
| Backend rs / sa / ci_build | rs 508 + 592 + 432 + 616 passed, 0 failed / sa 508 + 592 + 430 + 616 passed, 0 failed / ci_build 1 passed |
| merge_check | build 4bcf7109 == HEAD, SERVED == FRESH == FRONTEND, openapi 200, Expo 200, GET coverage 100%, 0 leaks, 0 5xx |
| Version / tags | 12.2.11 · build 4bcf7109 / phase-ord5, phase-release-12.2.11 |
| OB2 | upload 20261222T000112Z (70 files) + restore-check: sha_bad 0, refs 266/266, newest tag phase-ord5 |

Owner direction 2026-12-21: all preview / live data is test data (to be reset before launch, 15 Jan 2027). The ORD5b
extension probe ran before that direction; its findings are recorded in the ORD5 report for reference only, not pursued.
PSPL1: **closed, owner-decided: keep as is (90+).**

Guards: the 5.9 GB stop never fired. Kills by lab PIDs / ports only. mobile/ untouched.
