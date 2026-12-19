#!/bin/bash
# R12b-K item 11: EL with writes in flight (bkal3_lab --part lock = JRN-1028) on 12.2.2, fresh RS copy each run, x2. ALONE.
O=/root/r12bk/g2; T=/app/memory/qa/phaseBKALIFE/lab
for n in 5 6; do
  grep -q "^STEP elw$n DONE" $O/steps.txt && continue
  RS=1 bash $T/bka3a_srv.sh copy > $O/elw${n}_up.log 2>&1 && bash $T/bka3a_srv.sh srv server 8092 /root/r12bkwt >> $O/elw${n}_up.log 2>&1
  (cd /root/r12bkwt/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
    && PYTHONPATH=/root/r12bkwt/backend/tools/lab:/root/r12bkwt/backend timeout 1800 /root/.venv/bin/python /root/r12bk/labcopy/bkal3_lab.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/elw$n.json --part lock > $O/elw$n.txt 2>&1)
  echo "STEP elw$n DONE $(date -u +%T) $(tail -1 $O/elw$n.txt | cut -c1-300) | $(tail -1 $O/elw${n}_up.log)" >> $O/steps.txt
  bash $T/bka3a_srv.sh down > /dev/null 2>&1
done
date -u +%T > /root/r12bk/elw.done
