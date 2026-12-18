# SEC1 (`sec1`, P15 = WPF2b): the website's project-scope gaps. Gate report

**Branch and lab**
- `sec1` branches from **phase-release-12.1.0** (d9faa7e). Not merged; 12.2.0 takes it.
- Lab: `tools/lab/sec1_lab.py` reuses the WPF2a method (`wpf2a_lab.py`: seed, scope, run1, cmp) with the SEC1 targets, plus a read probe and a cross-company probe.
- Runner: `memory/qa/phaseSEC/lab/sec1_run.sh`. Each run uses one new fresh copy of preview (private mongod 27141, :8092). `SRV=/app` serves 12.1.0 for the before runs. Evidence: `evidence_sec1/`.
- Fix rule (REQ-1723): right after the record is loaded, the website's own `ensure_project_access(user, project)` → 404 outside the scope. Unfiltered lists keep only the person's projects (`project_scope_filter`); files and cms also keep company-level rows that have no project. A record with no project by design (a company-wide notice) gets no new rule.

## Probe on 12.1.0 (before): the Owner held to one project, on another project's record
| Target | Before | After (sec1) |
|---|---|---|
| WB-L2a credit-note PDF `GET /api/waivers/{id}/credit-note.pdf` | **open** (200) | 404 |
| `POST /api/payment-plan-assignments` (plan assign) | **open** (201, written) | 404, 0 writes |
| `POST /api/site-visits` (visit create) | **open** (201, written) | 404, 0 writes |
| `POST /api/notices` (notice create, `project_ids`) | **open** (201, written) | 404, 0 writes |
| `PATCH /api/projects/{id}/stage-sequence` | closed (404, nothing written) | unchanged |
| `POST /api/flat-cost/apply-many`, another project | closed (its own `ensure_project_access`) | unchanged |
| `apply-many` by the all-projects Owner on **another company's** flat | closed: 404 "One or more flats not found", nothing written | unchanged |
| `GET /api/reports/upcoming-dues` | **open**: filtered and unfiltered (the other project's booking numbers) | filtered 404, unfiltered 0 rows of it |
| `GET /api/files` | **open**: filtered and unfiltered (the other project's file ids) | filtered 404, unfiltered 0 |
| `GET /api/reports/waiver-register` | **open** when filtered by the other project (unfiltered was scoped) | 404 |
| `GET /api/messaging/reminder-log` | **open**: filtered and unfiltered (the other project's row) | filtered 404, unfiltered 0 |
| `GET /api/demands/calendar?project_id=` | **open**: the explicit project replaced the scope filter | 404 |
| `GET /api/site-visits/availability?project_id=` | **open** (200) | 404 |
| `GET /api/cms/{coll}` | **open**: filtered and unfiltered (a banner of the other project) | filtered 404, unfiltered 0 |

- The probe is sensitive: each read showed the other project's rows to the all-projects Owner first. Markers: booking numbers, file ids, waiver numbers, the project's name and the cms id. For the calendar's totals, the check is "the same answer as the all-projects Owner".

## Quality requirements
| Q / JRN | Must | Measured | Result |
|---|---|---|---|
| Q-1666 Exposure.CrossProject / JRN-1092 | 0 | After sec1: the 3 writes and 8 reads above → **404** for another project, filtered and unfiltered, **0 rows** of it, **0 writes**. Scope matrix on the writes (one-project partner, two-project Accounts, the all-projects Owner × inside / outside): outside **6 / 6 = 404**, 0 written. | PASS |
| Q-1667 Trust.Unchanged / JRN-1093 | 0 differences | Two identical copies, 12.1.0 (`/app`) vs sec1, with the same seed and the same calls in the same order. **Writes:** 18 in-scope calls (Owner, Accounts, partner; ≥ 5 per route), **18 / 18 equal**: plan assign 5 × 201 + 1 × 409, visit create 3 × 201 + 3 × 409, notice create 6 × 201. **Reads:** 48 in-scope calls (Owner with all projects, 1 project, 2 projects; 6 per read), **48 / 48 equal**. | PASS |
| (scope run) | | In scope: every call got the website's own answer. One in-scope Accounts plan assign answered **409 PLAN_STAGES_MISSING**, the website's own rule for that block's plan, not a scope refusal. The same call is equal on 12.1.0 (Q-1667). | note |

- **What equal means:** the answers and the rows. Lab-made values are fixed so they match on both copies: the visit phone comes from the record id, and a signed file link's `?exp=` is masked.

## Tests
- `tests/test_sec1_scope.py` (3 static checks: each fixed route checks the scope before its write or answer; the unfiltered lists keep only the person's projects) + the scope / visits / files / waivers / WPF2a / WPS / format / static / openapi / MC0 tests: **77 passed**.
- One full suite on c6485f6 (4 × 1): **2,067 passed, 14 skipped, 0 failed** (459 + 4 skipped / 616 + 3 skipped / 475 + 7 skipped / 517).

## Notes
- **A mistake (reported to root):** I ran 3 static tests with plain pytest and /app's .env.
  - conftest snapshotted preview into `kkt_test` (the test DB) and ran its session-start debris cleanup on preview.
  - Preview equals the pre-cleanup snapshot on every cleanup target: 0 MFA users, 0 TEST_ blocks, 0 debris customers, 143 customers, 16 blocks, 326 flats. So preview did not change; `kkt_test` was overwritten.
  - Tests now run only through the private harness.
- `apply-many` loads flats by id with no company filter, yet another company's flat gets 404. This was proven on the copy, not by reading the code path.
