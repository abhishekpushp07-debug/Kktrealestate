#!/bin/bash
# phase-oa2 gate (resumable), run from the OA2 worktree on scratch copies only. Usage: oa2_gate.sh OUTDIR
# lab: JRN-649…663 + browser (JRN-660) on a preview copy · tie: Q-241/242/244 + JRN-656 on a volume copy, then Q-243 /
# Q-248 on a fresh server · speed: Q-247 vs phase-oa1, 3 interleaved runs · golden / fin: Q-246 vs phase-oa1 + OA1 vs OA1
# control · proof: Q-245 (owner-app cache A→B→A) + openapi · sa / rs: suites (Q-96 inside) · boot: live-like copy as
# production, Release 7 boot + plain restart, then OA2 with its expected-writes list. Scratch: /var/lib/kkt_lab, /root/oa2.
# Every lab server is used only after its startup background tasks finish (startup reconcile moves figures).
export KKT_TREE=/root/oa2wt KKT_LAB_TMP=/var/lib/kkt_lab
OA1=$KKT_LAB_TMP/wt_phase-oa1 R7=$KKT_LAB_TMP/wt_phase-release-7
cd $KKT_TREE/backend; set -a && . /app/backend/.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
O=$1; mkdir -p $O
# the shared mongod opens a file per collection + index (≈5,600 with the lab copies): a 1,024 soft limit aborts it
prlimit --pid $(pgrep -x mongod) --nofile=65536:1048576
up() { for i in $(seq 200); do grep -q "background tasks complete" $KKT_LAB_TMP/bk2_srv_$1.log && return; sleep 3; done; echo "WARN $1 startup not complete" >> $O/steps.txt; }
STILL="env KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false"  # lab servers: no scheduler (dues,
# reminders, e-mail) and no demo refresh, so the copy stays still while it is measured
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
drop() { mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('$1').dropDatabase()" > /dev/null; }
copy() { drop $1; mongodump --uri="$MONGO_URL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
  --nsFrom="kkt_oa2_src.*" --nsTo="$1.*"; }
vol() { drop $1; mongorestore --uri="$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$1.*" --drop; }
for t in "$OA1 phase-oa1" "$R7 phase-release-7"; do set -- $t
  [ -d $1 ] || { git -C /app worktree add -q --detach $1 $2; cp /app/backend/.env $1/backend/.env; }; done
set -- $O
export DB_NAME=kkt_oa2_src KKT_PREVIEW_DB=kkt_oa2_src KKT_SRC_DB=kkt_oa2_src
step lab || {
  copy kkt_oa2_lab; $STILL bash /root/bk2_srv.sh $KKT_TREE kkt_oa2_lab 8053 > /dev/null; up 8053
  python tools/lab/oa2_lab.py --base http://127.0.0.1:8053 --db kkt_oa2_lab --out $O/lab.json > $O/lab.log 2>&1
  KC=$(mongosh --quiet "$MONGO_URL/kkt_oa2_lab" --eval 'const u=db.users.findOne({email:"admin@kkt.in"}); print(db.companies.findOne({id:u.company_id}).company_code)')
  (cd ../frontend && BUILD_PATH=$KKT_LAB_TMP/oa2_build REACT_APP_BACKEND_URL= node scripts/build.js > $O/web_build.log 2>&1)
  (python tools/lab/mc4_scan_serve.py --build $KKT_LAB_TMP/oa2_build --api http://127.0.0.1:8053 --port 8099 > $O/serve.log 2>&1 &)
  sleep 3; python tools/lab/oa2_browser.py --web http://127.0.0.1:8099 --code $KC --shots $O/shots --out $O/browser.json > $O/browser.log 2>&1
  pkill -f "port 8099"; pkill -f "port 8053"; drop kkt_oa2_lab; mark lab; }
step tie || {
  vol kkt_oa2_vol; $STILL bash /root/bk2_srv.sh $KKT_TREE kkt_oa2_vol 8052 > /dev/null; up 8052
  timeout 3600 python tools/lab/oa2_tieout.py --base http://127.0.0.1:8052 --db kkt_oa2_vol --out $O/tieout.json > $O/tieout.log 2>&1
  for W in 1 2; do  # a fresh server each time (Q-243 cold builds are really cold): one worker, then two worker processes
    W=$W $STILL bash tools/lab/oa2_srv.sh $KKT_TREE kkt_oa2_vol 8052 > /dev/null; up 8052; sleep 10
    mongosh "$MONGO_URL/kkt_oa2_vol" --quiet --eval 'db.owner_app_links.deleteMany({}); db.users.deleteMany({email: /^oa2load/})' > /dev/null
    timeout 3600 python tools/lab/oa2_speed.py --base http://127.0.0.1:8052 --db kkt_oa2_vol --secs 60 --out $O/oa2_speed_w$W.json > $O/oa2_speed_w$W.log 2>&1
  done
  pkill -f "port 8052"; drop kkt_oa2_vol; mark tie; }
for i in 1 2 3; do
  step speed$i || { timeout 3600 python tools/lab/r3_speed_ab.py --r1 $OA1/backend --cur $KKT_TREE/backend --rounds 24 --out $O/speed$i.json > $O/speed$i.log 2>&1; mark speed$i; }
done
step golden || { bash tools/golden.sh record phase-oa1 > $O/golden_record.log 2>&1; bash tools/golden.sh compare > $O/golden.log 2>&1
  KKT_TREE=$OA1 bash tools/golden.sh compare > $O/golden_control.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh record phase-oa1 > $O/fin_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1
  KKT_TREE=$OA1 bash tools/fin_golden.sh compare > $O/fin_control.log 2>&1; mark fin; }
step proof || {
  copy kkt_oa2_proof; bash /root/bk2_srv.sh $KKT_TREE kkt_oa2_proof 8048 > /dev/null; up 8048
  curl -s -o /dev/null -w "openapi %{http_code} %{size_download}\n" localhost:8048/api/openapi.json > $O/openapi.txt
  python tools/lab/oa2_keys.py --base http://127.0.0.1:8048 --db kkt_oa2_proof --out $KKT_LAB_TMP/oa2_proof_keys.json > $O/proof_keys.log 2>&1
  DB_NAME=kkt_oa2_proof timeout 3600 python tools/isolation_proof.py --base http://127.0.0.1:8048 --db kkt_oa2_proof --oa-keys $KKT_LAB_TMP/oa2_proof_keys.json \
    --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
  rm -f $KKT_LAB_TMP/oa2_proof_keys.json; pkill -f "port 8048"; drop kkt_oa2_proof; mark proof; }
for M in sa rs; do
  step $M || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_shards.sh $M $O/$M > $O/${M}_run.log 2>&1; mark $M; }
done
step boot || { DB_NAME=kkt_bk2_boot timeout 5400 python tools/lab/bk2_boot.py --src kkt_r5_src --base-tree $R7 \
  --expect $KKT_TREE/memory/qa/phaseOA2/boot_expected.json --out $O/oa2_boot.json > $O/boot.log 2>&1; mark boot; }
echo "OA2 GATE DONE $(date -u +%T)" >> $O/steps.txt
