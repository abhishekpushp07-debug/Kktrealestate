#!/bin/bash
O=/root/wpf/bw1r; mkdir -p $O
bash /root/ka/tools/bw1r/ab_up.sh > $O/ab_up.log 2>&1
cd /root/bw1rwt/backend && set -a && . /app/backend/.env && set +a
MONGO_URL=mongodb://127.0.0.1:27131 DB_NAME=kkt_oabk_lab PYTHONPATH=/root/bw1rwt/backend/tools/lab:/root/bw1rwt/backend timeout 3600 /root/.venv/bin/python /root/ka/tools/bw1r/oabk_web_ab.py --a http://localhost:8072 --db-a kkt_oabk_lab --b http://localhost:8073 --db-b kkt_oabk_lab --out $O/web_ab.json > $O/web_ab.log 2>&1
echo "rc=$?" >> $O/web_ab.log
MONGO_URL=mongodb://127.0.0.1:27131 PYTHONPATH=/root/bw1rwt/backend/tools/lab:/root/bw1rwt/backend timeout 1800 /root/.venv/bin/python /root/ka/tools/bw1r/busy_lab.py --url http://localhost:8073 --db kkt_oabk_lab --out $O/busy.json > $O/busy.log 2>&1; echo "rc=$?" >> $O/busy.log
pkill -f "port 8072"; pkill -f "port 8073"; pkill -f "port 8071"
echo "ALL DONE $(date -u +%T)" > $O/steps.txt
