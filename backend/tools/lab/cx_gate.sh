#!/bin/bash
# phase-cx gate (resumable steps), run from the BK worktree, scratch copies only. Usage: bk_gate.sh OUTDIR
# src: one read-only copy of the preview → kkt_cx_src (every later step uses that copy, never the preview)
# golden / fin: KKT harness + FIN vs phase-release-6 (volume archive) · proof: isolation proof on kkt_cx_src copy
# suites: both modes from scratch (4 shards × 1 worker) on kkt_cx_src, full proof on · openapi reachable
export KKT_TREE=${KKT_TREE:-/root/cxwt}
cd $KKT_TREE/backend; set -a && . ./.env && set +a
PREVIEW_DB=$DB_NAME
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=1048576:1048576; done
step src || { mongodump --uri="$MONGO_URL" --db=$PREVIEW_DB --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
  --nsFrom="$PREVIEW_DB.*" --nsTo="kkt_cx_src.*" && mark src; }
export DB_NAME=kkt_cx_src KKT_PREVIEW_DB=kkt_cx_src KKT_SRC_DB=kkt_cx_src
step golden || { bash tools/golden.sh record phase-bk > $O/golden_record.log 2>&1; bash tools/golden.sh compare > $O/golden.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh record phase-bk > $O/fin_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; mark fin; }
step fincontrol || { KKT_TREE=/root/bkwt bash tools/fin_golden.sh compare > $O/fin_control.log 2>&1; mark fincontrol; }
step proof || {
  mongodump --uri="$MONGO_URL" --db=kkt_cx_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
    --nsFrom="kkt_cx_src.*" --nsTo="kkt_cx_proof.*"
  bash /root/bk_srv.sh $KKT_TREE kkt_cx_proof 8035 > /dev/null
  curl -s -o /dev/null -w "openapi %{http_code} %{size_download}\n" localhost:8035/api/openapi.json > $O/openapi.txt
  DB_NAME=kkt_cx_proof timeout 3600 python tools/isolation_proof.py --base http://127.0.0.1:8035 --db kkt_cx_proof \
    --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
  pkill -f "port 8035"; mark proof; }
step speed || { timeout 7200 python tools/lab/r3_speed_ab.py --r1 /root/bkwt/backend --cur $KKT_TREE/backend --rounds 24 --out $O/speed.json > $O/speed.log 2>&1; mark speed; }
for M in sa rs; do
  step $M || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_shards.sh $M $O/$M > $O/${M}_run.log 2>&1; mark $M; }
done
echo "CX GATE DONE $(date -u +%T)" >> $O/steps.txt
