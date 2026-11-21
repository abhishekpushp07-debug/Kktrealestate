#!/bin/bash
# Phase 3IR: full suites both modes on the final tree (app code changed: nothing reused), then gates 3IR.
Q=/app/memory/qa/phase3i
echo "$(date -u +%FT%T) 3IR suites start $(git -C /app rev-parse --short HEAD:backend)" >> /app/memory/qa/phase3ir/closeout.log
PREV_TREE="" bash $Q/run_chunks2.sh rs
PREV_TREE="" bash $Q/run_chunks2.sh sa
bash $Q/collect_rs.sh
(cd /app/backend && timeout 200 python -m pytest --collect-only -q -n 0 -p no:cacheprovider tests/ 2>&1 | grep "^tests/" | sort > $Q/collected_sa.txt)
echo "$(date -u +%FT%T) 3IR suites done" >> /app/memory/qa/phase3ir/closeout.log
bash /app/memory/qa/phase3ir/run_gates_3ir.sh
