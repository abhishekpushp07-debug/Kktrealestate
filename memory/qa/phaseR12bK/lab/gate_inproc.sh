#!/bin/bash
# R12b-K Q-1685 root cause: in-process timing, both codes on ONE read-only copy, alternating x3. ALONE.
O=/root/r12bk/g2; . /root/r12bk/lib.sh; SD=$KKT_LAB_TMP/r12bk_sa_mongo
export MONGO_URL=mongodb://127.0.0.1:27142 R12BK_DB=kkt_r12bk_inproc LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-r2-speed-bypass KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400
rm -rf $SD; mkdir -p $SD
prlimit --nofile=1048576:1048576 mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null
mongorestore --uri $MONGO_URL --gzip --archive=/var/lib/kkt_lab/r12bk_prev.archive.gz --quiet --nsFrom="test_database.*" --nsTo="$R12BK_DB.*" --drop
# one start of 12.2.2 so the copy carries 12.2.2's indexes/migrations (12.0.2 then reads the same data)
: > $O/inproc.txt
for r in 1 2 3; do for t in $T02 $T22; do
  (cd $t/backend && timeout 900 /root/.venv/bin/python /root/r12bk/inproc_ab.py 2>>$O/inproc.err | grep '^{"version"' | tail -1) >> $O/inproc.txt
done; done
mongosh --port 27142 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 1; rm -rf $SD
echo "STEP inproc DONE $(date -u +%T)" >> $O/steps.txt
