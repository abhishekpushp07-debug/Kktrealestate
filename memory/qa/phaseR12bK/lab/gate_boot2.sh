#!/bin/bash
# R12b-K item 9 re-run: optional keys MISSING (unset, not empty), + KKT_EXPECT_TRANSACTIONS on RS / standalone, + no MONGO_URL.
O=/root/r12bk/g2; . /root/r12bk/lib.sh; cd $T22/backend; L=$KKT_LAB_TMP/r12bk_logs; PA=$KKT_LAB_TMP/r12bk_prev.archive
step boot2 || { mup; [ -f $PA ] || snap $PA; rest $PA kkt_r12bk_boot; B=$O/boot2.txt; : > $B
  UN=$(for k in $(grep -oE '^[A-Z][A-Z0-9_]*' /app/backend/.env | grep -vxF -f $O/boot_required.txt | grep -vx 'MONGO_URL\|DB_NAME'); do echo -n "-u $k "; done)
  echo "unset: $(echo $UN | sed 's/-u //g')" >> $B
  FS=$(cd $T22/backend && $PY -c "from tools import fake_storage as f; print(f.ensure())"); pkill -f "port 8054"; sleep 1
  (env $UN MONGO_URL=$M DB_NAME=kkt_r12bk_boot KKT_PREVIEW_DB=kkt_r12bk_boot KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 KKT_JOB_SETTLE_S=86400 BACKUP_ENABLED=0 \
    KKT_EXPECT_TRANSACTIONS=1 nohup $PY -m uvicorn server:app --host 127.0.0.1 --port 8054 > $L/boot2_opt.log 2>&1 &)
  for i in $(seq 120); do curl -s -m 5 localhost:8054/api/health | grep -q '"done":true' && break; sleep 3; done
  for p in /api/health /api/ready /api/owner-app/v1/health /api/openapi.json /; do echo "keys-missing+expect-tx(RS) $p $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8054$p)" >> $B; done
  echo "health: $(curl -s localhost:8054/api/health | cut -c1-600)" >> $B; echo "ready: $(curl -s localhost:8054/api/ready)" >> $B
  echo "tracebacks $(grep -c Traceback $L/boot2_opt.log) (bcrypt: $(grep -c "__about__" $L/boot2_opt.log))" >> $B; PORT=8054 stop
  SD=$KKT_LAB_TMP/r12bk_sa_mongo; rm -rf $SD; mkdir -p $SD; mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null
  mongodump --uri=$M --db=kkt_r12bk_boot --archive --quiet | mongorestore --uri=mongodb://127.0.0.1:27142 --archive --quiet --drop
  (M=mongodb://127.0.0.1:27142; PORT=8054; srv $T22 kkt_r12bk_boot $L/boot2_sa.log KKT_EXPECT_TRANSACTIONS=1
   for p in /api/health /api/ready; do echo "expect-tx(standalone) $p $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8054$p)" >> $B; done
   echo "ready: $(curl -s localhost:8054/api/ready)" >> $B; stop
   srv $T22 kkt_r12bk_boot $L/boot2_sa0.log
   echo "no-expect(standalone) /api/ready $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8054/api/ready)" >> $B; stop)
  mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; rm -rf $SD
  (cd $T22/backend && env -u MONGO_URL timeout 60 $PY -c "import server" > $L/boot2_nomongo.log 2>&1; echo "no-MONGO_URL import rc=$? $(grep -oE "KeyError: '[A-Z_]+'" $L/boot2_nomongo.log | tail -1)" >> $B)
  (cd $T22/backend && env ACCESS_TOKEN_MINUTES= timeout 60 $PY -c "import deps" > $L/boot2_empty.log 2>&1; echo "ACCESS_TOKEN_MINUTES='' import rc=$? $(grep -oE 'ValueError: .{0,60}' $L/boot2_empty.log | tail -1)" >> $B)
  drop kkt_r12bk_boot; mark boot2 "$(grep -c '' $B) lines"; }
