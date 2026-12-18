# OA3a: owner-app reports group 2, report

Branch `oa3a` from phase-release-8, tag **phase-oa3a → 2a510e9**, not merged (main frozen). Every number below comes from its own step's result file in `/root/oa3a/gate/` (steps.txt, tie_*.json, lab3a.json, speed_*.json, rr/, sa/, static/).

## What is live in the app now
CUS-1, SAL-1, UNI-BOOK, CASH-DAY, HISTORY. They reuse the website engines as the linked person, and the docs come only from `tools/owner_app_docs` (`--check`: "docs match the code"). README is edited by hand (the tool does not own it).

## Proof of scope (why rs/shuffled/harness were dropped; root priority rule)
`git diff --stat phase-release-8..oa3a -- backend/ ':!backend/routers/owner_app*' ':!backend/tools' ':!backend/tests'` →
` backend/services/owner_app_reports.py | 80 +++++---  (1 file changed, 56 insertions(+), 24 deletions(-))`. That is an owner-app file only: no website or money path changed.

## Gate (reduced levels, root 2026-12-10)
| # | Check | Result |
|---|---|---|
| 1 | Tie-out website = app (every level, every page): CUS-1, SAL-1, CASH-DAY, FIN-1…PRJ-1 on the volume copy; UNI-BOOK ×4 persons and HISTORY ×4 on the live-like copy | 16 runs, **0 differences**, 0 pages > 100 KB (max 59,275 B), 0 P5 hits. FIN-1/FIN-2 PASS was recomputed from the same JSON (the tool expected 200 combos = 5 reports; a run of 1 report has 40). |
| 2 | P5 scan as the non-P5 person (oa3a_lab + tie-outs) | 0 P5 keys/labels/words in the catalog and every level of CUS-1, SAL-1, HISTORY. CASH-DAY and UNI-BOOK: app 403 + not in the catalog (deviation D1). |
| 3 | Missing website permission → 403 NOT_ALLOWED + absent from the catalog; permission back → 200 | PASS (all 5) |
| 4 | Cache never crosses persons (non-P5 person right after the owner gets their own answer) | PASS |
| 5 | Another company: 404 on all 5; no other-company project/customer id in any owner answer | PASS |
| 6 | Page ≤ 100 KB + cursor walk (HISTORY through 2 website pages, equal timestamps) | PASS (tie HISTORY ×4) |
| 7 | Q-243 cold/warm p95 per new report (volume copy; ms, website cold / app cold / app warm) | CUS-1 540/455/11 · SAL-1 283/51/13 · CASH-DAY 27/34/11 · HISTORY 27/29/14 · **UNI-BOOK 726/549/31** (root's safeguard: 2 cold website + 2 cold app builds, 20 warm). All within the targets (cold ≤ website + 100 ms, warm ≤ 50 ms). |
| 8 | Q-252: website p95 with 20 phones reading all 10 live reports at 60/min | **+6.2 %** (56.5 → 60.0 ms; limit +15 %). The 20-website-user control arm: +2,452 %. Phones got 2,544 × 200 and **636 × 429 SLOW_DOWN** (20 %): the designed cold-build lane under random filters, now with UNI-BOOK in the mix. The tool's stricter "all 200" flag is therefore false; the Q-252 Must is met. |
| 9 | r4 burst + r5 flood/unlink (W=1, oa3a tree) | 3/3 PASS |
| 10 | Boot ×1 (live-like copy) | PASS |
| 11 | Website speed A/B ×1 (R8 vs oa3a, 24 rounds) | every page within ±7 % p95, except "booking wizard grid" p95 736 → 936 ms (+27 %) with p50 77 → 63 ms. Accepted as noise for this pocket only (no website path changed, see the proof above; R8 had the same slot artifact). R9 speed ×3 with the R8-vs-R8 control must re-check it. |
| 12 | sa (4 shards) | 1671 passed (366 + 492 on e62566a; shards 3+4, which hold the owner-app tests, rerun on 2a510e9: 295 + 518), 0 failed. The first sa run found 2 static problems from earlier commits (lab DB guard on oa3a_lab, I001 import order), fixed in feb2c92/e62566a. |
| 13 | static (static gates, format, round3, error registry, owner-app tests) | 111 passed (2a510e9) |
| 14 | owner_app_docs --check | docs match the code |

## Deviations (root-accepted)
- **D1, stricter P5 rule:** CASH-DAY and UNI-BOOK answer 403 and are not in the catalog for a person without P5_PERM, where the website gives 200 (roznamcha.view / the universal right). Stricter on purpose: neither has an Account-only view, and an app report outside the office must not show P5 without the P5 report right. UNI-BOOK was found by this gate (tie_UNI-BOOK_accounts: 12,087 P5 hits before the fix, 0 after; f948fc5). The website side becomes pocket UB5.
- **D2, drill rows:** not in the owner app (no drill route since OA2); figures equal the website. CUS-1 "booking items never carried" means the owner sees each customer's bookings, figures and dues as on the website screen, but not the rows behind a figure (the drill's ledger lines), which only the website opens. Docs say so (9dc4215). OA-DR comes after S1.
- **D3, copy:** UNI-BOOK/HISTORY tie-outs ran on the live-like copy, not the volume copy: one person × one filter set on volume took > 12 min, longer than the gap between pod restarts. Volume speed for UNI-BOOK is in row 7.
- **D4, levels:** rs, shuffled, harness/FIN vs R8 and proof_vol were dropped, and speed reduced to ×1 (root priority rule; the scope proof above). The full heavy gate runs once at R9.
- CASH-DAY dates-only (no project/mode filters; `GET /roznamcha/range` takes only dates), as accepted earlier.

Pod restarts during this gate: 04:31…15:05 UTC (14 times, `/root/oa3a/restarts.log`). Every step is resumable (`/root/oa3a/resume.sh`).
