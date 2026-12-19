#!/bin/bash
# LE1 12.2.4 upgrade/rollback boot check, ALONE, resumable (/root/spd1/boot/steps.txt).
# fresh preview copy (RS): 12.2.3 → 12.2.4 → 12.2.4 again (no step) → 12.2.3; health, 12 key pages, FIN after each.
export PYTHONDONTWRITEBYTECODE=1; O=/root/le1/boot; mkdir -p $O; . /root/r12bk/lib.sh; L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L
TC=/root/le1wt; T22=/app; D=kkt_fingold_le1_boot
step snap || { mup; snap $KKT_LAB_TMP/le1_boot.archive && mark snap; }
step rest || { mup; rest $KKT_LAB_TMP/le1_boot.archive $D && mark rest; }
fin() { (cd $T22/backend && MONGO_URL=$M timeout 2400 $PY tools/fin_golden.py --base http://127.0.0.1:$PORT --db $D --out $O/$1_fin.json.gz > $O/$1_fin.log 2>&1); }
for s in "b23 $T22" "b24 $TC" "b24b $TC" "b23r $T22"; do set -- $s
  step $1 || { mup; srv $2 $D $L/le1_$1.log; facts $1 $D $L/le1_$1.log
    MONGO_URL=$M $PY /root/r12bk/pages.py http://127.0.0.1:$PORT $D $O/$1_pages.json > $O/$1_pages.txt 2>&1
    fin $1; stop; mark $1 "$(tail -1 $O/facts.txt) | pages $(tail -1 $O/$1_pages.txt | cut -c1-80) | $(tail -1 $O/$1_fin.log | cut -c1-60)"; }
done
cd $T22/backend && for p in "b23 b24" "b23 b24b" "b23 b23r"; do set -- $p
  grep -q "^$1 vs $2 FIN" $O/steps.txt || echo "$1 vs $2 FIN: $($PY tools/fin_golden.py --diff $O/$1_fin.json.gz $O/$2_fin.json.gz 2>&1 | tail -1)" >> $O/steps.txt
done
mup; drop $D; mdown; echo "BOOT DONE $(date -u +%T)" >> $O/steps.txt
