#!/bin/bash
# MC4-r1 gates (resumable): Standard English scans on the scratch copy (any case; API + PDF / Excel, screens incl.
# toasts / aria / document.title, every frontend literal), then KKT harness + FIN vs phase-mc4, CI, served == fresh.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
S=http://127.0.0.1:8031; SDB=kkt_wt_src; P=582913
step literals || { node tools/lab/mc4_literal_scan.mjs /app/frontend/src $O/literals.json > $O/literals.log 2>&1; mark literals; }
for W in TS7505:9876575005 TS7404:9876574004; do C=${W%%:*}
  step api_$C || { DB_NAME=$SDB python tools/lab/mc4_wording_scan.py --base $S --db $SDB --who $W:$P --out $O/api_$C.json \
    > $O/api_$C.log 2>&1; mark api_$C; }
done
(python tools/lab/mc4_scan_serve.py --build /tmp/mc4_scan_build --api $S --port 8098 > $O/serve.log 2>&1 &); sleep 3
for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}
  step screens_$C || { DB_NAME=$SDB python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db $SDB --who $W:$P \
    --out $O/screens_$C.json > $O/screens_$C.log 2>&1; mark screens_$C; }
done
pkill -f mc4_scan_serve.py
step final || { bash tools/lab/r2_final.sh $O/final phase-mc4 " " > $O/final_run.log 2>&1; mark final; }
echo "MC4R1 GATE DONE $(date -u +%T)" >> $O/steps.txt
