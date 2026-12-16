# F2M — FIN-2 "Cheques in hand" vs classic Bank receipts (diagnosis only, no fix applied)

Code: `phase-release-8` (4dd911f), lab worktree `/var/lib/kkt_lab/wt_phase-release-8`, private mongod 27116,
scratch servers 8064/8065. Data: lab copies of the volume archive (`kkt_f2m`) and of `kkt_r5_src` (`kkt_f2m_live`,
live-like). Nothing ran on `test_database`/KKT preview. Probe: `evidence/f2m_probe.py` — for each day D from
2026-09-01 to 2026-12-09, window = 1st of D's month .. D (the default "this month" window), it reads
`POST /api/powerful/fin/FIN-2` and `GET /api/reports/bank-receipts` and compares them. Raw rows: `evidence/probe_*.jsonl`.

## 1. Which figure differs
Only **Cheques in hand** (amount and count, also the per-bank "in hand" column on FIN-2's Bank-wise tab).
Collected, P5/cash and all FIN-2 ties are equal on all 200 probe days (`collected_eq`, `cash_eq`, `ties_ok` all true).

## 2. On which dates and by how much
Live-like copy (`kkt_r5_src`), 100 days, 15 days differ — all on the first days of a month:

| Day | FIN-2 in hand | Classic in hand | Difference |
|---|---|---|---|
| 2026-09-01 | ₹0 (0) | ₹4,09,502 (3) | ₹4,09,502 |
| 2026-09-02 / 03 | ₹0 (0) | ₹98,700 (1) | ₹98,700 |
| 2026-10-01 | ₹0 (0) | ₹9,43,932 (4) | ₹9,43,932 |
| 2026-10-02 | ₹0 (0) | ₹1,44,776 (1) | ₹1,44,776 |
| 2026-10-03 | ₹2,89,552 (1) | ₹4,34,328 (2) | ₹1,44,776 |
| 2026-12-01 … 12-09 | ₹0 (0) | ₹40,000 (1) | ₹40,000 (the cheque dated 2026-11-20, still Pending) |

The 1 Dec row is exactly the case in `qa/phaseMC1/backlog.md` (FIN-2 ₹0, classic ₹40,000).
Volume copy (3,000+ pending test cheques): differs on **100/100 days**; inside a month the gap is constant and equals
the cheques dated before the 1st and still in hand (e.g. Sep: ₹9,75,93,300 / 3,105 cheques; 1 Dec: ₹2,98,03,800 / 952).

## 3. Why
- Classic (`routers/reports.py` bank-receipts, ~l.1562): `in_hand = definitions.cheques_in_hand(base, t)` — every
  cheque dated ≤ the window's last day and not cleared/bounced by it (`services/definitions.py` l.72–85). It does not
  depend on the window start.
- FIN-2 (`reports_powerful/fin2.py` l.155): `held = [p for p in await D.cheques_in_hand(q, t) if p["payment_date"] >= fr]`
  — the same set, then **cut to cheques dated inside the window**. Its definition text (l.52) says so: "Cheques / DDs dated
  in the period that had not cleared or bounced by its last day."
- Proof that this filter is the only cause: FIN-2 run with `from_date = 2000-01-01` gives exactly the classic figure on
  2026-09-01, 2026-11-15 and 2026-12-01 (EQUAL ×3, same amount and count).
- Why it shows "on the 1st": cheques received in the last days of a month usually clear in the first days of the next.
  On the 1st–3rd they are still in hand but dated last month, so the "this month" window drops them.
- Why no test caught it: `test_fin2_ties_and_equals_classic_bank_receipts` starts both windows on 2025-04-01 (MC1a),
  before any data, so nothing is dated before the window.

## 4. Which side is right — classic
- REQ-320: Collections and Bank-wise receipts show cheques received but not yet cleared as one line "Cheques in hand ₹X".
- REQ-334: as of a past day, a cheque dated on or before the day but cleared after it counts as "Cheques in hand".
  This is a point-in-time state at the day, with no window start.
- `definitions.py` registry "Cheques in hand" = Σ Pending cheques/DDs (used by Home tile, Cheque register, Booking summary).
- REQ-761: FIN-2 "Collected" uses today's definitions; cheques in hand sit on their own line — FIN-2 should use the same
  "in hand" meaning, not a new one.
- Owner view: on 1 Dec a ₹40,000 cheque is physically in hand and not collected; FIN-2 saying "₹0 in hand" hides it.
So FIN-2 is wrong; classic is right. "Bounced" in FIN-2 stays a period figure (bounced during the period) — not touched.

## 5. Proposed smallest fix (NOT applied)
1. `reports_powerful/fin2.py` l.155: drop the window-start filter →
   `held = await D.cheques_in_hand(q, t)` (−1 condition, 0 new branches).
2. Same file l.52 definition text → "Cheques / DDs dated on or before the period's last day that had not cleared or
   bounced by it (the same figure as Bank receipts)."
3. Test (tests first, fails on R8): FIN-2 `in_hand`/`in_hand_n` == classic `in_hand_paise`/`in_hand_n` for windows that
   start on the 1st of the month and mid-month (not only 2025-04-01), with one cheque dated before the window still in hand.
Side effects to accept: FIN-2 Bank-wise may list a bank that has only older in-hand cheques (Collected ₹0, In hand > 0),
like classic; the "In hand" list may show rows dated before the window (by their cheque date). No change to Collected,
ties, classic reports, harness figures for classic. FIN-2 read-model figures for in-hand change (expected, golden FIN diff
limited to `in_hand*`).
