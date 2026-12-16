#!/bin/bash
# 3I: after run_final — RS chunks touched by the ETag-test change (tests only since d715f86), then gates v2.
Q=/app/memory/qa/phase3i
while pgrep -f "bash run_final[.]sh" > /dev/null; do sleep 20; done
echo "$(date -u +%FT%T) tail: RS re-run of chunks affected since d715f86" >> $Q/closeout.log
PREV_TREE="d715f86=$Q/affected_since_d715f86.txt" bash $Q/run_chunks2.sh rs
bash $Q/run_gates_v2.sh
