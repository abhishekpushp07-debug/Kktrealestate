#!/bin/bash
# usage: PY=… sec2_arm.sh NAME TREE : the SEC2 matrix ALONE with the SEC2 harness (memory/qa/phaseSEC/lab/sec2_srv.sh: own RS
# copy, fake storage + fake Supabase); lab script = the candidate's (fixed) sec2_lab.py; per-route rows dir (the SEC2
# resume method): when a pass stops because one fresh copy has no Available priced flat left, the next pass resumes
# on a NEW fresh copy.
O=/root/dep/sec2; R=$O/rows_$1; mkdir -p $R; H=/root/dep
for pass in 1 2 3 4 5; do
  (bash $H/sec2_srv.sh copy && bash $H/sec2_srv.sh srv $2) > $O/up_$1_$pass.log 2>&1 || { echo "SEC2 $1 pass $pass: up failed" >> $O/steps.txt; exit 1; }
  (cd /root/candwt/backend && set -a && . /app/backend/.env && set +a && \
   MONGO_URL="mongodb://127.0.0.1:27144/?replicaSet=rs2" LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
   timeout 7200 /root/.venv/bin/python tools/lab/sec2_lab.py --base http://127.0.0.1:8094 --db kkt_sec2_lab --out $O/sec2_$1.json --rows $R ${ONLY:+--only $ONLY} > $O/sec2_$1_p$pass.log 2>&1)
  cp /var/lib/kkt_lab/sec2_srv.log $O/server_$1_$pass.log 2>/dev/null
  bash $H/sec2_srv.sh down > /dev/null 2>&1
  echo "SEC2 $1 pass $pass $(date -u +%T) routes $(ls $R | wc -l) $(tail -1 $O/sec2_$1_p$pass.log | cut -c1-300)" >> $O/steps.txt
  grep -q "no Available priced flat left" $O/sec2_$1_p$pass.log || break
done
echo "SEC2 $1 DONE $(date -u +%T)" >> $O/steps.txt
