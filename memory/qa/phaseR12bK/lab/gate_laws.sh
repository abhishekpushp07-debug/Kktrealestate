#!/bin/bash
# R12b-K item 3 laws (re-run: r1_tieout signs in with TEST_PASSWORD = the demo admin password). Resumable.
O=/root/r12bk/glaws; mkdir -p $O; . /root/r12bk/lib.sh; cd $T22/backend; L=$KKT_LAB_TMP/r12bk_logs
export TEST_PASSWORD=$($PY -c "import sys; sys.path.insert(0, 'tools'); from _env import DEMO_PASSWORD; print(DEMO_PASSWORD)")
for s in "l02 $T02" "l21 $T21" "l22 $T22"; do set -- $s; D=kkt_fingold_$1
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; srv $2 $D $L/$1.log; stop
    (cd $2/backend && MONGO_URL=$M R1_BASE=http://r1.lab timeout 1200 $PY -m tools.r1_tieout --db $D > $O/$1_laws.txt 2>&1; echo "EXIT $?" >> $O/$1_laws.txt)
    drop $D; mark $1 "$(grep -h '^{"db"' $O/$1_laws.txt | tail -1 | cut -c1-200)"; }
done
mdown
