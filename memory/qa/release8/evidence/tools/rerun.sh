#!/bin/bash
# after the r8f1 merge: re-run the gate rows D1 touches, then the lab rows on the final main
cd /app/backend && set -a && . ./.env && set +a; export KKT_LAB_TMP=/var/lib/kkt_lab
O=/root/r8/rerun; mkdir -p $O
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }; mark() { echo "STEP $1 DONE $(date -u +%T)" >> $O/steps.txt; }
step scans || { /root/r8/scans.sh /root/r8/scans2 > $O/scans.out 2>&1; mark scans; }
step proof_preview || { timeout 3600 python tools/isolation_proof.py --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 \
  --staff TS7101:9710100001:605918 --out $O/proof_preview > $O/proof_preview.log 2>&1; mark proof_preview; }
step final2 || { bash tools/lab/r2_final.sh $O/final2 phase-release-7 " " > $O/final2.log 2>&1; mark final2; }
rm -f /root/r8/HOLD; /root/r8/lab_gate.sh > /root/r8/lab_gate.out 2>&1
echo "RERUN DONE $(date -u +%T)" >> $O/steps.txt
