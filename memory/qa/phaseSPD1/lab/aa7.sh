#!/bin/bash
# SPD1 heavy steps, ALONE, resumable (/root/spd1/steps.txt). Needs orchestrator "HEAVY GO".
# bisect: 12.0.2 vs TREE, both on the data 12.2.2 left, no sign-in, 4 trials; usage: bis.sh NAME TREE_BACKEND
S=/root/spd1/steps.txt; K=/var/lib/kkt_lab; M=/root/spd1/spd1_meter.py
T02=$K/wt_1202/backend; T22=/root/r12bkwt/backend
set -a; . /app/backend/.env; set +a; export KKT_LAB_TMP=$K
done_() { grep -q "^STEP $1 DONE" $S 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $S; }
meter() { n=$1; shift; done_ $n && return; rm -rf /root/spd1/$n
  timeout 7000 /root/.venv/bin/python $M "$@" --out /root/spd1/$n > /root/spd1/$n.log 2>&1
  mark $n "rc=$? $(grep -E '^(booking detail|inventory grid)' /root/spd1/$n.log | cut -c1-120 | tr '\n' '|')"; }
export SPD1_ARCH_A SPD1_ARCH_B
SPD1_ARCH_A=$K/spd1_vol_1223.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter $1 --a 12.2.3=/root/cand1223/backend --b 12.2.3-bump=/root/cand1223/backend --trials 5 --rounds 24 $2
grep "STEP $1 " $S | grep -o "booking detail.\{0,120\}"
