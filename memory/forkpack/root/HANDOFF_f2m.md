# F2M fix pocket (REQ-1327…1329, Q-302, JRN-779/780) — resumable
- branch f2m (from phase-release-8), worktree /root/f2mwt. Commits: 5249cf2 tests first, f892c28 fix (fin2.py l.52 text + l.155 held = D.cheques_in_hand(q, t)).
- /root/f2m/chain.sh (running): waits BK3 GATE DONE → BK3 golden rerun (/root/bk3/gate/final2) → /root/f2m/gate.sh.
- gate.sh steps (resumable, OUT /root/f2m/gate/steps.txt): tf_r8 (expect FAIL) · tf_f2m (PASS) · oa_probe (OA FIN-2 R8 vs f2m diff, 100-day probes live-like + volume) · boot · proof_vol · final (harness 384 + FIN 396 vs R8 — expect only FIN-2 in_hand diffs) · speed1-3 · sa · rs · shuf · static.
- Then: tag phase-f2m, report memory/qa/phaseF2M/f2m_report.md (docs-only on main), bundle (with bk3+f2m branches), remove worktree keep branch.
- Next pocket: OA3a (docs committed 1974950).
16:3x F2M gate started (after phase-bk3 tag). node_modules symlink + frontend/.env copied into f2mwt (untracked, ignored).
- oa_probe: OA half failed (device id 7 chars < 8) → oa_only.sh queued after the gate; probes 100/100 + 100/100 in-hand equal
- harness 383 (not 384): missing case = book:company.pdf → POST /api/universal/books answered 507 DISK_LOW (/app free 1557 MB < 1.5 GiB; /app and /root share one disk). Freed: a2xwt removed (commits kept on branch a2x; re-add for A2X). golden_rerun.sh queued after oa_only.
- R9 backlog note: FIN-2 drills tie order (40 order-only vs BK3 17) → evidence for "equal-date list tie-break, stable key".
- 18:2x bundle refreshed (heads a2x a01634a, f2m f892c28, oa3a 25a6af5); oa3awt removed (clean, on branch+bundle); __pycache__ cleared → /app 2322 MB free (≥ 2 GB rule for harness)
