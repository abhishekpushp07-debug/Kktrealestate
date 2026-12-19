#!/bin/bash
# SPD1 heavy steps, ALONE, resumable (/root/spd1/steps.txt). Needs orchestrator "HEAVY GO".
# gate2: meter without sign-in in the timed window + the BCR1 fix (branch spd1)
S=/root/spd1/steps.txt; K=/var/lib/kkt_lab; M=/root/spd1/spd1_meter.py
T02=$K/wt_1202/backend; T22=/root/r12bkwt/backend
set -a; . /app/backend/.env; set +a; export KKT_LAB_TMP=$K
done_() { grep -q "^STEP $1 DONE" $S 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $S; }
meter() { n=$1; shift; done_ $n && return; rm -rf /root/spd1/$n
  timeout 7000 /root/.venv/bin/python $M "$@" --out /root/spd1/$n > /root/spd1/$n.log 2>&1
  mark $n "rc=$? $(grep -E '^(booking detail|inventory grid)' /root/spd1/$n.log | cut -c1-120 | tr '\n' '|')"; }
export SPD1_ARCH_A SPD1_ARCH_B; TF=/root/spd1wt/backend
SPD1_ARCH_A=$K/spd1_vol_1222.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter aa2 --a 12.2.2=$T22 --b 12.2.2b=$T22 --trials 5 --rounds 24 --skip sign-in
SPD1_ARCH_A=$K/spd1_vol_1202.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter ab2 --a 12.0.2=$T02 --b 12.2.2=$T22 --trials 5 --rounds 24 --skip sign-in
SPD1_ARCH_A=$K/spd1_vol_1222.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter aa3 --a spd1=$TF --b spd1b=$TF --trials 5 --rounds 24
SPD1_ARCH_A=$K/spd1_vol_1202.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter ab3 --a 12.0.2=$T02 --b spd1=$TF --trials 5 --rounds 24
echo "GATE2 DONE $(date -u +%T)" >> $S
