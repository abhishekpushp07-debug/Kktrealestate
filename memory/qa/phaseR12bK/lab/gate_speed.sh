#!/bin/bash
# R12b-K items 7 + 8, ALONE, on a standalone private mongod 27142 (0.5 GB cache, the R11 set-up). Resumable (g2/steps.txt).
O=/root/r12bk/g2; . /root/r12bk/lib.sh; cd $T22/backend; SD=$KKT_LAB_TMP/r12bk_sa_mongo; SU=mongodb://127.0.0.1:27142
sup() { mongosh --port 27142 --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && return 0; rm -rf $SD; mkdir -p $SD
  prlimit --nofile=1048576:1048576 mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null; }
for s in "t02 $T02" "t21 $T21" "t22 $T22"; do set -- $s; D=kkt_fingold_$1   # item 3 laws: tools/tieout.py (report/tile vs raw) per code
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; ASOF=true srv $2 $D $KKT_LAB_TMP/r12bk_logs/$1.log
    (cd $T22/backend/tools && MONGO_URL=$M DB_NAME=$D timeout 2400 $PY tieout.py --base http://127.0.0.1:$PORT --out $O/$1_tieout.md > $O/$1_tieout.log 2>&1; echo "EXIT $?" >> $O/$1_tieout.log)
    stop; drop $D; mark $1 "PASS $(grep -c 'PASS' $O/$1_tieout.md) FAIL $(grep -c 'FAIL' $O/$1_tieout.md)"; }
done; mdown
step iso_vol3 || { sup; ( while true; do echo "$(date -u +%T) $(curl -s -m 3 localhost:8071/api/health | grep -oE '"phase":"[^"]*"')" >> $O/iso_vol3_phases.txt; sleep 15; done ) & SMP=$!
  PYTHONUNBUFFERED=1 MONGO_URL=$SU timeout 4800 $PY /root/r12bk/mc3_long.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume --dst kkt_r12bk_isovol --out $O/iso_vol3 > $O/iso_vol3.log 2>&1
  kill $SMP; pkill -f "port 8071"; cp $KKT_LAB_TMP/mc1lab_8071.log $O/iso_vol3_server.log; mongosh --port 27142 --quiet --eval "db.getSiblingDB('kkt_r12bk_isovol').dropDatabase()" >/dev/null
  mark iso_vol3 "$(tail -1 $O/iso_vol3.log | cut -c1-200)"; }
for n in s1 s2 s3 sc s21; do step $n || { sup; C=$T22/backend; [ $n = sc ] && C=$T02/backend; [ $n = s21 ] && C=$T21/backend
  for p in 8041 8042; do pkill -f "port $p"; done
  MONGO_URL=$SU PYTHONPATH=$T22/backend/tools/lab timeout 3600 $PY /root/r12bk/r3_speed_ab_lab.py --r1 $T02/backend --cur $C --rounds 24 --out $O/$n.json > $O/$n.log 2>&1
  for p in 8041 8042; do pkill -f "port $p"; done
  for d in kkt_r3ab_r2 kkt_r3ab_cur; do mongosh --port 27142 --quiet --eval "db.getSiblingDB('$d').dropDatabase()" >/dev/null; done
  mark $n "$(tail -1 $O/$n.log | cut -c1-240)"; }; done
step load2 || { sup; [ -f $KKT_LAB_TMP/r12bk_prev.archive ] || { mup; snap $KKT_LAB_TMP/r12bk_prev.archive; }; gzip -c $KKT_LAB_TMP/r12bk_prev.archive > $KKT_LAB_TMP/r12bk_prev.archive.gz
  MONGO_URL=$SU timeout 3600 $PY tools/lab/load_lab.py --archive $KKT_LAB_TMP/r12bk_prev.archive.gz --src $PREVIEW_DB --workers 1 --out $O/load.md > $O/load.log 2>&1; echo "EXIT $?" >> $O/load.log
  mark load2 "$(tail -3 $O/load.log | tr '\n' ' ' | cut -c1-240)"; }
mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; rm -rf $SD; mdown
echo "SPEED DONE $(date -u +%T)" >> $O/steps.txt
