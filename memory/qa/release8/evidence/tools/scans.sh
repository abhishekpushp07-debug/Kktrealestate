#!/bin/bash
# R8 gate scans step (r7_scans.sh + owner-app invisibility), standalone (seeds the 3 Standard-English companies first). Usage: r7_scans.sh OUTDIR
cd /app/backend && set -a && . ./.env && set +a
export KKT_LAB_TMP=${KKT_LAB_TMP:-/var/lib/kkt_lab}; O=$1; mkdir -p $O; HD=$KKT_LAB_TMP/wt_head
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step scans || {
  S=http://127.0.0.1:8031; SDB=kkt_r8_scan; P=582913
  mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$SDB.*"
  (DB_NAME=$SDB KKT_PREVIEW_DB=$SDB COMPANY_SIGNUP_ENABLED=on LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local nohup python -m uvicorn server:app \
    --host 127.0.0.1 --port 8031 > $O/scratch_8031.log 2>&1 &)
  for i in $(seq 60); do curl -sf $S/api/health > /dev/null && break; sleep 2; done
  for D in 7303 7404 7505; do  # 3 Standard-English tester companies, built through the app's own APIs (scratch only)
    DB_NAME=$SDB LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local python tools/lab/mc3_seed.py --base $S --db $SDB \
      --name "tscheck SE Builders $D" --digits $D --phone 98765${D:0:2}00${D:3:1} > $O/seed_$D.log 2>&1
  done
  [ -d $HD ] || git -C /app worktree add -f --detach $HD HEAD > /dev/null 2>&1
  (cd $HD && git checkout -q --detach $(git -C /app rev-parse HEAD) && cp /app/frontend/.env frontend/.env && ln -sfn /app/frontend/node_modules frontend/node_modules \
    && cd frontend && BUILD_PATH=$KKT_LAB_TMP/r8_scan_build REACT_APP_BACKEND_URL= node scripts/build.js > $O/scan_build.log 2>&1)
  node tools/lab/mc4_literal_scan.mjs /app/frontend/src $O/literals.json > $O/literals.log 2>&1
  for W in TS7505:9876575005 TS7404:9876574004; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_wording_scan.py --base $S --db $SDB --who $W:$P --out $O/api_$C.json > $O/api_$C.log 2>&1
  done
  (python tools/lab/mc4_scan_serve.py --build $KKT_LAB_TMP/r8_scan_build --api $S --port 8098 > $O/serve.log 2>&1 &); sleep 3
  for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db $SDB --who $W:$P \
      --out $O/screens_$C.json > $O/screens_$C.log 2>&1
  done
  for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}  # CX pieces must be invisible to Standard-English companies
    DB_NAME=$SDB python tools/lab/r7_cx_invisible.py --web http://127.0.0.1:8098 --base $S --who $W:$P --out $O/cx_invisible_$C.json \
      > $O/cx_invisible_$C.log 2>&1
  done
  for W in TS7303:9876573003 TS7404:9876574004 TS7505:9876575005; do C=${W%%:*}  # R8: owner-app pieces invisible too
    DB_NAME=$SDB python /root/r8/r8_oa_invisible.py --web http://127.0.0.1:8098 --base $S --who $W:$P --out $O/oa_invisible_$C.json \
      > $O/oa_invisible_$C.log 2>&1
  done
  DB_NAME=$SDB python tools/lab/mc4_tieouts.py --base $S --db $SDB --who TS7505:9876575005:$P --who TS7404:9876574004:$P \
    --who TS7303:9876573003:$P --who TS7101:9876571001:$P --who TS7202:9876572002:$P --out $O/mc4_tieouts.json > $O/mc4_tieouts.log 2>&1
  pkill -f mc4_scan_serve.py; pkill -f "port 8031"; mongosh --quiet "$MONGO_URL/$SDB" --eval 'db.dropDatabase()' > /dev/null; mark scans; }
