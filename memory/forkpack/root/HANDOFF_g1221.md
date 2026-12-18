# 12.2.1 gate (resume after a container restart)
- Candidate: /root/cnt1wt branch cand1221 (main + cnt1 + loan1 + version 12.2.1/openapi, 713a6572). Not on main yet.
- Run: setsid nohup bash /root/g1221.sh > /root/g1221.out 2>&1 &   (resumable: steps in /root/g1221/<sha>/steps.txt; shards.sh skips finished shards)
- Steps: mig (fresh preview copy, candidate starts twice) -> fin (main vs cand) -> sa -> rs -> ALLDONE. Then release steps (FORK_GUIDE §D).
- memwatch: setsid nohup bash /root/memwatch.sh &  (/root/memwatch.log)
