#!/bin/bash
export R12BK_BK=0004436c-3813-4155-b9ab-60665db3e033
# R12b-K items 7 + 8, ALONE, on a standalone private mongod 27142 (0.5 GB cache, the R11 set-up). Resumable (g2/steps.txt).
O=/root/r12bk/g2; . /root/r12bk/lib.sh; cd $T22/backend; SD=$KKT_LAB_TMP/r12bk_sa_mongo; SU=mongodb://127.0.0.1:27142
sup() { mongosh --port 27142 --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && return 0; rm -rf $SD; mkdir -p $SD
  prlimit --nofile=1048576:1048576 mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null; }
for s in "t02 $T02" "t21 $T21" "t22 $T22"; do set -- $s; D=kkt_fingold_$1   # item 3 laws: tools/tieout.py (report/tile vs raw) per code
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; ASOF=true srv $2 $D $KKT_LAB_TMP/r12bk_logs/$1.log
    (cd $T22/backend/tools && MONGO_URL=$M DB_NAME=$D timeout 2400 $PY tieout.py --base http://127.0.0.1:$PORT --out $O/$1_tieout.md > $O/$1_tieout.log 2>&1; echo "EXIT $?" >> $O/$1_tieout.log)
    stop; drop $D; mark $1 "PASS $(grep -c 'PASS' $O/$1_tieout.md) FAIL $(grep -c 'FAIL' $O/$1_tieout.md)"; }
done; mdown
for n in u1 u2 u3 uc; do step $n || { sup; C=$T22/backend; [ $n = uc ] && C=$T02/backend; [ $n = s21 ] && C=$T21/backend
  for p in 8041 8042; do pkill -f "port $p"; done
  MONGO_URL=$SU PYTHONPATH=$T22/backend/tools/lab timeout 3600 $PY /root/r12bk/r3_speed_ab_lab.py --r1 $T02/backend --cur $C --rounds 24 --out $O/$n.json > $O/$n.log 2>&1
  for p in 8041 8042; do pkill -f "port $p"; done
  for d in kkt_r3ab_r2 kkt_r3ab_cur; do mongosh --port 27142 --quiet --eval "db.getSiblingDB('$d').dropDatabase()" >/dev/null; done
  mark $n "$(tail -1 $O/$n.log | cut -c1-240)"; }; done
for p in 8041 8042 8071 8093; do pkill -f "port $p"; done
mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 1; rm -rf $SD
date -u +%T > /root/r12bk/speed3.done
