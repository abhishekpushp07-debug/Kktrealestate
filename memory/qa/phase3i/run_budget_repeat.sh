#!/bin/bash
# 3I: Create booking p95 with Redis was 264 ms (Must ≤ 259) in gates v2 — repeat both budgets to separate noise from regression.
Q=/app/memory/qa/phase3i; L=$Q/closeout.log; B=/usr/bin; [ -x $B/redis-server ] || B=/app/.eqtmp/bin
cd /app/backend
for n in 2 3; do
  $B/redis-server --port 6391 --save "" --appendonly no --daemonize yes --maxmemory 256mb --maxmemory-policy allkeys-lru >> $L 2>&1
  REDIS_URL=redis://127.0.0.1:6391/0 python tools/perf_budget.py --source kkt_volume --runs 30 --workers 2 --cpus 0,1 --out $Q/perf_elite_budget_v2_redis_$n.md > $Q/perf_elite_budget_v2_redis_$n.log 2>&1
  $B/redis-cli -p 6391 shutdown nosave >> $L 2>&1
  python tools/perf_budget.py --source kkt_volume --runs 30 --workers 2 --cpus 0,1 --out $Q/perf_elite_budget_v2_$n.md > $Q/perf_elite_budget_v2_$n.log 2>&1
done
echo "$(date -u +%FT%T) budget repeats done" >> $L
