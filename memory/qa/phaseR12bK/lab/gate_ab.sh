#!/bin/bash
# R12b-K Q-1685 root-cause A/B (interleaved, unloaded) x2, ALONE, standalone mongod 27142. Resumable.
O=/root/r12bk/g2; . /root/r12bk/lib.sh; cd $T22/backend; SD=$KKT_LAB_TMP/r12bk_sa_mongo
export MONGO_URL=mongodb://127.0.0.1:27142
sup() { mongosh --port 27142 --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && return 0; rm -rf $SD; mkdir -p $SD
  prlimit --nofile=1048576:1048576 mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null; }
for n in ab1 ab2; do
  grep -q "^STEP $n DONE" $O/steps.txt && continue
  sup
  timeout 3000 /root/.venv/bin/python /root/r12bk/detail_ab.py $T02/backend $T22/backend $O/$n.json > $O/$n.log 2>&1
  echo "STEP $n DONE $(date -u +%T) $(tail -1 $O/$n.log | cut -c1-600)" >> $O/steps.txt
  for p in 8041 8042; do pkill -f "port $p" ; done
done
mongosh --port 27142 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 1; rm -rf $SD
date -u +%T > /root/r12bk/ab.done
