# Phase B1 report: Section-wise access (REQ-896…906, Q-163…167)

Baseline: phase-release-2. Evidence: /root/kkt_qa_archive/phase-b1/. Screenshots: memory/qa/phaseB1/shots/.

## What was built
- **One mapping source:** `backend/routers/access_sections.py` builds sections → subsections → report groups → reports. Each leaf has its See codes and its Can-change codes.
  - Main sections follow the AppShell nav.
  - Masters subsections are derived from PERMISSION_GROUPS.
  - Reports are derived at run time from the Powerful SECTIONS/_perms (REQ-771 rule), the classic v3 REGISTRY + SEGMENTS, CONTROL_ROOM and the Universal PERM.
  - Any-of report gates: a tick adds the primary code only. The others are listed as `any`, and the report still opens with them.
- **APIs:**
  - `GET /api/access/sections` (admin.role.view);
  - `POST /api/roles/{id}/sections/summary` (admin.role.view): "You are adding / removing" in section words;
  - `PUT /api/roles/{id}/sections` (admin.role.edit, the existing role-edit rule).
- **PUT rules:**
  - The same set is a no-op: nothing is written, no audit, byte-identical.
  - A stale version gets 409 "Changed by someone — reload".
  - Super Admin is locked (409 SYSTEM_ROLE).
  - Removing your own Roles access (admin.role.view/edit, admin.access_control.manage) from your own role gets 409 SELF_ACCESS_CHANGE.
  - Newly added codes must be real codes. Legacy and wildcard codes such as `report.view` (which implies P5) get 422. Codes already held are kept as they are.
  - A save writes one audit entry, `role.section_access`, with before, after and the words.
- **UI:** Roles → a role → **Section access** tab (default) | **Advanced** tab (the existing module → feature → action matrix, unchanged). Both edit the same permission list, so they stay in sync.
  - The tree has See and Change ticks per node, with Partial (indeterminate) showing what is missing.
  - A parent tick sets all its children.
  - "Same See tick also opens …" names other leaves that share a code.
  - The Special powers box comes with warnings.
  - "Also held (Advanced only)" lists advanced-only codes the role holds.
  - Review & save shows the section-words summary, then saves.
  - On a phone the tree is an accordion. Ticks are 44 × 44 px, with 0 px sideways scroll at 390 px.
- **Hub cards follow the ticks:**
  - The Universal hub section shows only with `reports.outstanding.view`. Before, everyone saw it and the API answered 403.
  - The Powerful hub cards show only the sections the user may open, via the new light `GET /api/powerful/sections` (same `_may` rule as the landing). Before, all 5 cards showed to everyone.
  - Admin still sees all 6 sections.

## Special powers (never inside a tick, Q-166)
- P5 visibility: `reports.cash_vs_account.view`.
- P5 export: `reports.cash_vs_account.export`.
- KYC full number reveal: `sales.kyc.reveal`.
- Change anyone's hold: `inventory.hold.release_any`.
- See real flat status: `inventory.real_status.view`.
- Approve waivers: `finance.waiver.approve`.
- Approve and pay refunds: `finance.refund.approve`, `finance.refund.pay`.
- Change roles and access: `admin.role.create/edit/delete`, `admin.access_control.manage`.
- Erase or purge data: `admin.data.erase`, `admin.data.purge`.
- Not codes, so shown as "not grantable":
  - "Approve own waivers" is Super Admin only (waivers.py, role-based).
  - "Agreement with P5 still due" is Owner / Super Admin only (agreement.can_override).
- The classic "Cash vs account" report node is note-only: "Needs the Special power: P5 visibility".
- Advanced only, not in the tree and kept as is on save:
  - `admin.data.backfill/backup/recompute/reseed`, `admin.demo_refresh.run`;
  - legacy `construction.photo.view`, `construction.update.undo`. These are re-mapped at run time to `construction.stage.*`, so the tree offers the canonical codes.

## Proofs
- **B1 tests** (`tests/test_b1_sections.py`): 8/8 pass.
- **Q-163:** 0 roles changed.
  - Preview snapshot: every role, raw Mongo doc identical after PUT with the same list, reversed order included.
  - Release-2 DB copy (kkt_volume archive): 8 roles, 0 not byte-identical, 0 audits written.
- **Q-164:** 0. Every AppShell nav perm, every ErpApp route perm, every classic, Powerful, control-room and Universal report code is reachable. Node ids are unique.
- **Q-165:** 0 mismatches over 10 random tick sets (seed 165). Checked per set:
  - `/auth/me` permissions equal the ticks (the nav is derived from them);
  - 18 leaves probed through a GET route guarded by exactly that code (200 vs 403);
  - 5 Powerful reports (200 vs 403);
  - every Powerful hub card (`/powerful/sections`);
  - every classic hub tile.
  - Over 100 checks per run. The only mismatch found while building was the legacy alias above, now fixed.
- **Q-166:** 0. No special code is in any node, no tick code is legacy or wildcard, no legacy expansion of a tick code reaches a special, and `report.view` is refused (422).
- **Q-167:** 30 trials on a preview copy. Open (tree + role) p50 13.4 / p95 14.5 ms; save p50 13.5 / p95 15.4 ms. Plan ≤ 300 met.
- **Harness vs phase-release-2:** 384 responses, 0 differences, 0 added fields, 14 order-only lists (tied sort keys).
- **FIN golden vs phase-release-2:** 396 responses, 0 differences, 17 order-only lists.
- **Permission matrix:** only the 3 new routes were added; 0 changed or removed. The OpenAPI snapshot was regenerated, with no breaking diff.
- **Other gates:** oldmodel 8/8, CI BUILD CLEAN, SERVED == FRESH.
- **Standalone full suite** at 1a92644 (4 shards, -n 1): 330 + 399 + 298 + 416 = 1,443 passed. The only failure is the historic f5. Q-96 IDENTICAL, peak memory 7,527 MB, no pod restart.
- **Gate fixes made during the first suite run:**
  - the mapping moved from services/ to routers/, because services must never import routers;
  - the self-lockout reuses the registered `SELF_ACCESS_CHANGE` code;
  - the summary route is audit-exempt, because it writes nothing;
  - one lab tool needed formatting.
- **Final-HEAD reruns:** harness 0 differences, FIN golden 0 differences, CI clean, SERVED == FRESH.

## What did not change
- No role's permissions: no startup sync change, and no write unless a role is saved with a real change.
- Route enforcement.
- R1 sync.
- Money, report and business logic.

## Deviations
- **JRN-490 ("only FIN-2"):** today a Powerful report is gated per code, not per report. FIN-2's code `reports.project_statement.view` also opens FIN-1, 3, 4 and 5, PRJ-1, PRJ-4 and the classic Project statement. The tree states this on the node ("Same See tick also opens …") and in the save summary. Making it per-report would mean changing enforcement, which is out of scope.

## Seed
- `tools/seed_b1.py`: role "tscheck-b1 Collections" + user tscheck.b1@kkt.in (purgeable: `--purge` deactivates).

## Files
- `backend/routers/access_sections.py`
- `backend/tests/test_audit_history.py`
- `backend/routers/roles.py`
- `backend/routers/powerful.py`
- `backend/tests/test_b1_sections.py`
- `backend/tools/seed_b1.py`
- `backend/tools/lab/b1_q163.py`
- `backend/tools/lab/b1_q163_restored.sh`
- `backend/tools/lab/b1_q167.py`
- `backend/tools/lab/r2_final.sh`
- `backend/docs/openapi/v1.json`
- `backend/security/permission_matrix.json`
- `frontend/src/components/access/SectionAccess.jsx`
- `frontend/src/pages/Roles.jsx`
- `frontend/src/pages/ReportsV3.jsx`
- `memory/qa/phaseB1/b1_report.md`
