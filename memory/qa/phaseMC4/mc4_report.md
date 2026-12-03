# Phase MC4: Other companies' wording, the Cash band and the cash pop-up (worktree `/root/wt`, branch `mc4` on `mc3-r1`)

Merged to main after MC3-r1 / MC3-r2 (merge 8570913). Merge gate below; tagged `phase-mc4`.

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

### Rules (defined in MC4)
- **Include, cash edited later** (agreement revision): the agreement value follows Account + the current Cash, and so do the GST base, the agreement card and the 10 % cap.
  - A revision keeps Cash + Account = Total. An Included booking's agreement value therefore stays the Total, and only the split changes.
  - Each cash edit on an Included booking writes **"Agreement value follows the edited cash"** to history (before/after cash and agreement value). Ignore bookings write no such row; they keep today's revision behaviour.
  - The choice also survives transfer and swap repricing.
- **Cash 0:** there is no pop-up. Pricing is identical to Ignore, and the booking stores `not_included`.
- **Account-only users:** the privacy rules are unchanged.
  - No Cash band (`{"enabled": false}`).
  - No cash history rows: "Cash limit crossed", "Cash in agreement value chosen" and "Agreement value follows the edited cash" are hidden by the existing P5 filter.
  - Powerful reports carry no cash or P5 key. An Included booking's register value is its Account figure.
  - The agreement card's agreement value is the signed agreement figure: Account + Cash when Included. This is the document itself.
- **Cancellation and refund:** the booking keeps its stored choice, and Q-210 still agrees after cancel. The cancellation deduction maths is unchanged; it uses the booking's agreed total as today.

### Evidence
- `tools/lab/mc4_q210_lab.py` on a fresh company TS7505 (seeded through the API): **20 Include + 24 Ignore bookings**, 24 checks, **0 failed**, 0 errors (`q210_lab_TS7505.json`). It covers:
  - cash shares 0 … 80 %
  - 50 flats with odd area and rate
  - GST auto / 1 / 5 / 12 / 18 % (rounding)
  - a 30 % on-booking stage, so the 10 % cap binds. The rule was written out independently and matched the raised demands on all 36 untouched Active bookings.
  - the **cap edge**: 9 Include bookings billed Account above 10 % of A and within 10 % of A + Cash
  - 6 cash edits (3 + 3), each followed, with a history row only for Include
  - a cancellation with a refund for each option
  - cash receipts up to and over the band limit
  - an Account-only user
- `tools/lab/mc4_tieouts.py` over 5 companies (`tieouts.json`):

| Company | Q-211 bookings | Q-210 bookings with a choice | Disagree |
|---|---|---|---|
| TS7505 | 49 | 49 | 0 |
| TS7404 | 45 | 45 | 0 |
| TS7303 | 53 | 48 | 0 |
| TS7101 | 5 | 0 | 0 |
| TS7202 | 5 | 0 | 0 |

- **KKT identity of the money code**, against `mc3-r1`'s own modules:
  - `price_model.compute`: 1,000 random price cards
  - `billing_rule.step` / `remark` / `overflowing` / `before_agreement_line`: 1,000 random cases
  - `_revised_price`: 300 random revisions
  - All identical to mc3-r1.
- Receipt crossing: ₹1,50,000 cash took the band to amber; ₹60,000 more gave the red notice and the "Cash limit crossed" row.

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

## Merge gate (/root/mc4_gate, tools/lab/mc4_gate.sh, HEAD 3b6875e → fixes 502dea2 + b4 test)
- Q-212 isolation proof, scratch copy (kkt_wt_src, :8031): PASS, 374 GET routes, coverage 100 %, leaks 0, 5xx 0, own signed links open, moved c= refused.
- Isolation proof, preview: PASS, same coverage, 0 leaks / 0 5xx.
- Q-210 / Q-211 tie-outs, 5 companies: TS7505 49/49, TS7404 45/45, TS7303 53/48, TS7101 5/0, TS7202 5/0 — 0 disagree.
- Q-208 API scan (TS7303): 312 routes, 79 PDF / Excel, 0 forbidden shown, 5xx 0. Screens: 49, 0 forbidden, 0 errors.
- Q-209 KKT vs `phase-mc3-r1` (e98aa64): harness 384 responses (PDF text included) 0 differences, 0 added fields; FIN 396, 0 differences, 0 added fields (order-only tied-key lists only, as at MC3-r2).
- CI build clean; SERVED == FRESH.
- Full suite, standalone: 1564 passed, 2 failed — both investigated and fixed:
  - `test_backend_imports_sorted`: `import re` order in infra.py from MC3-r2 → ruff I fix (502dea2).
  - `test_b4r1_running_row_whose_holder_is_gone_is_failed_at_once`: test race, not MC4 — the run writes its final state and its `finally` releases `backup:now` a few ms later; the test now waits for its own lock (same `at`) to go.
- Full suite, replica-set strict: 1567 passed, 0 failed. Q-96 IDENTICAL in both modes.
- Worktree pre-merge run (unsharded -n 4 under extra load): 18 failures — 4 real MC4 artefact gates fixed in 1585eb0 (openapi snapshot, permission matrix, data map, KKT UI-word scan exemption for the 3 Standard-English-only surfaces with a gating test); the other 14 all pass serially (load, mongod ~409-connection cap, in-suite proof seeing other workers write KKT).

## MC4-r1 (tester iteration_71: Roznamcha title "roznamcha." on a Standard English company)
- Fix: `pages/Roznamcha.jsx` title through the wording layer (`std("roznamcha.")`): Standard English "cash day book.", KKT "roznamcha." (checked on preview). The layer now maps any case: frontend (display only) lowercase + UPPERCASE; backend UPPERCASE always, lowercase only in prose / documents, so code tokens (`finance.roznamcha.view`, `/roznamcha?date=…`, `kkt-erp`) never change (REQ-1060). Also fixed: "view roznamcha" Home link, access-control labels "View / Deposit / Opening balance roznamcha".
- Scans are case-insensitive. The screen scan also reads document.title, every toast shown (read after the wording layer), aria-label / aria-placeholder / aria-description / placeholder / title / alt; new `tools/lab/mc4_literal_scan.mjs` runs every frontend text literal (toasts, empty states, action-only labels) through the layer.
- Gate (/root/mc4r1_gate, tools/lab/mc4r1_gate.sh, HEAD 799c29a): literals 306 files, 231 with a word, 0 left · API TS7505 312 routes + 79 PDF/Excel, 0 shown, 5xx 0 · API TS7404 312 + 79, 0 shown, 5xx 0 · screens TS7303 49, 0 · screens TS7505 49, 0 · KKT harness 384 0 differences / 0 added · FIN 396 0 / 0 · CI clean · SERVED == FRESH. Stored codes listed apart are permission codes, routes, event / surface keys and the users' own e-mail addresses.
