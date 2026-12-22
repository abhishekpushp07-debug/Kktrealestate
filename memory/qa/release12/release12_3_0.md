# Release 12.3.0: LR1 Launch reset

Branch `lr1` (worktree /var/lib/kkt_lab/lr1wt, on top of main d838466f = 12.2.12). Final SHA e44847a8:
- fcb81162 service + API + LAUNCH_RESET refusals + guard tests; e4f96442 Settings card; f231dfe5 plan;
  c62d65aa version 12.3.0 + openapi + Hinglish guide.
- 8e6f871f / e978589b tieout rules: the FIN-3 named exceptions are a ceiling, and the inventory ties use the
  company's first project when SGH is gone. Both were found by the rehearsals: after a reset, tieout crashed or
  failed on data that was no longer there.
- 8fa755d2 permission matrix (`<owner-only>`) + MC0 data map; 300cb138 error registry; 7e35c630 / 66f39a20 /
  d6bb7b51 / e44847a8 test and lint hygiene.

Requirements: memory/product/phaseLR1 (REQ-1880..1888, Q-1741..1743, JRN-1255..1265).
Plan: memory/qa/phaseLR1/lr1_plan.md. Guide: memory/qa/release12/launch_reset_guide.md. Evidence: /root/c1300, /root/lr1.

## What it does
- **Where:** Settings → Launch reset (`launch-reset-*` test ids). Only the company's Owner sees it.
  - `GET /api/admin/launch-reset` dry run, `POST /run`, `GET /status`.
  - Anyone else gets 403 OWNER_ONLY: no token, Super Admin, staff, an owner-app key, or a platform-acting session.
- **Dry run:** it lists what is deleted and what is kept, with counts, for the chosen switch. It writes nothing.
- **Run:** the exact phrase, the Owner's PIN and a 3-second hold, then:
  1. a verified backup (`backup_py.run`); if it fails, the run is refused, nothing is deleted and nothing is locked;
  2. lock the company first (ERP sessions, sign-in and owner app get 409 LAUNCH_RESET);
  3. company-scoped deletes, in plan order;
  4. rebuild the counters and read models for this company only;
  5. check that no deleted collection has rows left;
  6. one audit row;
  7. unlock last.
  - A run that is interrupted stays locked. Running it again finishes it.
  - A second run within 10 minutes gets 409 TOO_SOON.
- **Switch ON (keep setup, the default):** projects, towers, flats (back to Available), rates, plans, parking,
  masters, users, roles, PINs and phone links are kept.
- **Switch OFF:** project setup goes too. Users, roles, masters and phone links are still kept.
- **Kept whatever the switch (KEEP by default where it was unclear):**
  - audit_logs, which are append-only by Phase K;
  - files and uploads with no company owner;
  - other companies and global rows.
  - Numbering restarts: the first booking is BK-2627-0001 and the first receipt KKT/2627/00001.
- **first_launch:** unchanged.
- **Owner app:** the generic refusal covers it. `reactionOf` shows the server sentence "Launch reset in progress —
  back in a few minutes". No mobile change, so there is no gap.
- **Platform Owner:** this is the home company's Owner (OWNER_BOOTSTRAP), so they can reset **their own** company.
  The API takes no company parameter, and a platform-acting session is refused. This reading of JRN-1255 is flagged
  to root.

## Rehearsals (3 sets on fresh preview copies; set 3 on the final service code)
| JRN | Proof |
|---|---|
| 1255 | 403 for admin@kkt.in, accounts@, sales@ (GET + POST), the owner-app key and no token; pytest guards |
| 1256 | Settings card behind `user.lr_card` (Owner only). Preview screenshot as TS7101 Owner: the dry-run lists, the switch, the phrase / PIN and the hold (disabled until both are filled). Super Admin: lr_card false, GET 403 |
| 1257 | dry run: the DB hash is unchanged. Keep counts: 95 bookings / 91 customers / 1607 payments deleted; 5 projects / 238 flats / 93 users kept |
| 1258 | storage unreachable → refused "Backup failed — nothing was deleted", not locked, nothing deleted |
| 1259 | keep and fresh: state done, integrity OK, about 20 s (Q-1743: up to 10 min); fresh leaves 0 projects / flats |
| 1260 | wrong phrase → PHRASE_MISMATCH, wrong PIN → WRONG_PIN; no backup and no change before them |
| 1261 | during the run: staff sign-in and owner app 409 LAUNCH_RESET; after: 200 |
| 1262 | server killed mid-delete → still locked after restart (live false); re-run resumes → done; end state = the keep run's |
| 1263 | after keep and after fresh: create customer → book (BK-2627-0001) → bills → receipt KKT/2627/00001, every call 2xx; tieout PASS 579 / 436, FAIL 0 |
| 1264 | a second run 409 TOO_SOON; 1 audit row |
| 1265 | 12.2.12 vs 12.3.0 with the feature unused: FIN 396 → 0, Universal 23 → 0, routes identical, 3-boot both ways 0 |
| isolation | 8/8 other companies byte-identical in every set; the pytest two-company hash is identical |

## Gate (final SHA e44847a8; money / lab / boot on 8fa755d2, later commits = error-registry dict + tests / lint)
| Check | Result |
|---|---|
| FIN / Universal / routes 12.2.12 vs 12.3.0 | 0 / 0 / identical; twin 0 |
| Tieout (preview copy) | PASS 584, FAIL 0 |
| Boot both ways, full rebuild | every boot ok, 12/12 pages, FIN 0/0/0, 0 changes |
| Frontend | Jest 11/11, build EXIT 0 |
| Backend rs / sa / ci_build | rs 607 + 442 + 577 + 532 passed, 0 failed / sa 607 + 442 + 577 + 530 passed, 0 failed / ci_build 1 passed (all on e44847a8). An earlier run on 8fa755d2 found 3 registry / permission-matrix gaps, an unregistered error code, a literal demo password and two job-noise stamps in the isolation test; all fixed in the commits above |
| merge_check | build f3a9684d == HEAD, SERVED == FRESH == FRONTEND, openapi 200, Expo 200, GET coverage 100%, 0 leaks, 0 5xx; preview /api/health 12.3.0 · f3a9684d |
| Version / tags | 12.3.0 · merge f3a9684d / phase-lr1 (e44847a8), phase-release-12.3.0 (f3a9684d) |
| OB2 | upload 20261222T083345Z (71 files, 273 refs) + restore-check: sha_bad 0, refs_missing 0, newest tag phase-release-12.3.0 |

The 5.9 GB stop never fired. Labs were cleaned up by PID / port only. mobile/ untouched.
