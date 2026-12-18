# HANDOFF LANE1 (+ BKA3d re-measure) — root decision 2026-12-14
- bka3d: cache dropped at 37b2c11 (19c1fab kept in history). Not tagged.
- lane1: /root/lane1wt branch lane1 from phase-bka3c. Code: routers/owner_app.py (_lane/_fresh/_count, reader), services/ttlcache.py (stamp_value/prime_stamp).
- Labs: /root/ka/tools/lane1_run.sh OUT lane|replay|flips|burst (BEFORE tree /root/lanebase detached at phase-bka3c).
  Results: lab2 lane (after 1.93/2.14/1.58 vs before 5.38/5.57/6.52), lab6 replay 266/266, lab4 flips 907 judged 0 served, lab3 burst 120×5.
- Report: memory/qa/phaseLANE1/lane1_report.md (§5 full suite/tag/bundle to fill).
- Full suite: /root/wpf/lane1/full (shards 1,2,4 rerun after lab-guard/format fixes; shard 3 = 411 passed).
- Next: tag phase-lane1, bundle /root/gr/kkt_branches.bundle --all + offbox upload/restore-check (ob worktree),
  then rebase bka3d onto phase-lane1 (tag bka3d-cache-wip = 19c1fab first), re-run BKA3d labs (/root/ka/tools/bka3d_run.sh live volume speed),
  Q-1475 ×3 + control spread. IMP1 backlog (website, not fixed).
