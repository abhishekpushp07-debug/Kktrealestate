#!/bin/bash
# phase-bk2 gate (resumable steps), run from the BK2 worktree on scratch copies of kkt_bk2_src only. Usage: bk2_gate.sh OUTDIR
# race: Q-229/230/231 both modes, BK2 and Release 7 (control) · speed: Q-232 3 interleaved runs · golden / fin: Q-233
# vs phase-release-7 + Release 7 vs Release 7 control · proof: Q-234 on a BK2 server · sa / rs: full suites (Q-96 inside)
# boot: live-like copy, Release 7 boot + plain restart, then BK2 as production. Scratch under /var/lib/kkt_lab, never /tmp.
export KKT_TREE=/root/bk2wt KKT_LAB_TMP=/var/lib/kkt_lab
R7=$KKT_LAB_TMP/wt_phase-release-7
cd $KKT_TREE/backend; set -a && . /app/backend/.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
export DB_NAME=kkt_bk2_src KKT_PREVIEW_DB=kkt_bk2_src KKT_SRC_DB=kkt_bk2_src
step speed || { bash tools/lab/bk2_speed_run.sh $O/speed > $O/speed_run.log 2>&1; mark speed; }
step golden || { bash tools/golden.sh record phase-release-7 > $O/golden_record.log 2>&1; bash tools/golden.sh compare > $O/golden.log 2>&1
  KKT_TREE=$R7 bash tools/golden.sh compare > $O/golden_control.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh record phase-release-7 > $O/fin_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1
  KKT_TREE=$R7 bash tools/fin_golden.sh compare > $O/fin_control.log 2>&1; mark fin; }
step proof || {
  mongodump --uri="$MONGO_URL" --db=kkt_bk2_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
    --nsFrom="kkt_bk2_src.*" --nsTo="kkt_bk2_proof.*"
  bash /root/bk2_srv.sh $KKT_TREE kkt_bk2_proof 8048 > /dev/null
  curl -s -o /dev/null -w "openapi %{http_code} %{size_download}\n" localhost:8048/api/openapi.json > $O/openapi.txt
  DB_NAME=kkt_bk2_proof timeout 3600 python tools/isolation_proof.py --base http://127.0.0.1:8048 --db kkt_bk2_proof \
    --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
  pkill -f "port 8048"; mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('kkt_bk2_proof').dropDatabase()" > /dev/null; mark proof; }
for M in sa rs; do
  step $M || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_shards.sh $M $O/$M > $O/${M}_run.log 2>&1; mark $M; }
done
step boot || { DB_NAME=kkt_bk2_boot timeout 5400 python tools/lab/bk2_boot.py --src kkt_r5_src --base-tree $R7 --out $O/bk2_boot.json > $O/boot.log 2>&1; mark boot; }
echo "BK2 GATE DONE $(date -u +%T)" >> $O/steps.txt
