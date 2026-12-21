# Release 12.2.5 — DEP (dependency security) + LOGO1 (the owner's ruby KKT logo)

Candidate `cand1225` = main `7af760c8` + `dep` + `logo1` + version 12.2.5. Gate run alone on private copies.
Mobile (`mobile/`) untouched (out of DEP scope; Hindu app: 0 logo references).

## What ships
| commit | what |
|---|---|
| c4eeebb0 | DEP0 triage (read-only): pip-audit 57 unique / yarn audit 43 unique advisories, reachability R1–R4, group order |
| b6556d71 | B1 (R1 patches): pymongo 4.18.3, dnspython 2.9.2, pypdf 6.21.4 |
| 1a250ea3 | B2 (R4 cleanup): python-jose + ecdsa removed (no import anywhere, nothing requires them); pyasn1 0.6.5, oauthlib 4.0.1, filelock 4.3.0 |
| 11e2331f, 6be371e5 | B3: FastAPI 0.116.2 + Starlette 0.48.0 (minors) + our streamed body cap (chunked bodies too, 413 in our shape) + explicit max_files / max_fields / max_part_size on every form parse |
| 35146577 | B3b: Range guard on every route (CVE-2025-62727): one plain byte range passes; 2+ ranges, > 100 chars or malformed → 416 RANGE_NOT_SATISFIABLE before Starlette parses it |
| ac4618c0 | F1: react-router-dom ^7.18.5 (7.18.8), zod dropped (never imported; build, lint, jest pass without it) |
| 9ae23042 | F2: our resolutions bumped (websocket-driver, http-proxy-middleware, launch-editor, qs, serialize-javascript); 9 more re-resolved inside existing ranges |
| 545273fe | LOGO1: ruby KKT logo cut from the original pixels (Day + Night, same file names) + `kkt_logo_ruby_master.png`; collapsed-sidebar size class |
| a8dc138d | version 12.2.5 + openapi |
| 8e4c9b65, b8b3b8c2, 3a60f553, 1d021142, ae3ac528, 34c91e49, 756491e3, dd273122, db2edc2f | SEC2 lab only (live-data / harness drift; a Range row; format) |
| (this commit) | FLK-S1 diagnostic plugin `backend/tools/lab/flake_diag.py` (lab only) + release docs |
| 8e62c669 | DEP audit method fix (lab tool `tools/lab/dep_audit.sh`: requirements.txt AND installed venv, both kept) |

## Gate (cand1225)
| check | result |
|---|---|
| backend suite, standalone (sa) | **2126 passed, 14 skipped, 0 failed** (4 shards on 3a60f553; the first shard-2 run had 1 failure: the 160-char format gate on 2 new SEC2-lab lines → fixed in ae3ac528, shard 2 again: 524 passed) |
| backend suite, replica set (rs) | **2128 passed, 12 skipped, 0 failed** |
| new tests | test_dep_body_cap (31), test_dep_range_guard (3): chunked oversize 413 before full buffering; too many fields/files 400/413; one byte range 206 on the export download (`bytes=0-99`, `bytes=100-`, `bytes=-50`); 2+ / long / malformed ranges 416; 5,000 overlapping and 5,000 disjoint ranges 416 in < 0.5 s; /api/health with 2 ranges 416 |
| FIN golden + Universal twins (12.2.4 vs 12.2.5, one fresh preview copy) | 396 responses, **0 differences**, 0 added fields; Universal 23 presets (+ as-of) **0 differences** |
| boot 12.2.4 → 12.2.5 → 12.2.5 again → 12.2.4 (one copy) | every boot ok, startup done, transactions on, 12/12 pages; FIN 0 differences each way (24 order-only lists, the same in 12.2.4 → 12.2.4) |
| SEC2 matrix (same lab, fresh copies, both arms) | 12.2.4: 638 probes PASS, 0 failed; **12.2.5: 638 probes PASS, 0 failed, idle writes none**; 675 rows, same probe set; 33 differences: 32 × k2 (oversize body: 12.2.4 422/401/413-file → 12.2.5 413 PAYLOAD_TOO_LARGE before parsing) + the Range row (12.2.4, Starlette 0.37: 200 in 19 ms, Range ignored; 12.2.5: 416 in 2 ms, one plain range 206) |
| sign-in burst (bcrypt off the event loop) | 3 × 20 sign-ins, all 200, p95 3.75–3.83 s, max 4.03 s |
| PDFs (pypdf 6.21.2 → 6.21.4) | pages + text identical, 3/3 bytes-identical |
| website | yarn build OK; jest 8/8; lint fails identically on main (pre-existing) |
| openapi / owner-app docs | no breaking diff; `owner_app_docs --check`: match |
| audits, installed venv (tools/lab/dep_audit.sh) | pip-audit 42 unique = litellm 24 + pip 6 + setuptools 2 + orjson 4 + Starlette 6 (CVE-2025-62727 guarded + 5 with 1.x-only fixes); requirements.txt view: the resolver can't reach the Emergent wheel index for -r (logged); yarn audit **43 → 7** (0 critical) |
| logo slots (LOGO1) | 360–1440 px, Day + Night, before vs after: 0 out of slot, 0 overlaps (memory/qa/phaseLOGO1/) |

## Security residuals (recheck at every release)
- **CVE-2025-62727 (Starlette Range, fix 0.49.1)**: mitigated by our Range guard (B3b). Unguarded, 5,000 disjoint ranges on a
  FileResponse cost 1.6 s server CPU per request on Starlette 0.48 (8,000: 2.3 s); guarded: 416 in 2 ms
  (`memory/qa/phaseDEP/range_guard_timing.txt`). Starlette 0.49.1 needs a FastAPI minor → backlog, with the Starlette 1.x pocket.
- **Starlette 0.48.0: 5 more advisories** with 1.x-only fixes: mitigated by the B3 body cap + explicit form limits (GHSA-82w8 covered by the form limits).
- **orjson: 4 advisories, no fixed release exists**; we only serialise our own data. Recheck each release.
- **litellm 1.80.0: Emergent platform wheel** (pulled in by emergentintegrations, URL-pinned; 24 advisories, fixes 1.88.6+). We can't change it; recheck each release.
- **pip 24.0 / setuptools 79.0.1**: venv tooling, not loaded by the app.
- **Website build tooling: svgo (2 high + 1 moderate), css-what, glob**: react-scripts 5 build-time only, not shipped to browsers; not forced (no CRA eject / bundler change).
- **LOGO1 Plan miss (Q-1724)**: night WebP 42.4 KB > Plan 35 KB (Must ≤ 60 met); day 30.9 KB.
- Audit method gap fixed: DEP0 audited requirements.txt only (it skips URL-pinned wheels and tooling). From now on both views.

## Open item
- **FLK-S1** `test_statement_needs_customer`: 1 unexplained failure in 47 runs (B2 suite, standalone mode, 09:51–09:57 UTC
  2026-12-20, memory 6.3–7.3 of 8 GB); not reproduced isolated 20 + 20 or shard 3 + 3; excluded by experiment: startup race,
  ledger-rebuild gap (37 reconcile passes polled, 0 empty), sort order (first option always the same customer). No test
  change without a proven cause. A lab-only diagnostic plugin (`/root/dep/diag/flake_diag.py`, never in app code) records
  what the test saw in every sa + rs suite from 12.2.5 on. In the 12.2.5 gate it passed both times (sa + rs), first option the same customer, 38 lines.

## Merge (MERGE GO pre-approved if the gate was all green: it was)
- main fast-forwarded to `c7c96111` (2026-12-21 ~04:05 UTC); tags `phase-dep`, `phase-logo1`, `phase-release-12.2.5` on it.
- Preview serves 12.2.5: live venv got the changed pins (FastAPI 0.116.2, Starlette 0.48.0, pymongo 4.18.3, dnspython 2.9.2,
  pypdf 6.21.4, pyasn1 0.6.5, oauthlib 4.0.1, filelock 4.3.0; python-jose + ecdsa removed; pip check clean; every requirements
  pin present), `yarn install --frozen-lockfile` (react-router 7.18.8, no zod), backend + frontend restarted:
  `/api/health` 12.2.5 build c7c96111, startup done; `/api/openapi.json` 200; `/brand/kkt_logo_*` 200; login shows the ruby logo;
  a 2-range header on `/api/health` → 416.
- `merge_check`: SERVED == FRESH, FRONTEND == HEAD, Expo preview 200, 428 GET routes 100 % covered, leaks 0, 5xx 0.
- OB2 off-box: upload stamp `20261221T041125Z` (282 MB, bundle rebuilt); restore-check: 70 files, sha_bad 0, 232 refs, missing 0,
  local refs changed since upload 0.
- test_credentials.md unchanged and current (admin@kkt.in sign-in 200 on preview).
