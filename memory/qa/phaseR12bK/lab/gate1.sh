#!/bin/bash
# R12b-K items 1-3 (upgrade, rollback, money). Resumable: steps.txt. Run ALONE. Usage: gate1.sh
O=/root/r12bk/g1; mkdir -p $O; . /root/r12bk/lib.sh; cd $T22/backend
G="$PY $T22/backend/tools/golden.py"; DBU=kkt_golden_up; L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L
echo "RUN $(git -C $T22 rev-parse --short HEAD) $(date -u +%T)" >> $O/steps.txt
counts() { (cd $T22/backend && MONGO_URL=$M DB_NAME=$1 $PY -m tools.lab.trf1_mismatch_count 2>&1 | tail -1) > $O/$2_trf1.txt
  (cd $T22/backend && MONGO_URL=$M $PY tools/lab/cnt1_count.py --db $1 --out $O/$2_cnt1.json > /dev/null 2>&1); }
# item 1: 12.0.2 -> 12.2.1 (x1) -> 12.2.2 (x2 same build + x1 another build id = the watermark path)
step u_copy || { mup; snap $KKT_LAB_TMP/r12bk_up.archive && rest $KKT_LAB_TMP/r12bk_up.archive $DBU && migs $DBU > $O/u0_migs.json && counts $DBU u0 && mark u_copy; }
for s in "u02 $T02" "u21 $T21" "u22a $T22" "u22b $T22" "u22c $T22 BUILD_SHA=r12bkwm"; do set -- $s
  step $1 || { mup; srv $2 $DBU $L/$1.log $3; echo "srv rc=$?" > $O/$1_srv.txt; facts $1 $DBU $L/$1.log; cp $L/$1.log $O/$1.log; stop; counts $DBU $1; mark $1 "$(tail -1 $O/facts.txt)"; }
done
# item 2: rollback on the upgraded data: 12.2.2 (reference), 12.2.1, 12.0.2; pages + golden screens
for s in "r22 $T22" "r21 $T21" "r02 $T02"; do set -- $s
  step $1 || { mup; srv $2 $DBU $L/$1.log; facts $1 $DBU $L/$1.log; cp $L/$1.log $O/$1.log
    MONGO_URL=$M $PY /root/r12bk/pages.py http://127.0.0.1:$PORT $DBU $O/$1_pages.json > $O/$1_pages.txt 2>&1
    (cd $T22/backend/tools && MONGO_URL=$M timeout 2400 $PY golden.py dump --base http://127.0.0.1:$PORT --db $DBU --out $O/$1_golden.json.gz > $O/$1_golden.log 2>&1)
    stop; mark $1 "$(tail -1 $O/$1_pages.txt) | $(tail -1 $O/$1_golden.log | cut -c1-80) | tb=$(grep -c Traceback $O/$1.log)"; }
done
# item 3: money on one copy, each code (22 twice = control); FIN golden + Universal + the tie-out laws (each tree's own)
step f_snap || { mup; snap $KKT_LAB_TMP/r12bk_fin.archive && mark f_snap; }
for s in "f02 $T02" "f21 $T21" "f22 $T22" "f22c $T22"; do set -- $s; D=kkt_fingold_$1
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; ASOF=true srv $2 $D $L/$1.log; facts $1 $D $L/$1.log
    (cd $T22/backend && MONGO_URL=$M timeout 2400 $PY tools/fin_golden.py --base http://127.0.0.1:$PORT --db $D --out $O/$1_fin.json.gz > $O/$1_fin.log 2>&1)
    (cd $T22/backend && MONGO_URL=$M timeout 1200 $PY tools/lab/bka3c_fin.py universal --base http://127.0.0.1:$PORT --db $D --out $O/$1_uni.json > $O/$1_uni.log 2>&1)
    stop; (cd $2/backend && MONGO_URL=$M timeout 1200 $PY -m tools.r1_tieout --db $D > $O/$1_laws.txt 2>&1; echo "EXIT $?" >> $O/$1_laws.txt)
    drop $D; mark $1 "$(tail -1 $O/$1_fin.log) | laws $(tail -2 $O/$1_laws.txt | tr '\n' ' ' | cut -c1-100)"; }
done
mdown; echo "GATE1 DONE $(date -u +%T)" >> $O/steps.txt
