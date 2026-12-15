# Phase BKA5a (P12) — payments on the owner-app API: report

Branch `bka5a` from `phase-bka3d` (581b3eb), worktree `/root/bka5awt`, backend only. Not merged; main stays 8733747.
Requirement: `memory/product/phaseBKA5a/requirement.md`, journeys JRN-950…958.

## 1. What shipped (`routers/owner_app_payments.py`)
Thin in-process wrappers over `routers/payments.py` (and the masters' own list handler), called untouched — no handler
needed an edit. Each re-runs that website route's `require()` (as `need`) and its project scope.

| Route (under `/api/owner-app/v1/sales`) | Website handler | Lane | Right |
|---|---|---|---|
| `GET /payments` (parts), `/payments/summary` | list_payments, payments_summary | reader | finance.payment.view |
| `GET /payments/demands` (parts) | list_open_demands | reader | finance.demand.view |
| `GET /payments/cheques-in-hand` (parts), `/payments/{id}` | cheques_in_hand, get_payment | reader | finance.payment.view |
| `POST /payments/allocation-preview` | allocation_preview (no write) | reader | finance.payment.create |
| `GET /payment-modes`, `/bank-accounts` | master list_items (read only) | reader | masters.*.view |
| `POST /payments` | post_payment (booking_lock, share/P5, cap, receipt no., allocation) | writer + PIN | finance.payment.create |
| `POST /payments/{id}/clear` · `/bounce` · `/reverse` | clear_payment · bounce_payment · reverse_payment | writer + PIN | finance.cheque.clear · .bounce · finance.payment.reverse |

- Writes: the owner-app idempotency (a stored success replays without a new PIN), `after.via = owner_app`, then the D3 PIN
  stamp (`consume_pin(link, "this payment")`, ≤ 120 s, spent by one attempt that reaches the handler). Order inside a write:
  the right → the body (the website's PaymentIn / ReasonIn) → the project (clear/bounce/reverse) → the PIN → the handler.
- P5: no rule of our own (WP5 ruling B) — the website's handler decides the share, P5 cash and what each answer shows.
- Generated with the project tools: OpenAPI (+12), permission matrix, owner-app contract/REPORTS (+12 entries), MC0 map
  (+12 routes, partial append as accepted for BKA3c). README §20.

## 2. Results (fresh copies; `/root/ka/tools/bka5a_run.sh`, `bka5a_fin.sh`)

| Check | Result |
|---|---|
| Q-1500 twins (40) | **40 twins, 0 differences** — 28 recorded (NEFT auto, UPI, P5 cash, DD part payments, the GST line, cheque → 4 clear / 4 bounce, cleared → 4 reverse), 12 refusals equal (cap `BUCKET_EXCEEDS_AGREED` 4, no bank / reference and before the booking date `VALIDATION_ERROR` 2, wrong share `SHARE_MISMATCH` 2, Sales `PERMISSION_DENIED` 4). Compared: answers + booking, payments, ledger, demands, audit (76 owner-app rows carry `via`), notifications, documents, letters |
| JRN-952 PIN | no stamp → 401 PIN_REQUIRED; a 130 s stamp → 401; a refused attempt spends it (422, then 401); **0 written** |
| Reads + P5 scan (REQ-1558, Q-1504) | **168 / 168 equal** (Owner, Accounts, Sales without a P5 right, one-project person; lists joined part after part; allocation preview); **P5 keys or values the website lacks: 0**; another project's payment → 404 on both |
| Q-1501 races (100) + replays (200) | 100 same-booking races (50 phone/phone, 50 phone/website): 172 recorded, 28 refused by the cap, **payments = 201 answers on every booking, receipt numbers unique, ledger unchanged by the website's own rebuild**. 20 keys × 10 replays (half at once): **1 payment per key**, 200 × 201 |
| Lock mid-payment (REQ-1556) | 10 in flight (app + website) as the company locked: **9 whole, 1 absent, 0 partial**; then 409 LOCKED, 0 written |
| Q-1502 receipt numbers | 201 numbers made in the run (KKT/2627/51472…51672): **unique, no gap** (twins run: 56, no gap) |
| Q-1503 FIN + Universal | the same 20 payments (+ clear, bounce, reverse) on the website (copy W) vs the app (copy A): payments, ledger, demands **0 differences**; Universal 23 keys **0**; FIN golden 396 responses **0 differences, noise 0**; **Universal laws 41 / 41 on both** |

### Q-1505 speed (Q-252 method; Must ≤ 15 %, Plan ≤ 10 %; 10 phones, ~0.8 % writes, all 201)

| Trial | App | Website-only control | App − control |
|---|---|---|---|
| 1 | +10.7 % (p95 76.8 → 85.0 ms) | +10.2 % | 0.5 |
| 2 | +11.6 % (76.7 → 85.6) | +14.3 % | −2.7 |
| 3 | +12.0 % (77.5 → 86.8) | +13.0 % | −1.0 |

**Must 3 / 3, Plan 0 / 3.** Control spread +10.2 to +14.3 % (4.1 points): the app is within the control's own noise.

## 3. Website findings (recorded, not fixed here)
- **PAY1**: `POST /api/payments/{id}/clear`, `/bounce`, `/reverse` never call `ensure_project_access`. Lab proof: a
  one-project person given the clear right cleared another project's cheque on the website (200, Cleared); the app's
  wrapper answered 404 and spent no PIN. Its own pocket; R12 list.
- In the twins, 4 audit rows had `snapshot_partial: true` (the audit snapshot's time budget ran out on a cold first call;
  both sides counted) — compared apart, not a difference in money.

## 4. Backlog notes (root, 2026-12-14) — in FORK_GUIDE §8
LANE1 w:1 failover caveat; FLK1 (connection matrix on phase-bka3c, the a3_status race); IMP1 (high); RB1; PAY1.

## 5. Full suite, tag, bundle
Full suite (4 shards, sa): **1,879 passed, 14 skipped, 0 failed** — 444 + 550 + 441 + 444. Shard 1's first run failed
`test_audit_history` (the app's allocation preview, a no-write POST, not yet exempt like the website's own); the exemption
was added in the test's list and shard 1 rerun. `evidence/full_suite.txt`. Tag `phase-bka5a` (not merged).
