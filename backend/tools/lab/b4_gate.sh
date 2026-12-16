#!/bin/bash
# B4 gates, sequential (nohup-safe): r2_final vs phase-release-3 (harness, FIN golden, CI, served, both suite modes),
# then the restore drills from real Supabase parts, then Q-185/186 speed during backup. Usage: b4_gate.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step final || { bash tools/lab/r2_final.sh $O/final phase-release-3 > $O/final_run.log 2>&1; mark final; }
step drills || { bash tools/lab/b4_drills.sh $O/drills > $O/drills_run.log 2>&1; mark drills; }
step speed || { timeout 2400 python tools/lab/b4_speed.py --out $O/speed.txt > $O/speed.log 2>&1; mark speed; }
echo "B4 GATE DONE $(date -u +%T)" >> $O/steps.txt
