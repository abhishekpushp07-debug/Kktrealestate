#!/bin/bash
# 3I close-out final: RS then SA on the final backend tree; chunks kept per previous tree (see run_chunks2.sh PREV_TREE).
Q=/app/memory/qa/phase3i
export PREV_TREE=""  # app code (server.py CORS) changed after every earlier tree: nothing reused
for m in ${MODES:-rs sa}; do
  echo "$(date -u +%FT%T) final start $m $(git -C /app rev-parse --short HEAD:backend)" >> $Q/closeout.log
  bash $Q/run_chunks2.sh $m
  echo "$(date -u +%FT%T) final done $m" >> $Q/closeout.log
done
echo "DONE suite_final $(git -C /app rev-parse --short HEAD:backend)" >> $Q/closing_final.state
