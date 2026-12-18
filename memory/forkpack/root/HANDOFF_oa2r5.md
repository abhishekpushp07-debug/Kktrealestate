# OA2-r5 steps (brief memory/product/phaseOA2r5/)
- docs commit on main 2b34963; bundle refreshed. branch oa2r5 + worktree /root/oa2r5wt (.env copied from oa2r4wt).
- code 3ee1fa4: loadshed known-good/unverified/known-bad; owner_app.device marks; poll_link marks issued key; O.end forgets.
- JRN-753: main FAIL (real phone 10 % 200; 9 failed) -> r5 15/15 PASS (r5 + r4 tests) [/root/oa2r5/j753_*]
- lab tool backend/tools/lab/oa2r5_flood.py (uncommitted until chain1 settles); chain1.sh started (runs/steps.txt is the resumable mark file)
Resume: read /root/oa2r5/steps.md + runs/steps.txt; rerun ./chain1.sh (skips DONE steps).
- 2026-12-08 03:15 disk (root note 1): before 1410 MB free; old_wt2 seal check sha256sum -c --quiet /root/gr/old_wt2_seal.sha256 from /root/old_wt2: rc 0, 14416 files, 0 mismatches (old_wt2_seal_check.txt empty); removed worktree /root/oa2r4wt (branch oa2r4 kept) + /root/old_wt2; after 2245 MB free. old_wt3 + gr untouched.
- 04:16 FOUND: restart under NEVER-REPEATING fake tokens starves the phone (restart_fresh_w1_1: 88.7 s, 44 x 429, through only when flood ended). Degraded at start-up => unverified cap 1 for u=1/2/4 (why sizes gave the same 8.6 s). FIX: LINKED set (hashes of status linked links, every 15 s per process) counts as known-good. Commits on oa2r5; all chain1/chain2 runs to be redone on the final code (chain5).
- 08:04 MERGED phase-oa2r5-merged ffd6fcf; forkpack af26941 (725 files, rebuild exact); bundle refreshed. NEXT: pocket TO.

- 2026-12-08 14:12 PAUSED: see /root/HANDOFF_PAUSE.md (main 46472cd; TO + SR0 merged; next = 3rd e2e owner cycle by the orchestrator, then the R8 gate per memory/product/phaseR8/).
