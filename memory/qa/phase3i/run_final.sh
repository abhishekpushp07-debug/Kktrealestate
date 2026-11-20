#!/bin/bash
# 3I close-out final: RS then SA on the final backend tree; chunks kept per previous tree (see run_chunks2.sh PREV_TREE).
Q=/app/memory/qa/phase3i
export PREV_TREE="113c359=$Q/affected_since_113c359.txt cb95b7d=$Q/affected_since_cb95b7d.txt ba0ce60=$Q/affected_since_ba0ce60_v2.txt"  # owner gate: only trees whose later commits touch tests/tools/docs only
for m in ${MODES:-rs sa}; do
  echo "$(date -u +%FT%T) final start $m $(git -C /app rev-parse --short HEAD:backend)" >> $Q/closeout.log
  bash $Q/run_chunks2.sh $m
  echo "$(date -u +%FT%T) final done $m" >> $Q/closeout.log
done
echo "DONE suite_final $(git -C /app rev-parse --short HEAD:backend)" >> $Q/closing_final.state
