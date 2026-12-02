#!/bin/bash
# Release-5 gate (MC1 + MC2 r1-r3 + B4-r1 + MC3 proof on top of phase-release-4). Resumable steps. Usage: r5_gate.sh OUTDIR
# boot: live-like Release-4 copy → verified backup → stamping → 0 company-less → enforce → sweep → KKT same → sign-up off
# proof_preview / proof_vol: the isolation proof (Q-204/205/206) on preview A, B, KKT and on the volume copy + 2 lab companies
# ties: volume tie-outs · speed: Release 4 vs this build · final: both suites (full proof on), harness, FIN, CI, served
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; R4=/tmp/wt_phase-release-4
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
[ -d $R4 ] || { git -C /app worktree prune; git -C /app worktree add -f $R4 phase-release-4 > /dev/null 2>&1; }; cp .env $R4/backend/.env
mongosh --quiet "$MONGO_URL/kkt_r5_src" --eval 'db.users.countDocuments({})' | grep -qv '^0$' || \
  python tools/restore_supabase.py --env preview --run a6ef8371cd1f --into kkt_r5_src > $O/r4_copy_restore.log 2>&1
step boot || { timeout 3600 python tools/lab/r5_boot.py --src kkt_r5_src --base-tree $R4 --out $O/r5_boot.json > $O/boot.log 2>&1; mark boot; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step proof_vol || { timeout 7200 python tools/lab/mc3_labs.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume \
  --dst kkt_mc3_vol --out $O/proof_vol > $O/proof_vol.log 2>&1; mark proof_vol; }
step ties || { bash tools/lab/r2_volume_ties2.sh $O/ties > $O/ties_run.log 2>&1; mark ties; }
step speed || { timeout 5400 python tools/lab/r3_speed_ab.py --r1 $R4/backend --cur /app/backend --rounds 24 --out $O/speed.json > $O/speed.log 2>&1; mark speed; }
step final || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_final.sh $O/final phase-release-4 > $O/final_run.log 2>&1; mark final; }
echo "R5 GATE DONE $(date -u +%T)" >> $O/steps.txt
