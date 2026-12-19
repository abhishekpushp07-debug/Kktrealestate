# Release 12.2.3 — MERGED (orchestrator MERGE GO)

12.2.3 = 12.2.2 + **SPD1** (speed) + **F3** (empty numeric key). Backend only; `frontend/` and `mobile/` are unchanged. No migration.
Main fast-forwarded to `cand1223`. Full proof: `memory/qa/phaseSPD1/spd1_report.md`. Owner deploy note: `owner_deploy_12_2_3.md`.

## For the owner (plain English)

- **Faster pages when someone signs in.** Before, every staff sign-in froze the whole server for about a fifth of a second, and everyone's pages waited. Now sign-in runs to one side. With one person signing in while ten work, booking pages, the inventory grid and reports open 37–73 % faster in the slowest 5 % of cases.
- **The bookings list does less database work.** Test bookings still sort last, exactly as before. The list now counts them in one pass instead of two, so pages opened right after it are no longer held up.
- **A blank setting no longer stops the server.** If a number setting is left empty, the server uses its normal default.
- **Money:** every money screen, the FIN set and the Universal reports give the same numbers as 12.2.2 (0 differences).
- **If anything looks wrong:** tell the orchestrator. Publishing the 12.2.2 tag is not possible from the UI. (Lab proof: 12.2.2 starts cleanly on data 12.2.3 has touched, and all key pages work.)
- **First start after the deploy:** only the usual version-bump re-runs, with 0 changes (about 6 seconds at KKT's size). A second start runs none.

## Gate numbers

- Suites `sa` 2109 / 14 / 0 · `rs` 2111 / 12 / 0
- Speed meter (corrected, equal start states): every screen within +4.2 points of 12.0.2 after noise (Q-1698 PASS). Signer meter: −37 … −73 % vs 12.0.2, −52 … −59 % vs 12.2.2.
- Upgrade 12.2.2 → 12.2.3 → 12.2.2: clean, 12/12 pages, FIN 0 differences. Sign-in burst of 20: max 3.96 s, 0 errors.

## Honest misses and limits

- **Q-1697 (meter noise < 5): Must miss on booking detail.** Its A/A band reached ±5.7 on aa5. The other six screens are within (±3.8 or less).
- **Version-bump start-state noise reached ±11 points on identical code (aa7).** Runs where only one arm did a version-bump start (fx5 / fx6 / aa6) are therefore not used for Q-1698.
- **Rule for every future speed meter:** pre-start both arms on dumps (equal start states). Recorded in `memory/qa/phaseSPD1/lab/README.md` and `/root/HANDOFF_spd1.md`.
- Q-1685 (from R12b-K) stays as the orchestrator recorded it.

## Release steps

See the "Release record" section below (filled after merge_check, tags and OB2).

## Release record

- Main: `git merge --ff-only cand1223` → **7434abfa** (app tree == cand1223; `VERSION = "12.2.3"`).
- merge_check: health ok · build 7434abfa == HEAD · openapi 200 · **SERVED == FRESH** (main.846fb09c.js) · Expo 200 · GET coverage 100 %, leaks 0, 5xx 0 · **FRONTEND == HEAD**. Preview health: version 12.2.3, db ok, startup done.
- Tags: `phase-spd1` = 74ddbab9 (spd1 tip) · `phase-release-12.2.3` = 7434abfa (main).
- OB2: stamp **20261219T182013Z** (259.7 MB, 218 refs, newest tag phase-release-12.2.3, bundle rebuilt, kept 1, pruned 20261219T092009Z). restore-check: 69 files, sha_bad 0, refs_missing 0, local refs changed since upload 0.
- This record is a docs-only commit, 1 commit past the stamp (the 12.2.0 pattern).
