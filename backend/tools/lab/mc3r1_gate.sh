#!/bin/bash
# MC3-r1 merge gates on /app HEAD (resumable): preview isolation proof (own links), then r2_final vs phase-release-5
# (harness + FIN record/compare, CI, served == fresh, both suite modes with Q-96 and the full proof on).
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step final || { KKT_ISOLATION_PROOF=1 bash tools/lab/r2_final.sh $O/final phase-release-5 > $O/final_run.log 2>&1; mark final; }
echo "MC3R1 GATE DONE $(date -u +%T)" >> $O/steps.txt
