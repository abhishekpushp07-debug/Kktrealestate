# MC2 progress (for continuity)
Plan: mc2a platform-only controls → mc2b create-company flow (+ email code, signup switch, template, purge tool) → mc2c console (/platform, suspend, Owner PIN reset) → Q-197 scan, gates, tag phase-mc2.
- mc2a: path-prefix guard in deps.get_current_user (services/platform.py PLATFORM_PATHS); /auth/me platform_company/platform_owner; frontend hides platform cards.
