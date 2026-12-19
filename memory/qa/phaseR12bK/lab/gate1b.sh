#!/bin/bash
# R12b-K item 2 add-on (JRN-1120/1148 pages): replay the upgrade (12.0.2 -> 12.2.1 -> 12.2.2) on a fresh copy, then
# the main pages + money reads under 12.2.2, 12.2.1 and 12.0.2 on that data. Resumable. Usage: gate1b.sh
O=/root/r12bk/g1b; mkdir -p $O; . /root/r12bk/lib.sh; cd $T22/backend; DBU=kkt_golden_up2; L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L
step copy || { mup; snap $KKT_LAB_TMP/r12bk_up2.archive && rest $KKT_LAB_TMP/r12bk_up2.archive $DBU && mark copy; }
for s in "u02 $T02" "u21 $T21" "u22 $T22"; do set -- $s; step $1 || { mup; srv $2 $DBU $L/b_$1.log; facts $1 $DBU $L/b_$1.log; stop; mark $1 "$(tail -1 $O/facts.txt)"; }; done
for s in "p22 $T22" "p21 $T21" "p02 $T02"; do set -- $s
  step $1 || { mup; srv $2 $DBU $L/b_$1.log; MONGO_URL=$M $PY /root/r12bk/pages.py http://127.0.0.1:$PORT $DBU $O/$1_pages.json > $O/$1_pages.txt 2>&1
    stop; mark $1 "$(tail -1 $O/$1_pages.txt | cut -c1-200) tb=$(grep -c Traceback $L/b_$1.log)"; }
done
mdown; echo "GATE1B DONE $(date -u +%T)" >> $O/steps.txt
