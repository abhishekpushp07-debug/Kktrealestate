# Phase R1 — Universal reports · PAUSED checkpoint

Paused on root's instruction (Supabase media pipeline first). Feature is OFF:
`frontend/src/lib/flags.js` → `UNIVERSAL_READY = false` hides the hub entry (ReportsV3) and the
`/reports/universal` route. Backend `/api/universal/*` is registered but permission-gated and unlinked.
No heavy runs active. Served bundle NOT rebuilt (old bundle has no Universal UI).

## Done (WIP, smoke-level only — no gates run)
- Backend: `reports_universal/engine.py` (rows from existing reports_v3 per-booking defs, no new money math),
  `views.py` (sections, presets, insights, ties, the 4 reports), `book.py` (ReportLab PDF book + openpyxl xlsx),
  `routers/universal.py` (meta, run, reports/{key}, books start/poll/file, saved views; Mongo chunk store, TTL 24 h, cap 3/company,
  reuse by selection+data stamp — book generation writes no audit so the stamp stays stable).
- Smoke: hub/run/4 reports 200 in 28–45 ms (preview); PDF 92 pages ≈200 KB 0.7 s; xlsx ≈22 KB; reuse returns same job id.
- Frontend: `styles/universal.css`, `components/universal/Sections.jsx`, `components/universal/Reports4.jsx`,
  `pages/Universal.jsx` (filters, presets, section picker, saved views, book buttons, 4 report tabs). ESLint clean. Not screenshotted.

## Resume here (in order)
1. Flip `UNIVERSAL_READY` only when R1 is accepted; first screenshot `/reports/universal` both themes, fix layout.
2. Replace ✓/✗ in `book.py` tie table with Noto-safe glyphs (or verify Noto has them); check reduced-motion sparkle.
3. Ruff: 23 remaining in reports_universal / routers/universal.py (B008 = project pattern, check repo config; SIM222 `or True` in views.py; RUF028 `# fmt: skip` inside expressions).
4. Regenerate `docs/openapi/v1.json` + `security/permission_matrix.json` for new routes; error codes already in `errors.py`.
5. Low-disk guard (stop book build if /app free < 1.5 GB) — verify in `routers/universal.py` before any volume build.
6. Tests `tests/test_phaseR1.py`: Regular+Family=All, Σtower=project=company, no negative due/Advance, KPI ↔ Outstanding/Collections/
   Customer status/Inventory/Bills raised, cap/TTL/reuse/restart, no File-storage writes, PDF page scan (Q-82), xlsx shape.
7. Gates per root R1 brief: affected SA+RS, full SA, tieout preview/medium/volume, equivalence 0 diffs (50), ≤300 ms, book time + peak RSS
   preview & volume (Q-81), ESLint, bundle rebuild, served check, PNG page inspection.
8. Write `qa/phaseR1/report.md`, PRD, HANDOFF, tester seed facts.

## Disk
/app 62 % used, 3.8 GB free. Scratch DBs `kkt_3s_tools`, `kkt_r0_drill` dropped; old QA logs/screens moved to /tmp
(still in git history). Kept: test_database, kkt_medium, kkt_volume, old-model copy, `backups_oldmodel/` (99 MB, untracked), newest preview backup.
