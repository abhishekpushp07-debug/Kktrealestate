# P5T: the P5 scan tests made exact (tests only), report

Branch `p5t` from phase-release-8, tag **phase-p5t → e9498f1**, not merged. Diff vs phase-release-8: `backend/tests/p5_scan.py` (new), `backend/tests/test_a3_inv.py`, `backend/tests/test_a6_sal.py`. 0 application files. Light test level (root priority rule). Numbers come from `/root/p5t/*/result.txt`.

## Inventory of free-text P5 scans (REQ-1363)
| Test | Scans | Can it hit an identity name? | Action |
|---|---|---|---|
| test_a3_inv: INV-2…5 Excel heads/labels | free text `\bp5\b|cash|realised ₹|discount` | yes (the villa "GGV · Villa Block P (Premium) · P5") | changed (0c33f89) |
| test_a3_inv: JSON + drill `_words` | keys + labels, not data values | no | unchanged |
| test_a6_sal: SAL JSON `LEAK` on json.dumps | the whole answer; only 4 fields in 4 lists were dropped | yes (a "P5" flat/tower/project name in any other list) | changed (e9498f1) |
| test_a6_sal: SAL-1 Excel cells | free text; exact-name cells skipped | yes (composite "·" labels) | changed (e9498f1) |
| test_phase_a2_cus45: `says_p5` | skips NAME_KEYS already | no | unchanged |

## How the scan works now
- `tests/p5_scan.py`: `identities()` collects flat/plot/tower/project/customer/broker/sales-person values from the report's own answer (and each part of a "·" label). `strip_identity()` and `without_identity()` remove only those values before the scan. Label/name/key fields are never treated as identity, so a real P5 label still fails.
- INV adds a figure check: no P5-gated deal figure (inv.DEAL_KEYS values ≥ ₹1,000 from the P5 viewer's answer, minus figures equal to a non-deal one) may appear in any cell of the non-P5 Excel.

## Proof
| Run | Result |
|---|---|
| The order that failed on R8 (A2X sa shard_1 order) + test_a6_sal + test_phase_a2_cus45, on p5t | 413 passed, 4 skipped, 0 failed (twice) |
| M1: a P5 header (`"P5 " + first Data header`, export.py), local and reverted | 1 failed (the header check), tree clean after |
| M2: a P5 deal figure in a visible column (agreement_value written into "area" for non-P5, inv.py `_no_deal`), local and reverted | 1 failed: `INV-3 a P5 deal figure in the non-P5 Excel [('Data', 461930000), …]`, tree clean after |
| static (static gates, format, round3, error registry, lab DB guard + the 3 changed/kept P5 tests) | 58 passed |

Evidence: `/root/p5t/{order1,m1_header,m2_figure,static}/`, script `/root/p5t/mut.sh`. Closes the FORK_GUIDE backlog item "P5-scan test hardening".
