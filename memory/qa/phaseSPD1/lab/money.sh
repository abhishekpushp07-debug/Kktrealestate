#!/bin/bash
# SPD1 REQ-1786 money: one copy (the R12b-K FIN archive), 12.2.2 vs the SPD1 tree (+ 12.2.2 control): FIN golden + Universal
# + tieout laws, each code's own server. Resumable (/root/spd1/money/steps.txt). ALONE.
O=/root/spd1/money; mkdir -p $O; . /root/r12bk/lib.sh; L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L
TS=/root/spd1wt
for s in "m22 $T22" "m23 $TS" "m22c $T22"; do set -- $s; D=kkt_fingold_spd1_$1
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; ASOF=true srv $2 $D $L/spd1_$1.log
    (cd $T22/backend && MONGO_URL=$M timeout 2400 $PY tools/fin_golden.py --base http://127.0.0.1:$PORT --db $D --out $O/$1_fin.json.gz > $O/$1_fin.log 2>&1)
    (cd $T22/backend && MONGO_URL=$M timeout 1200 $PY tools/lab/bka3c_fin.py universal --base http://127.0.0.1:$PORT --db $D --out $O/$1_uni.json > $O/$1_uni.log 2>&1)
    (cd $T22/backend/tools && MONGO_URL=$M DB_NAME=$D timeout 2400 $PY tieout.py --base http://127.0.0.1:$PORT --out $O/$1_tieout.md > $O/$1_tieout.log 2>&1)
    stop; drop $D; mark $1 "$(tail -1 $O/$1_fin.log | cut -c1-80) | laws PASS $(grep -c PASS $O/$1_tieout.md) FAIL $(grep -c FAIL $O/$1_tieout.md)"; }
done
mdown
cd $T22/backend && for p in "m22 m23" "m22 m22c"; do set -- $p
  $PY tools/fin_golden.py --diff $O/$1_fin.json.gz $O/$2_fin.json.gz > $O/diff_$1_$2.txt 2>&1; echo "$1 vs $2 FIN: $(tail -1 $O/diff_$1_$2.txt)" >> $O/steps.txt
  diff <(grep -E 'PASS|FAIL' $O/$1_tieout.md) <(grep -E 'PASS|FAIL' $O/$2_tieout.md) > $O/laws_$1_$2.txt; echo "$1 vs $2 laws rows differing: $(grep -c '^[<>]' $O/laws_$1_$2.txt)" >> $O/steps.txt
done
cd $T22/backend/tools/lab && $PY - >> $O/steps.txt <<'EOF'
import json
from bka3c_fin import canon, diffs
U = {n: json.load(open(f"/root/spd1/money/{n}_uni.json")) for n in ("m22", "m23", "m22c")}
for a, b in (("m22", "m23"), ("m22", "m22c")):
    print(a, "vs", b, "Universal presets", len(U[a]), "differences", len(diffs(canon(U[a]), canon(U[b]), "uni")))
EOF
echo "MONEY DONE $(date -u +%T)" >> $O/steps.txt
