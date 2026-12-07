#!/bin/bash
# KA chain 5 (after chain4): JRN-699 extras - ka booted as production (ka venv, 1 worker, no reload, ERP_PUBLIC_URL=https://billpe.com)
# on a fresh kkt_r5_src copy: /api/health ok, /api/openapi.json 200, 0 startup errors in the log.
while [ ! -f /root/ka/chain4.done ]; do sleep 30; done
. /root/ka/lab.sh
mongo_up
mongosh "$LURL/kkt_ka_boot2" --quiet --eval 'db.dropDatabase()' > /dev/null
mongodump --uri="$PREVIEW_URL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop --nsFrom="kkt_r5_src.*" --nsTo="kkt_ka_boot2.*"
pkill -f "port 8063"; sleep 1
( cd /root/kawt/backend && MONGO_URL=$LURL DB_NAME=kkt_ka_boot2 ERP_PUBLIC_URL=https://billpe.com PYTHONDONTWRITEBYTECODE=1 \
  nohup $KAPY -m uvicorn server:app --host 127.0.0.1 --port 8063 --workers 1 > $O/prodboot.log 2>&1 & )
T0=$(date +%s.%N)
for i in $(seq 120); do curl -sf localhost:8063/api/health > /dev/null && break; sleep 1; done
T1=$(date +%s.%N); sleep 20
{ echo "uvicorn $($KAPY -c 'import uvicorn;print(uvicorn.__version__)') (ka venv), 1 worker, no reload, ERP_PUBLIC_URL=https://billpe.com, db kkt_ka_boot2 = kkt_r5_src copy"
  echo "health_after_s $(python3 -c "print(round($T1-$T0,1))")"
  echo "health $(curl -s localhost:8063/api/health)"
  echo "openapi $(curl -s -o /dev/null -w '%{http_code} %{size_download}B' localhost:8063/api/openapi.json)"
  echo "log_errors $(grep -ciE 'traceback|^error|exception|No response returned' $O/prodboot.log)"
} > $O/prodboot.txt
pkill -f "port 8063"; sleep 2
mongosh "$LURL/kkt_ka_boot2" --quiet --eval 'db.dropDatabase()' > /dev/null
mongo_down
echo "CHAIN5 DONE $(date -u +%T)" >> $O/steps.txt
