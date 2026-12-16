#!/bin/bash
# Release-6 gate (MC3-r1, MC3-r2, MC4, MC4-r1 on top of phase-release-5). Resumable steps. Usage: r6_gate.sh OUTDIR
# boot: live-like Release-5 copy (R5 boots the R4 live-like copy as live did) → R5 restart control → this build
# proof_preview / proof_vol: isolation proof incl. own_links · ties: volume tie-outs · scans: MC4 wording (scratch)
# speed: Release 5 vs this build · final: both suites from scratch (4 shards × 1 worker, full proof on), harness, FIN, CI, served
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; R5=/tmp/wt_phase-release-5
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
[ -d $R5 ] || { git -C /app worktree prune; git -C /app worktree add -f $R5 phase-release-5 > /dev/null 2>&1; }; cp .env $R5/backend/.env
mongosh --quiet "$MONGO_URL/kkt_r5_src" --eval 'db.users.countDocuments({})' | grep -qv '^0$' || \
  python tools/restore_supabase.py --env preview --run a6ef8371cd1f --into kkt_r5_src > $O/r4_copy_restore.log 2>&1
step boot || { timeout 5400 python tools/lab/r6_boot.py --src kkt_r5_src --base-tree $R5 --out $O/r6_boot.json > $O/boot.log 2>&1; mark boot; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step proof_vol || { timeout 7200 python tools/lab/mc3_labs.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume \
  --dst kkt_mc3_vol --out $O/proof_vol > $O/proof_vol.log 2>&1; mark proof_vol; }
step ties || { bash tools/lab/r2_volume_ties2.sh $O/ties > $O/ties_run.log 2>&1; mark ties; }
step scans || {
  S=http://127.0.0.1:8031; SDB=kkt_wt_src; P=582913
  (DB_NAME=$SDB KKT_PREVIEW_DB=$SDB LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local nohup python -m uvicorn server:app \
    --host 127.0.0.1 --port 8031 > $O/scratch_8031.log 2>&1 &)
  for i in $(seq 60); do curl -sf $S/api/health > /dev/null && break; sleep 2; done
  (cd /root/wt && git fetch -q origin main && git merge -q --ff-only origin/main && cd frontend && REACT_APP_BACKEND_URL= yarn build > $O/scan_build.log 2>&1 \
    && rm -rf /tmp/r6_scan_build && cp -r build /tmp/r6_scan_build)  # the worktree at HEAD: never touches the served build
  node tools/lab/mc4_literal_scan.mjs /app/frontend/src $O/literals.json > $O/literals.log 2>&1
  for W in TS7505:9876575005 TS7404:9876574004; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_wording_scan.py --base $S --db $SDB --who $W:$P --out $O/api_$C.json > $O/api_$C.log 2>&1
  done
  (python tools/lab/mc4_scan_serve.py --build /tmp/r6_scan_build --api $S --port 8098 > $O/serve.log 2>&1 &); sleep 3
  for W in TS7303:9876573003 TS7505:9876575005; do C=${W%%:*}
    DB_NAME=$SDB python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db $SDB --who $W:$P \
      --out $O/screens_$C.json > $O/screens_$C.log 2>&1
  done
  DB_NAME=$SDB python tools/lab/mc4_tieouts.py --base $S --db $SDB --who TS7505:9876575005:$P --who TS7404:9876574004:$P \
    --who TS7303:9876573003:$P --who TS7101:9876571001:$P --who TS7202:9876572002:$P --out $O/mc4_tieouts.json > $O/mc4_tieouts.log 2>&1
  pkill -f mc4_scan_serve.py; pkill -f "port 8031"; mark scans; }
step speed || { timeout 5400 python tools/lab/r3_speed_ab.py --r1 $R5/backend --cur /app/backend --rounds 24 --out $O/speed.json > $O/speed.log 2>&1; mark speed; }
step final || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_final.sh $O/final phase-release-5 > $O/final_run.log 2>&1; mark final; }
echo "R6 GATE DONE $(date -u +%T)" >> $O/steps.txt
