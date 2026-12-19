#!/bin/bash
# SPD1 heavy steps, ALONE, resumable (/root/spd1/steps.txt). Needs orchestrator "HEAVY GO".
# P: per-code started volume dumps · AA: 12.2.2 vs 12.2.2 (meter noise) · AB: 12.0.2 vs 12.2.2 · PR: profile (py-spy + Mongo profiler)
S=/root/spd1/steps.txt; K=/var/lib/kkt_lab; M=/root/spd1/spd1_meter.py
T02=$K/wt_1202/backend; T22=/root/r12bkwt/backend
set -a; . /app/backend/.env; set +a; export KKT_LAB_TMP=$K
done_() { grep -q "^STEP $1 DONE" $S 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $S; }
for c in 1202:$K/wt_1202 1222:/root/r12bkwt; do l=${c%%:*}; t=${c#*:}
  done_ prep$l || { bash /root/spd1/spd1_prep.sh $l $t > /root/spd1/prep$l.log 2>&1; mark prep$l "$(grep start-up /root/spd1/prep$l.log | cut -c1-120)"; }
done
meter() { n=$1; shift; done_ $n && return; rm -rf /root/spd1/$n
  timeout 7000 /root/.venv/bin/python $M "$@" --out /root/spd1/$n > /root/spd1/$n.log 2>&1
  mark $n "rc=$? $(grep -E '^(booking detail|inventory grid)' /root/spd1/$n.log | cut -c1-120 | tr '\n' '|')"; }
export SPD1_ARCH_A SPD1_ARCH_B
SPD1_ARCH_A=$K/spd1_vol_1222.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter aa1 --a 12.2.2=$T22 --b 12.2.2b=$T22 --trials 5 --rounds 24
SPD1_ARCH_A=$K/spd1_vol_1202.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter ab1 --a 12.0.2=$T02 --b 12.2.2=$T22 --trials 5 --rounds 24
SPD1_ARCH_A=$K/spd1_vol_1202.gz SPD1_ARCH_B=$K/spd1_vol_1222.gz meter pr1 --a 12.0.2=$T02 --b 12.2.2=$T22 --trials 2 --rounds 24 --pyspy --mprof 20
echo "GATE1 DONE $(date -u +%T)" >> $S
