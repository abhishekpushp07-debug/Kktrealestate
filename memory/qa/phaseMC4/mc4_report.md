# Phase MC4: Other companies' wording, the Cash band and the cash pop-up (worktree `/root/wt`, branch `mc4` on `mc3-r1`)

Not merged. /app stays frozen at `phase-release-5`. Merge order after the publish: mc3-r1 first (full gates + root's tester), then mc4.

## Sub-pockets
| Commit | Pocket | What |
|---|---|---|
| 02a50e2 | MC4-a wording layer + map | company profile `wording` (`kkt_classic` home / `standard_english` others, set at signup); one map (`services/wording.py`, mirrored `frontend/src/lib/wording.js`); API JSON boundary, screens (DOM layer from AuthContext), PDFs (ReportLab), Excel (openpyxl), messages (`p5()`); new cash receipts `{PREFIX}/CR/{FY}/{SEQ}`; map in `wording_map.md` |
| 09c9135 | MC4-b Cash band | booking page, receipt entry (before + after), Customer 360; green < 75 % ≤ amber < 100 % ≤ red; s.186 line + s.185 note verbatim; warns, never blocks; red notice + "Cash limit crossed" history row per receipt at/over the limit; viewers without P5 rights get no band (history row hidden by the existing P5 filter) |
| 5d60016 | MC4-c pop-up + money | wizard "Book" → "Include cash component in agreement value?" (Include greyish white, Ignore red) → Ignore asks "Make Ignore your default always?"; closing = Ignore; Settings → Bookings switch; Include = Account + Cash for that booking: price card agreement value, GST base, agreement card, 10 % cap (`billing_rule.cap_base`), kept through revise / transfer; stored `cash_in_agreement` on the booking, shown on the summary, history rows |
| 18d559c | MC4-d scan | `tools/lab/mc4_wording_scan.py` (every GET route + every Powerful PDF / Excel + every universal book) and `tools/lab/mc4_screen_scan.py` (49 screens + print pages in Chromium); export worker process carries the wording; page titles mapped |
| 3ab38ac | proof guard | `isolation_proof.py` in-process jobs / session mint always use `--db` |

## KKT (Q-209)
- Nothing runs for KKT: `wording.profile()` returns classic for the home company without a database read; `/auth/me` and booking payloads get no new field; no band (`{"enabled": false}`), no pop-up, `cash_in_agreement` is never stored, `cap_base` = Account.
- Harness vs the Release-5 golden base (c28ce7c): 384 responses, 0 differences, 0 added fields (company book PDF included).
- FIN golden: 396 responses, 0 differences, 0 added fields.
- Still to run at the merge gate vs `phase-mc3-r1`: Q-96, tie-outs, identity, PDF text diff.

## Standard English (Q-208)
- API scan, TS7303 (fresh company seeded after MC4): 312 GET routes, 79 PDF / Excel files, **0 forbidden words shown**, 0 errors. 4 stored codes left as they are (route paths `…/ask-p5` in the access registry).
- Screen scan: 49 screens and print pages, **0 forbidden words**, 0 errors.
- Companies seeded before MC4 keep their already-issued `P5/2627/…` receipt numbers (stored values never change, REQ-1060); new ones are `TS/CR/2627/…`.
- Emails in the test sink (signup code, owner reset, PIN notice): 0 forbidden words.

## Money and band (Q-210, Q-211)
- `tools/lab/mc4_money_lab.py` books one Include and one Ignore booking plus a cash receipt each.
  - Include: total agreement value ₹41,48,174 = A + P ₹41,07,103 + 1 % GST.
  - Ignore: ₹31,11,130 = A ₹30,80,327 + GST.
- `tools/lab/mc4_tieouts.py`:
  - TS7303: Q-211 7 bookings, 0 disagree; Q-210 2 bookings with a choice, 0 disagree.
  - TS7101: Q-211 5 bookings, 0 disagree.
- Receipt crossing: ₹1,50,000 cash took the band to amber; ₹60,000 more gave the red notice "Cash for this booking is now ₹2,20,303 — above the ₹2,00,000 limit" and the "Cash limit crossed" row.

## 390 px (REQ-1069)
- `tools/lab/mc4_390.py`:
  - Booking page band: scrollWidth 390, no sideways scroll.
  - Settings → Bookings: scrollWidth 390, switch row 49 px.
- Pop-up buttons are `min-h-[44px]`, full width on a phone.

## Tests
- New suites: `test_mc4_wording.py` (6), `test_mc4_band.py` (2), `test_mc4_money.py` (3). All pass.
- MC4 plus related suites (`-n 4`): 243 passed, 3 failed:
  - `test_f5_project_statement_needs_project`: historical baseline.
  - 2 MC1 lock tests: they share state under parallel workers and pass alone.
- Frontend: `CI=true yarn build` clean; eslint 0 errors.

## Incident (reported to root)
- The proof's in-process job step and session mint used `DB_NAME` from `.env` (test_database) instead of `--db`.
- Preview DB writes:
  - 6 job_runs rows
  - recomputed derived summaries
  - 1 minted 10-minute refresh token (expired)
  - 1 `session.minted` audit row
- Fixed in 3ab38ac. Cleanup waits for root's decision.

## Open
- Q-212 (isolation proof incl. own_links after MC4): rerun on the scratch copy in progress.
- Root's tester after merge: the wizard pop-up end-to-end in the browser (Include / Ignore / default / close).
