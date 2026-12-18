#!/bin/bash
# Release-4 gate (B4 on top of phase-release-3): startup check on a release-3 copy, then r2_final from scratch vs
# phase-release-3 (harness, FIN golden, CI, served, sharded suites standalone + replica-set). Usage: r4_gate.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step startup || { bash tools/lab/r3_startup.sh $O/startup phase-release-3 > $O/startup_run.log 2>&1; mark startup; }
step final || { bash tools/lab/r2_final.sh $O/final phase-release-3 > $O/final_run.log 2>&1; mark final; }
echo "R4 GATE DONE $(date -u +%T)" >> $O/steps.txt
