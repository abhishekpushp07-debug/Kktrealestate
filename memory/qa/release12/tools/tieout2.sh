#!/bin/bash
# R12a Q-1561 tie-out re-run: one fresh WPF lab copy, R11 then r12a on it (quiet servers), tools/tieout.py each.
O=/root/r12a/gate/tieout2; mkdir -p $O; K=/root/ka/tools; PY=/root/.venv/bin/python
for X in "/root/r11wt r11" "/root/r12awt r12a"; do set -- $X
  bash $K/wpf_lab.sh up $1 8081 > $O/up_$2.log 2>&1; sleep 60
  (cd $1/backend && set -a && . /app/backend/.env && set +a && MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_wpf_lab timeout 2400 $PY tools/tieout.py --base http://127.0.0.1:8081 --out $O/tieout_$2.md > $O/tieout_$2.log 2>&1; echo "EXIT $?" >> $O/tieout_$2.log)
  bash $K/wpf_lab.sh down > /dev/null 2>&1
done
echo DONE >> $O/done
