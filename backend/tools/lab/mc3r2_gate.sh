#!/bin/bash
# MC3-r2 gates on /app HEAD (resumable): preview isolation proof, harness + FIN vs phase-release-5, CI, served == fresh.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step proof || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1; mark proof; }
step golden || { bash tools/golden.sh compare > $O/golden.log 2>&1; mark golden; }
step fin || { bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; mark fin; }
step ci || { bash tools/ci_build_check.sh > $O/ci_build.log 2>&1; mark ci; }
step served || { bash tools/served_build_check.sh > $O/served_build.log 2>&1; mark served; }
echo "MC3R2 GATE DONE $(date -u +%T)" >> $O/steps.txt
