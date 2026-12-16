#!/bin/bash
# MC4 merge gates on /app HEAD (resumable). Scratch (kkt_wt_src on :8031, scan web :8098): Q-212 proof, Q-210/211 tie-outs,
# Q-208 API + screen wording scans. Preview: MC3 proof. Then r2_final vs phase-mc3-r1 (harness incl. PDF text + FIN, CI,
# served == fresh, both suite modes with Q-96 and the full proof on).
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
S=http://127.0.0.1:8031; SDB=kkt_wt_src; P=582913
step proof_scratch || { DB_NAME=$SDB timeout 3600 python tools/isolation_proof.py --base $S --db $SDB \
  --a TS7101:9876571001:$P --b TS7202:9876572002:$P --staff TS7101:9710100001:605918 --out $O/proof_scratch \
  > $O/proof_scratch.log 2>&1; mark proof_scratch; }
step tieouts || { DB_NAME=$SDB python tools/lab/mc4_tieouts.py --base $S --db $SDB --who TS7505:9876575005:$P \
  --who TS7404:9876574004:$P --who TS7303:9876573003:$P --who TS7101:9876571001:$P --who TS7202:9876572002:$P \
  --out $O/tieouts.json > $O/tieouts.log 2>&1; mark tieouts; }
step scan_api || { DB_NAME=$SDB python tools/lab/mc4_wording_scan.py --base $S --db $SDB --who TS7303:9876573003:$P \
  --out $O/scan_api.json > $O/scan_api.log 2>&1; mark scan_api; }
step scan_screens || { (python tools/lab/mc4_scan_serve.py --build /tmp/mc4_scan_build --api $S --port 8098 > $O/serve.log 2>&1 &)
  sleep 3; DB_NAME=$SDB python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db $SDB \
  --who TS7303:9876573003:$P --out $O/scan_screens.json > $O/scan_screens.log 2>&1; pkill -f "mc4_scan_serve.py" ; mark scan_screens; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:$P --b TS7202:9876572002:$P \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step final || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_final.sh $O/final phase-mc3-r1 > $O/final_run.log 2>&1; mark final; }
echo "MC4 GATE DONE $(date -u +%T)" >> $O/steps.txt
