# UB5: the Universal book needs the P5 right (website), report

Branch `ub5` from phase-release-8. Final tested tip `fa79357`, tag `phase-ub5`, unmerged (joins R9 after p5t).
Spec: `memory/product/phaseUB5/requirement.md` (REQ-1389…1392, Q-319, JRN-813…815).

## Change (7 files)
- `backend/routers/universal.py`: every Universal route uses `UNI = _with_p5(require_any(PERM, UNIVERSAL))`. That is today's
  guard plus `sees_p5`. Without the P5 right the answer is 403 `PERMISSION_DENIED` "Missing permission: reports.cash_vs_account.view".
  The guard keeps the `dep` shape, so the permission matrix still reads its codes (the P5 code is now listed on 11 universal routes).
- `backend/routers/access_sections.py`: the Access screen's Universal line gets a new field `also_needs`. Home company:
  "Needs P5 report right — P5 report ka right bhi chahiye". Other companies: "Needs the Cash report right too". The existing
  `note` field stays for lines that cannot be ticked (test q166).
- `frontend/src/pages/ReportsV3.jsx`: the hub's Universal section (and its `/universal/hub-figures` fetch) shows only with
  the universal code AND `reports.cash_vs_account.view`. `SectionAccess.jsx` shows `also_needs` (`sec-also-<id>`).
- Tests: new `tests/test_ub5_universal_p5.py` (4 tests). `security/permission_matrix.json` was regenerated. `test_phase_rc`'s
  Account-only hub test now expects 403 on `/universal/hub-figures` (UB5 changes this on purpose).
- Diff outside tests/security: `routers/universal.py` (+25/−1) and `routers/access_sections.py` (+17/−1) only. No engine,
  money or Customer status code changed.
- Signed `/books/{id}/dl` stays a 10-minute signed link. Only the UNI-guarded `/books/{id}/file` issues one, so a no-P5
  person can never get a link. The sweep shows an unsigned call serves nothing.

## Results (from each step's own result file)
| Check | Result | File |
|---|---|---|
| JRN-813 / Q-319: openapi sweep of every `/api/universal` route as a custom role with "Customer status" + universal code, no P5 | every route 403 (`/dl` unsigned: not 200); Customer status 200 → **0 P5 values reachable** | evidence/sa_static_results.txt (test_ub5) |
| P5 person keeps the book (custom role + P5, and Admin) | meta/run 200 | same |
| Changed-module tests (12 files) | 122 passed, 1 skipped, 0 failed | /root/ub5/focus/result.txt |
| ONE sa (4 shards) on fa79357 | 515 + 300 (10 skipped) + 466 + 385 (4 skipped) = 1,666 passed, 0 failed | evidence/sa_static_results.txt |
| Static (static gates, format, round3, error registry, permission matrix, ub5) | 50 passed | same |
| JRN-814 harness vs R8 (as Admin; includes universal run ×presets, sections, reports, hub-figures, company book) | 384 compared, 0 differences, 0 added fields, 8 order-only | evidence/golden_vs_r8.log |
| FIN vs R8 | 396 compared, 0 differences, 0 added fields | evidence/fin_vs_r8.log |
| Reports hub as "Accounts (Account only)" (lab, ub5 build, live-like copy) | Universal cards 0, toasts 0, console errors 0, API 4xx/5xx 0, error boxes 0; Admin: Universal cards 1, all else 0 | evidence/hub.json, hub-account-only.png, hub-admin.png |
| JRN-815 Access line, home | `also_needs` = UNI_NOTE home | test_ub5 |
| JRN-815 Access line, another company (new company, API answer) | `{'id': 'reports.universal', 'label': 'Universal reports', 'also_needs': 'Needs the Cash report right too'}`, no "P5" | evidence/nonhome_access_line.txt |

## JRN-815 counts (read-only: roles/users with the universal code and without the P5 right)
| Database | roles | active users | names |
|---|---|---|---|
| preview `test_database` | 5 of 118 | 5 of 107 | "Accounts (Account only)" (A1 tester, accounts.ao@kkt.in), tscheck-a2-nocanc, tscheck-a2r1-nowaiver, tscheck-a4 No-P5 Projects, tscheck-a5 No visits |
| live-like `kkt_oa2_src` | 5 | 5 | the same 5 |
| `kkt_r5_src` | 5 | 5 | the same 5 |
| `kkt_volume` | 0 | 0 | — |
All 5 are custom roles (`is_system: false`). **Shipped roles: 0.** Production was not counted (no production access).
After R9 the A1 tester's Account-only login no longer opens the Universal book. That is intended (root will brief the tester).

## Harness base2 (the same-code control) did not record
- In the gate run, `golden.sh record` wrote base (R8, 384) and then "RECORD FAILED: second dump (base2)". The compare
  against base still ran (0 diffs, so there was no noise to filter).
- **Cause (one line): port.** `golden.sh` `serve()` runs `(cd DIR && … uvicorn … &)`, so `$!` is the wrapper subshell
  and not uvicorn. `stop()` kills the wrapper and the first R8 server stays alive on port 8061 with its database. The
  second copy/serve then races it. In the gate run the second server never started (its log was not rewritten). The step failed at once, which points to the copy step racing the live old server. In a diagnostic
  re-run (no tracing, `/root/ub5/golden_diag.sh`), `ss` still showed a listener on 8061 after `stop` both times, and
  the second "serve" returned at once because the old server answered `done:true`. base2 was therefore dumped from the
  first server.
- Diagnostic: evidence/golden_base2_diag.txt. This is a harness tool bug, not an app bug. It was not changed in UB5
  (out of scope). Proposed fix for a tools pocket or R9: start uvicorn with `exec` (or without the `cd &&` list) so
  `$!` is the server, and wait until the port is free in `stop()`.
