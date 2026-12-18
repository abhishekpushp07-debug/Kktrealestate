# R8 deployment readiness (deployment_agent scan of f434edc, 00:3x UTC) — NEW vs PRE-EXISTING vs phase-release-7
status: fail (same class of findings as R7). Per finding, `git diff phase-release-7 HEAD -- <file>`:
- BLOCKER .gitignore .env patterns — file unchanged since R7 → PRE-EXISTING (live deploys with it; the platform writes .env at deploy).
- BLOCKER services/audit_archive.py:47 monthly move (copy+count check, then delete hot) — unchanged → PRE-EXISTING (R7 list: "monthly audit archive move").
- BLOCKER db.py:171-173 TTL notifications/login_events/job_runs — those lines unchanged (db.py +5 lines = owner_app_links 4 indexes, no TTL) → PRE-EXISTING (R7 list: "TTL indexes in db.py").
- WARN other TTL (idempotency/uploads/rate_limits/backups/cache) — unchanged → PRE-EXISTING.
- WARN demo_refresh nightly_loop — unchanged; DR-off proven (not registered on billpe.com) → PRE-EXISTING.
- INFO CORS allowlist — .env/cors.py unchanged → PRE-EXISTING.
- WARN OWNER_BOOTSTRAP_EMAIL / ERP_PUBLIC_URL deploy secrets — unchanged → PRE-EXISTING (live has them).
- WARN frontend/scripts/dev.js deps; cold-start build — unchanged → PRE-EXISTING (R7 list).
- WARN server.py _warm_reports / unbounded to_list — unchanged lines → PRE-EXISTING.
- NEW in server.py (+6): owner_app routers + OA2-r5 lane_keys_loop (a 15 s read-only refresh of linked key hashes; no write, no delete) — not flagged by the scan; harmless in words.
NEW blockers: 0.
