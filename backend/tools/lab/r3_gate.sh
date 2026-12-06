#!/bin/bash
# Release-3 gate (sequential, nohup-safe, resumable per step) on the current tag vs phase-release-2:
# identity on the release-2 copy, volume tie-outs, mixed-load speed (sign-in included), then r2_final (harness + FIN
# golden vs phase-release-2, CI, served==fresh, sharded suites standalone + replica-set). Usage: r3_gate.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step q168 || { bash tools/lab/b1b_q168_restored.sh $O/q168 > $O/q168.log 2>&1; mark q168; }
step q175 || { bash tools/lab/b2_q175_restored.sh $O/q175 > $O/q175.log 2>&1; mark q175; }
step q179 || { bash tools/lab/b3_q179.sh $O/q179 r2 > $O/q179_run.log 2>&1; mark q179; }
step ties || { bash tools/lab/r2_volume_ties.sh $O/ties > $O/ties_run.log 2>&1; mark ties; }
step speed || {
  [ -d /tmp/wt_r2 ] || git -C /app worktree add -f /tmp/wt_r2 phase-release-2 > /dev/null 2>&1
  cp .env /tmp/wt_r2/backend/.env
  timeout 3000 python tools/lab/r3_speed_ab.py --r1 /tmp/wt_r2/backend --cur /app/backend --rounds 16 --out $O/speed.txt > $O/speed.log 2>&1
  pkill -f "port 804[12]"; for d in kkt_r3ab_r2 kkt_r3ab_cur; do mongosh --quiet "$MONGO_URL/$d" --eval 'db.dropDatabase()' > /dev/null; done
  mark speed; }
step final || { bash tools/lab/r2_final.sh $O/final phase-release-2 > $O/final_run.log 2>&1; mark final; }
echo "R3 GATE DONE $(date -u +%T)" >> $O/steps.txt
