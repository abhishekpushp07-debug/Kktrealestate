#!/bin/bash
# R12b-K item 5 volume re-run, the R11 way: a standalone private mongod (27142, 0.5 GB cache), mc3_labs on the volume archive.
O=/root/r12bk/g2; . /root/r12bk/lib.sh; cd $T22/backend; AR=/root/kkt_db_backups/kkt_volume.archive.gz
step iso_vol2 || { SD=$KKT_LAB_TMP/r12bk_sa_mongo; mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; sleep 2; rm -rf $SD; mkdir -p $SD
  prlimit --nofile=1048576:1048576 mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null
  MONGO_URL=mongodb://127.0.0.1:27142 timeout 3600 $PY tools/lab/mc3_labs.py --src $AR:kkt_volume --dst kkt_r12bk_isovol --out $O/iso_vol2 > $O/iso_vol2.log 2>&1
  cp $KKT_LAB_TMP/mc1lab_8071.log $O/iso_vol2_server.log
  mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; rm -rf $SD; mark iso_vol2 "$(tail -1 $O/iso_vol2.log | cut -c1-200)"; }
