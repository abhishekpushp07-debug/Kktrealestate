#!/bin/bash
# phase-oa1 gate (resumable), run from the OA1 worktree on scratch copies of kkt_oa1_src only. Usage: oa1_gate.sh OUTDIR
# lab: every JRN + Q-236/237 on an OA1 server, then the Q-235 grep and the browser check (1440 / 360) · speed: Q-240 vs
# phase-bk2, 3 interleaved runs · golden / fin: Q-239 vs phase-bk2 + BK2 vs BK2 control · proof: Q-238 · sa / rs: suites
# (Q-96 inside) · boot: live-like copy as production, BK2 boot + plain restart, then OA1. Scratch: /var/lib/kkt_lab, /root/oa1.
export KKT_TREE=/root/oa1wt KKT_LAB_TMP=/var/lib/kkt_lab
BK2=$KKT_LAB_TMP/wt_phase-bk2
cd $KKT_TREE/backend; set -a && . /app/backend/.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
copy() { mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('$1').dropDatabase()" > /dev/null; mongodump --uri="$MONGO_URL" --db=kkt_oa1_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
  --nsFrom="kkt_oa1_src.*" --nsTo="$1.*"; }
[ -d $BK2 ] || { git -C /app worktree add -q --detach $BK2 phase-bk2; cp /app/backend/.env $BK2/backend/.env; }
export DB_NAME=kkt_oa1_src KKT_PREVIEW_DB=kkt_oa1_src KKT_SRC_DB=kkt_oa1_src
step lab || {
  copy kkt_oa1_lab; bash /root/bk2_srv.sh $KKT_TREE kkt_oa1_lab 8051 > /dev/null
  python tools/lab/oa1_lab.py --base http://127.0.0.1:8051 --db kkt_oa1_lab --out $O/lab.json > $O/lab.log 2>&1
  T=$(curl -s -X POST localhost:8051/api/auth/login -H "Content-Type: application/json" -H "x-rate-limit-bypass: kkt-test-bypass-local" \
    -d "{\"email\":\"admin@kkt.in\",\"password\":\"$TEST_PASSWORD\"}" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
  curl -s localhost:8051/api/owner-app/admin/links -H "Authorization: Bearer $T" > $O/web_links.json
  curl -s "localhost:8051/api/audit-logs?page_size=200&entity_type=owner_app_link" -H "Authorization: Bearer $T" > $O/web_history.json
  rm -rf $KKT_LAB_TMP/oa1_dump; mongodump --uri="$MONGO_URL" --db=kkt_oa1_lab --out $KKT_LAB_TMP/oa1_dump --quiet
  python tools/lab/oa1_grep.py --secrets $O/lab.json.secrets --dump $KKT_LAB_TMP/oa1_dump --log $KKT_LAB_TMP/bk2_srv_8051.log \
    --web $O/web_links.json $O/web_history.json --out $O/grep.json > $O/grep.log 2>&1
  KC=$(mongosh --quiet "$MONGO_URL/kkt_oa1_lab" --eval 'const u=db.users.findOne({email:"admin@kkt.in"}); print(db.companies.findOne({id:u.company_id}).company_code)')
  for d in tab1 tab2; do curl -s -o /dev/null -X POST localhost:8051/api/owner-app/v1/link -H "Content-Type: application/json" \
    -H "X-Forwarded-For: 10.55.1.$RANDOM, 10.0.0.1, 10.0.0.2" \
    -d "{\"company_code\":\"$KC\",\"phone\":\"9000000001\",\"pin\":\"582913\",\"device_id\":\"dev-owner-$d-0001\",\"device_name\":\"Owner Tablet $d\"}"; done
  (cd ../frontend && BUILD_PATH=$KKT_LAB_TMP/oa1_build REACT_APP_BACKEND_URL= node scripts/build.js > $O/web_build.log 2>&1)
  (python tools/lab/mc4_scan_serve.py --build $KKT_LAB_TMP/oa1_build --api http://127.0.0.1:8051 --port 8098 > $O/serve.log 2>&1 &)
  sleep 3; python tools/lab/oa1_browser.py --web http://127.0.0.1:8098 --code $KC --shots $O/shots --out $O/browser.json > $O/browser.log 2>&1
  pkill -f "port 8098"; pkill -f "port 8051"; mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('kkt_oa1_lab').dropDatabase()" > /dev/null
  mark lab; }
for i in 1 2 3; do
  step speed$i || { timeout 3600 python tools/lab/r3_speed_ab.py --r1 $BK2/backend --cur $KKT_TREE/backend --rounds 24 --out $O/speed$i.json > $O/speed$i.log 2>&1; mark speed$i; }
done
step golden || { bash tools/golden.sh record phase-bk2 > $O/golden_record.log 2>&1; bash tools/golden.sh compare > $O/golden.log 2>&1
  KKT_TREE=$BK2 bash tools/golden.sh compare > $O/golden_control.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh record phase-bk2 > $O/fin_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1
  KKT_TREE=$BK2 bash tools/fin_golden.sh compare > $O/fin_control.log 2>&1; mark fin; }
step proof || {
  copy kkt_oa1_proof; bash /root/bk2_srv.sh $KKT_TREE kkt_oa1_proof 8048 > /dev/null
  curl -s -o /dev/null -w "openapi %{http_code} %{size_download}\n" localhost:8048/api/openapi.json > $O/openapi.txt
  DB_NAME=kkt_oa1_proof timeout 3600 python tools/isolation_proof.py --base http://127.0.0.1:8048 --db kkt_oa1_proof \
    --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
  pkill -f "port 8048"; mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('kkt_oa1_proof').dropDatabase()" > /dev/null; mark proof; }
for M in sa rs; do
  step $M || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_shards.sh $M $O/$M > $O/${M}_run.log 2>&1; mark $M; }
done
step boot || { DB_NAME=kkt_bk2_boot timeout 5400 python tools/lab/bk2_boot.py --src kkt_r5_src --base-tree $BK2 --out $O/oa1_boot.json > $O/boot.log 2>&1; mark boot; }
echo "OA1 GATE DONE $(date -u +%T)" >> $O/steps.txt
