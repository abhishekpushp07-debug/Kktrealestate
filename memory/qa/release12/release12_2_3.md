# Release 12.2.3 — READY (waiting for MERGE GO)

12.2.3 = 12.2.2 + **SPD1** (speed) + **F3** (empty numeric key). Backend only; `frontend/` and `mobile/` are unchanged. No migration.
Candidate: branch `cand1223` (app SHA e9ded4bd). Full proof: `memory/qa/phaseSPD1/spd1_report.md`.

## For the owner (plain English)

- **Faster pages when someone signs in.** Before, every staff sign-in froze the whole server for about a fifth of a second, and everyone's pages waited. Now sign-in runs to one side. With one person signing in while ten work, booking pages, the inventory grid and reports open 37–73 % faster in the slowest 5 % of cases.
- **The bookings list does less database work.** Test bookings still sort last, exactly as before. The list now counts them in one pass instead of two, so pages opened right after it are no longer held up.
- **A blank setting no longer stops the server.** If a number setting is left empty, the server uses its normal default.
- **Money:** every money screen, the FIN set and the Universal reports give the same numbers as 12.2.2 (0 differences).
- **If anything looks wrong:** redeploy 12.2.2. It starts cleanly on data 12.2.3 has touched, and all key pages work.
- **First start after the deploy:** the usual one-time checks re-run because the version changed, about 6 seconds at KKT's size. A second start runs none.

## Gate numbers

- Suites `sa` 2109 / 14 / 0 · `rs` 2111 / 12 / 0
- Speed meter (corrected): every screen within +4.2 points of 12.0.2 after noise. Signer meter: −37 … −73 % vs 12.0.2, −52 … −59 % vs 12.2.2.
- Upgrade 12.2.2 → 12.2.3 → 12.2.2: clean, 12/12 pages, FIN 0 differences. Sign-in burst of 20: max 3.96 s, 0 errors.
