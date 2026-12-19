#!/bin/bash
# R12b-K runner: the gates one after another, ALONE (gate1 -> gate1b -> gate2 -> gate3 suites). Re-run after a restart.
for g in gate1 gate1b gate2 gate3; do
  F=/root/r12bk/$g.finished; [ -f $F ] && continue
  bash /root/r12bk/$g.sh >> /root/r12bk/$g.log 2>&1; echo "$(date -u +%T)" > $F
done
echo "ALL DONE $(date -u +%T)" > /root/r12bk/all.done
