#!/bin/bash
# 3I: after run_final — re-run, in both modes, the chunks holding test files changed since their tree (tests only), then gates v2.
Q=/app/memory/qa/phase3i
while pgrep -f "bash run_final[.]sh" > /dev/null; do sleep 20; done
echo "$(date -u +%FT%T) tail2: RS + SA re-run of chunks whose test files changed since their tree" >> $Q/closeout.log
PREV_TREE="d715f86=$Q/affected_since_d715f86_v2.txt" bash $Q/run_chunks2.sh rs
PREV_TREE="89c447b=$Q/affected_since_89c447b.txt" bash $Q/run_chunks2.sh sa
bash $Q/run_gates_v2.sh
