#!/bin/bash
mkdir -p /root/pn1; bash /root/ka/tools/ab_up.sh /app /root/pn1wt > /root/pn1/ab_up.log 2>&1
cd /root/pn1wt/backend && set -a && . /app/backend/.env && set +a
MONGO_URL=mongodb://127.0.0.1:27131 DB_NAME=kkt_oabk_lab timeout 1800 /root/.venv/bin/python tools/lab/pn1_signin.py --a http://localhost:8072 --b http://localhost:8073 --db kkt_oabk_lab --out /root/pn1/signin.json > /root/pn1/signin.log 2>&1
echo "rc=$?" >> /root/pn1/signin.log
