# Phase PAY1 — the website's clear / bounce / reverse check the project scope (REQ-1560)

Branch `pay1` from `phase-bka5a` (9d62f85), its own worktree. Tag `phase-pay1` (not merged; main frozen at 8733747).

## The change
`routers/payments.py`, three lines, nothing else in the handlers: `clear_payment`, `bounce_payment` and
`reverse_payment` call the website's own `ensure_project_access(user, p["project_id"])` right after loading the payment,
before the status rule and before any write. Outside the person's scope → 404 NOT_FOUND ("Project not found"), the same
answer the other payment routes give. The owner-app wrapper's comment (which named this gap) was updated; no app
behaviour changed — the app already refused outside the scope before spending the PIN.

## Q-1510 Exposure.CrossProjectWrite — PASS (evidence/scope.json)
Live-like copy; 40 cheques in hand seeded on the website first (the live copy holds 1). Clear, bounce, reverse ×
one-project person (Partner), two-project person (Accounts), all-projects person (Owner) × inside / outside:
- outside (6 calls): website 404 NOT_FOUND and app 404 NOT_FOUND, same body (no request_id); the payment, the booking's
  ledger and the payment's audit rows unchanged — 0 written. The all-projects person has no outside (n/a, 3 rows).
- inside (9 calls): website 200 → Cleared / Bounced / Reversed.

## Q-1511 Trust.Unchanged — PASS (evidence/twins.json)
Two identical copies (seeded, then split): before = phase-bka5a server, after = pay1 server. The same 30 in-scope calls on
the same payment ids (Owner, Accounts, Partner × 4 clear, 3 bounce, 3 reverse): status, body (no request_id), the
payment, the booking's ledger and the payment's audit rows — 30/30 equal.

## BKA5a clear / bounce / reverse parity re-run — now equal (evidence/bka5a_twins.json)
`bka5a_lab.py --part twins` on the pay1 server: 40 twins, 28 recorded, 12 refusals equal, follow-ups clear 4/4,
bounce 4/4, reverse 4/4; PIN: no stamp / old stamp 401, a refused write spends the PIN, 0 written. PASS.
Lab note: in the first full pass one twin-customer create was refused (the lab's random phone), and the lab stopped with
KeyError; `book_pairs` now prints and skips a refused customer pair. The re-run skipped none.

## WPF2 — the other money writes (measure only, nothing fixed)
Live probe (evidence/probe.json): the Owner (every right) held to one project calls each write on another project's
record. Static scan (evidence/wpf2_scan.json, `tools/lab/wpf2_scan.py`): 175 website write routes with an id; 113 reach
no `ensure_project_access` / `project_scope_filter` in their module; most are not project-bearing (templates, roles,
support, CMS, reports presets, saved views).

Ranked:
1. **Refund pay** `POST /refunds/{id}/pay` — 200, refund paid out on another project's booking, audit row written. Money
   leaves the company. Highest.
2. **Waiver approve** `POST /waivers/{id}/approve` — 200, another project's waiver approved (dues reduced).
3. **Waiver cancel** `POST /waivers/{id}/cancel` — 200, another project's approved waiver cancelled (dues restored).
4. **Waiver reject** `POST /waivers/{id}/reject` — static: no scope check (same pattern as approve); the probe got 409
   because approve had just changed the only pending waiver. Treat as open.
5. **Parking detach** `POST /parking/{id}/detach` — 200, another project's attached slot detached (flat price inputs).
6. Static only, no lab record to probe (0 in the copy): project loans (schedule, disbursement, repayment done / move),
   milestones complete / undo, construction undo / stage sequence / plan change and plan unassign (demand triggers),
   roznamcha opening / contra undo (cash book). Probe each at WPF2.
Checked and scoped (404, nothing written): booking cancel, demand void, parking attach; static: transfer, swap,
other-charge demand, demand unvoid / reminder, block price structure.
Not project-bearing (company-level by design): customers, imports confirm (scope checked at preview).

## Full suite
Standard full suite (4 shards × 1 worker, own server and test copy): 519 + 388 + 633 + 354 = **1,894 passed, 0 failed**,
14 skipped (BKA5a 1,879 + the 15 new `tests/test_pay1_scope.py` cases: outside one / two projects → 404 before anything
else is read; inside one / two / all projects → on to the handler's status rule). First attempt stopped at collection:
the new worktree lacked the `backend/.env` link the suite reads (test_publish_hold); linked as `wt_new.sh` does, re-run
clean.

## Guard rails
Main 8733747 untouched (root's product docs only); no mobile / frontend / env / supervisor change; lab copies dropped;
disk ≥ 2 GB free.
