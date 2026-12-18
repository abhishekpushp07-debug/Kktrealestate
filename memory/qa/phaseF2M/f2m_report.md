# phase-F2M — FIN-2 "Cheques in hand" = the classic figure (REQ-1327…1329, Q-302, JRN-779…780)

Branch `f2m` (from `phase-release-8`), tested tip **f892c28**, tag `phase-f2m`. NOT merged into main (R8 freeze).
Diagnosis: `f2m_diagnosis.md`.

## Change (application code +2 −2, branches −1)
`reports_powerful/fin2.py`
- l.155 `held = [p for p in await D.cheques_in_hand(q, t) if p["payment_date"] >= fr]` → `held = await D.cheques_in_hand(q, t)`.
  This reuses `definitions.cheques_in_hand(period end)`, the same rule as Bank receipts. It drops the one window-start
  condition and adds no new rule.
- l.52 definition text → "Every cheque / DD not cleared or bounced by the period's last day, whatever its date."
Commits: 5249cf2 (tests first) · f892c28 (fix).

## Tests first — `tests/test_f2m_in_hand.py`
The test adds a cheque dated 3 days before this month's 1st, still Pending. For the window "1st of month → today" and
the one-day window "today": the cheque is in FIN-2 in hand, FIN-2 in_hand/in_hand_n = classic in_hand_paise/in_hand_n,
and ties_ok.
**R8: FAILED** ("older cheque missing from FIN-2 in hand (2026-12-01)"). **f2m: PASSED.**

## Gates (JRN-780)
| Gate | Result |
|---|---|
| 100-day probe (window = 1st..day, 2026-09-01…12-09) | live-like copy **100/100** in-hand equal to classic; volume copy **100/100**; Collected/cash/ties equal 200/200 |
| owner-app FIN-2, R8 vs f2m (live-like twins; 4 windows × 2 levels) | 40 differing paths, all of the expected kind: `totals.in_hand`/`in_hand_n` (e.g. 1 Sep 0 → ₹4,09,502 / 3), `banks[].in_hand` (and a bank that only has in-hand cheques), the in-hand sentence in `insights`, the definition text, and `generated_at` (a timestamp). The window with no older cheque (1–30 Nov) differs only in the text and the timestamp. Nothing else changed. |
| harness vs phase-release-8 | **384 compared: 0 differences** (8 order-only), /app free **2322 MB** before the run (≥ 2 GB) |
| FIN 396 vs phase-release-8 | 0 differences, 40 order-only lists (FIN-2 drills; see below) |
| boot (kkt_r5_src) | PASS, 0 unintended writes |
| isolation (volume) | PASS |
| suites sa 4×1 / rs 4×1 / shuffled | 1663 / 1665 / 1662 passed, **0 failed** |
| static | 92 passed (EXIT 0). The "static" run = 84 common static/format/index tests + each pocket's own focused files: f2m adds test_phase_a1b_powerful (7) + test_f2m_in_hand (1) = 92; bk3 added test_bk3_numbers (6) + test_bk2_numbers (3) = 93; R8 with f2m's file set = 91 (84 + 7). |
| FIN-2 build time A/B (interleaved, 100 windows × 3, twin copies) | R8 p50/p95 24.2/39.8 · 24.6/40.3 · 13.9/26.1 ms; f2m 24.2/39.4 · 14.4/25.6 · 14.0/25.2 ms → p95 −1.0 %, −36 %, −3.4 % (never slower) |
| speed bench ×3 (generic pages, no FIN-2) | p50 within −1.2…+8.1 %; p95 swings both ways (inventory grid +9.4/+18.3/+14.2 %, wizard −23.6 %). The BK3 R8-vs-R8 control shows the same bench's p95 spread (inventory −9.1/+4.6/+5.6 %, bk3 −8.2/−23.3/+12.4 %). F2M changes no path these pages use. The FIN-2 A/B above is the measure for the path that changed. |

Why FIN 396 shows 0: the harness FIN windows have no in-hand cheque dated before them, so FIN-2's figure is the same
there. The change is proven by the probes and the owner-app diff.

### Harness 383 → 384 (root's question)
The first harness run had 383 cases on both sides (R8 base/base2 and f2m: identical key sets). The missing case was
`book:company.pdf` (golden.py: POST /api/universal/books → poll → file). It answered **507 DISK_LOW**: the book build
needs ≥ 1.5 GiB free on /app, and /app shares a disk with /root, where 3 worktrees had brought free space down to
1557 MB. That was my disk use, not code. Freed space by removing two clean worktrees whose commits are on their
branches and in the refreshed bundle (a2xwt, oa3awt) plus `__pycache__` → 2322 MB. The rerun had all **384** cases,
0 differences.

### Tie-order noise (accepted as pre-existing)
FIN-2 drill lists come back in a different order with the same rows (tied sort keys): 40 lists here, 17 in BK3's run
(which does not touch FIN-2). Added as evidence to the R9 backlog item "equal-date list tie-break (stable key)"
(FORK_GUIDE §C/backlog smalls).

## Run notes (honest)
- The first owner-app diff did not run (my lab device id was 7 chars, the minimum is 8), and the second did not run
  (the script ran from the wrong directory for `tools/mint_test_session.py`). Both were fixed; the third run is the one above.
- Every step ran one at a time. Nothing ran at 18:50–19:12 UTC.

## Evidence
`/root/f2m/` (steps.md, gate/: probe_live.jsonl, probe_vol.jsonl, oa_r8.json, oa_f2m.json, oa_diff.txt,
fin2_ab*.jsonl, golden2/, final/), handoff `/root/HANDOFF_f2m.md`; copies in `evidence/`.
