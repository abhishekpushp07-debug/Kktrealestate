# Release 12.2.12: REF1 one refund rule + CAP1 no silent caps

Branches (worktree /var/lib/kkt_lab/ref1wt, on top of main 9c9b52f7 = 12.2.11):
- `ref1` 3e4b875b: REF1.
- `cap1`: be164981 CAP1; 617b8f95 version 12.2.12 + openapi + ORD5 REQ-id renumber; 5c0123f7 12.2.11 record id fix;
  e0acc972 REF1 follow-up (Universal reads cancelled bookings in booking order).
- Merged as 7076d0ac. The money / lab / boot runs were on e0acc972; the suites ran on 5ad3aa80, which only wraps one test line.

Requirements: memory/product/phaseREF1 (REQ-1866..1869, Q-1736 / Q-1737, JRN-1250..1254).
- The ORD5 ids that clashed were renumbered to REQ-1870 / 1871 and Q-1738.

Evidence: /root/c1212.

## REF1: one refund rule (`services/refund_rule.py`)
- **What counts as a refund.** Per cancelled booking, a refund is a parent record. Its split children (Account / Other
  parts of a Mixed payout) are parts of that refund, never refunds of their own.
- **Paid, owed, status.**
  - Paid = Σ over the Paid parents of amount_total (else amount), paid on or before the day.
  - Owed = payable − paid, never below 0.
  - Status = Paid if any parent is Paid; otherwise the latest parent by created time, then refund number.
- **Used by:**
  - Universal: refunds owed, the towers column and total, every preset and section, Company summary, xlsx / PDF book,
    and so the owner app's UNI-BOOK.
  - The classic Cancellations report: screen, CSV, PDF.
  - CUS-2 / CUS-5 cancelled (refund paid / pending).
  - FIN refunds owed (full view).
- **Unchanged:** the Account-only view of FIN, which works per bucket of the split.
- **Fixture** (tests/test_ref1_refunds_caps.py, a company of its own):
  - (a) a Paid refund split into 2 parts;
  - (b) a Pending refund;
  - (c) two non-Paid refunds, with the newer one stored first.
  - On 12.2.11: Universal and classic Cancellations FAIL. On 12.2.12: all pass. CUS-2 was already right on 12.2.11.

## CAP1: no silent caps
- These lists now read every row, sorted in the database:
  - cancellations (was `.to_list(500)`);
  - sales-leads (was 5000);
  - payment-plan assignments (was 500);
  - project-structure and tower-sales flats (was 20000).
- Outstanding keeps its real on-screen page size (REPORT_VIEW_MAX 2000).
  - The heap now keeps the true top N by due desc, then booking ascending, so ties no longer follow the read order.
  - The page says **"Showing N of M rows · the CSV has every row"** (website Reports, `report-truncated`).
- None of these capped lists appears in the owner app.
- **Fixture:** 501 cancellations, 5001 leads, 501 assignments, 20001 flats, and 2001 equal-due bookings stored in
  descending order.
  - On 12.2.11: FAIL (cancellations 497 / 501; outstanding cut the wrong row).
  - On 12.2.12: pass (every row present; outstanding 2000 of 2001, the last booking number cut, truncated = true).

## Differences 12.2.11 → 12.2.12 (one fresh preview copy)
| Check | Result | Cause |
|---|---|---|
| FIN golden (396) | **0** | none |
| Universal 23 (+ as-of) | **14**, all refunds owed | **split refund**: BK-2526-3885, refund Paid in 2 parts, owed ₹3,10,278 → ₹0. Tower A refunds owed ₹3,10,278 → ₹0; total ₹31,11,619 → ₹28,01,341. Seen in company / finance / inventory / project, the advances / towers sections and the Company summary |
| Touched classic / v3 routes (cancellations, sales-leads, assignments, structure, outstanding, cancelled-customers ±as-of) | **identical** | no cap is reached on this data |
| 3-boot twin 12.2.12 | FIN 0 / 0 / 0 and Universal 0 / 0 / 0; routes identical | — |
| Reverse-read probe on the touched routes | classic / v3: 0 (45 none, 2 noise-clean). Universal + owner app: refunds owed and towers identical on every read order. 12.2.11 on the same copy: 13 VALUE (refunds owed) | Left: the ORD5b order-only lists in the Universal inventory / customers sections (not touched here), and a drill-token expiry second (clock) |
| Tieout | PASS 584, FAIL 0 | |
| Boot both ways with a full rebuild per boot | 12.2.11 → 12.2.12 → 12.2.12 → 12.2.11: every boot ok, 12/12 pages, FIN 0 / 0 / 0, full rebuild 0 changes | |
| Frontend | Jest 11 / 11, build EXIT 0 | |
| Backend rs / sa / ci_build | rs 501 + 597 + 419 + 637 passed, 0 failed. Shard 1 first failed 8, all in tests/effects and the home bundle (a flat already Booked; ₹5,20,000 today), right after an aborted run; a clean re-run passed 501 / 0 / sa 501 + 597 + 417 + 637 passed, 0 failed / ci_build 1 passed | |
| merge_check | build 7076d0ac == HEAD, SERVED == FRESH == FRONTEND, openapi 200, Expo 200, GET coverage 100%, 0 leaks, 0 5xx | |
| Version / tags | 12.2.12 · 7076d0ac / phase-ref1, phase-release-12.2.12 | |
| OB2 | upload 20261222T030200Z (70 files) + restore-check: sha_bad 0, refs 270, none missing, newest tag phase-ref1 | |

Owner rule: all data is test data and is reset before the 15 Jan 2027 launch, so rules only. Guards: the 5.9 GB stop
never fired. Kills by lab PIDs / ports only. mobile/ untouched.
