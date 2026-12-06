#!/bin/bash
# Release-7 gate (BK, CX, OA0, DR-off on top of phase-release-6, live). Resumable steps. Usage: r7_gate.sh OUTDIR
# boot: live-like copy, Release 6 as live → R6 restart control → this build, run as production (billpe.com, DEMO_AUTO_REFRESH=true)
# proof_preview / proof_vol · ties: volume tie-outs · scans: MC4 wording on 2 Standard-English companies + money tie-outs
# speed: Release 6 vs this build, interleaved, 3 runs · final: harness + FIN vs phase-release-6, CI, served, both suites
# controls: harness + FIN Release 6 vs Release 6 (order-only baseline). All scratch under $KKT_LAB_TMP, never /tmp.
cd /app/backend && set -a && . ./.env && set +a
export KKT_LAB_TMP=${KKT_LAB_TMP:-/var/lib/kkt_lab}; mkdir -p $KKT_LAB_TMP
O=$1; mkdir -p $O; R6=$KKT_LAB_TMP/wt_phase-release-6; HD=$KKT_LAB_TMP/wt_head
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
[ -d $R6 ] || { git -C /app worktree prune; git -C /app worktree add -f --detach $R6 phase-release-6 > /dev/null 2>&1; }; cp .env $R6/backend/.env
mongosh --quiet "$MONGO_URL/kkt_r5_src" --eval 'db.users.countDocuments({})' | grep -qv '^0$' || \
  python tools/restore_supabase.py --env preview --run a6ef8371cd1f --into kkt_r5_src > $O/live_copy_restore.log 2>&1
step boot || { timeout 5400 python tools/lab/r7_boot.py --src kkt_r5_src --base-tree $R6 --out $O/r7_boot.json > $O/boot.log 2>&1; mark boot; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step proof_vol || { timeout 7200 python tools/lab/mc3_labs.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume \
  --dst kkt_mc3_vol --out $O/proof_vol > $O/proof_vol.log 2>&1; mark proof_vol; }
step ties || { bash tools/lab/r2_volume_ties2.sh $O/ties > $O/ties_run.log 2>&1; mark ties; }
step scans || {
  S=http://127.0.0.1:8031; SDB=kkt_r7_scan; P=582913
  mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$SDB.*"
  (DB_NAME=$SDB KKT_PREVIEW_DB=$SDB LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local nohup python -m uvicorn server:app \
    --host 127.0.0.1 --port 8031 > $O/scratch_8031.log 2>&1 &)
  for i in $(seq 60); do curl -sf $S/api/health > /dev/null && break; sleep 2; done
  [ -d $HD ] || git -C /app worktree add -f --detach $HD HEAD > /dev/null 2>&1
  (cd $HD && git checkout -q --detach $(git -C /app rev-parse HEAD) && cp /app/frontend/.env frontend/.env && ln -sfn /app/frontend/node_modules frontend/node_modules \
    && cd frontend && BUILD_PATH=$KKT_LAB_TMP/r7_scan_build REACT_APP_BACKEND_URL= node scripts/build.js > $O/scan_build.log 2>&1)
  node tools/lab/mc4_literal_scan.mjs /app/frontend/src $O/literals.json > $O/literals.log 2>&1
  for W in TS7505:9876575005 TS7404:9876574004; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_wording_scan.py --base $S --db $SDB --who $W:$P --out $O/api_$C.json > $O/api_$C.log 2>&1
  done
  (python tools/lab/mc4_scan_serve.py --build $KKT_LAB_TMP/r7_scan_build --api $S --port 8098 > $O/serve.log 2>&1 &); sleep 3
  for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db $SDB --who $W:$P \
      --out $O/screens_$C.json > $O/screens_$C.log 2>&1
  done
  for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}  # CX pieces must be invisible to Standard-English companies
    DB_NAME=$SDB python tools/lab/r7_cx_invisible.py --web http://127.0.0.1:8098 --base $S --who $W:$P --out $O/cx_invisible_$C.json \
      > $O/cx_invisible_$C.log 2>&1
  done
  DB_NAME=$SDB python tools/lab/mc4_tieouts.py --base $S --db $SDB --who TS7505:9876575005:$P --who TS7404:9876574004:$P \
    --who TS7303:9876573003:$P --who TS7101:9876571001:$P --who TS7202:9876572002:$P --out $O/mc4_tieouts.json > $O/mc4_tieouts.log 2>&1
  pkill -f mc4_scan_serve.py; pkill -f "port 8031"; mongosh --quiet "$MONGO_URL/$SDB" --eval 'db.dropDatabase()' > /dev/null; mark scans; }
for i in 1 2 3; do step speed$i || { timeout 5400 python tools/lab/r3_speed_ab.py --r1 $R6/backend --cur /app/backend --rounds 24 \
  --out $O/speed$i.json > $O/speed$i.log 2>&1; mark speed$i; }; done
step final || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_final.sh $O/final phase-release-6 > $O/final_run.log 2>&1; mark final; }
step controls || { KKT_TREE=$R6 bash tools/golden.sh compare > $O/golden_control.log 2>&1
  KKT_TREE=$R6 bash tools/fin_golden.sh compare > $O/fin_control.log 2>&1; mark controls; }
echo "R7 GATE DONE $(date -u +%T)" >> $O/steps.txt
