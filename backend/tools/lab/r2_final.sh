#!/bin/bash
# Release-2 final-HEAD gates (sequential, nohup-safe, resumable per step): harness + FIN golden vs phase-release-1,
# CI, served==fresh, then the sharded suites (standalone, then replica-set strict). Usage: tools/lab/r2_final.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE" >> $O/steps.txt; }
step golden || { bash tools/golden.sh record phase-release-1 > $O/golden_record.log 2>&1; bash tools/golden.sh compare > $O/golden.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh record phase-release-1 > $O/fin_golden_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; mark fin; }
step ci || { bash tools/ci_build_check.sh > $O/ci_build.log 2>&1; mark ci; }
step served || { bash tools/served_build_check.sh > $O/served_build.log 2>&1; mark served; }
step sa || { bash tools/lab/r2_shards.sh sa $O/sa; mark sa; }
step rs || { bash tools/lab/r2_shards.sh rs $O/rs; mark rs; }
echo FINAL DONE >> $O/steps.txt
