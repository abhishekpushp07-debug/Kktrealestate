#!/bin/bash
# R12b-K items 1 + 2 (copy only): the upgrade path 12.0.2 -> 12.2.x as live will see it, then the rollback check.
# A fresh RS copy of preview (live runs a replica set). The copy's migration rows for steps 12.0.2 does not know are removed
# first (live has never seen those steps). 12.0.2 starts to done; 12.2.x starts twice; then KKT_FORCE_STARTUP=1 re-runs every
# step (idempotence: fingerprint before/after); recount; then 12.0.2 starts again on the upgraded data (rollback) and the
# GET-route sweep (isolation_proof) runs against it. A restart mid-way: delete $O/steps.txt and run again (the copy is scratch).
O=/root/r12bk/up; mkdir -p $O; A=/app/backend; L=/var/lib/kkt_lab; OLD=$L/r1202; PY=/root/.venv/bin/python
SRV=/root/r12bk/srv.sh; M="mongosh --port 27141 --quiet kkt_bka3a_lab"
step() { echo "$1 $(date -u +%T) $2" >> $O/steps.txt; }
cd $A; set -a; . $A/.env; set +a
rm -rf $OLD; mkdir -p $OLD; git -C /app archive phase-release-12.0.2 backend | tar -x -C $OLD
RS=1 bash /root/cnt1lab/bka3a_srv.sh copy > $O/copy.log 2>&1 || exit 1
OLDSTEPS=$(sed -n '/^ONE_TIME_STEPS/,/}/p;/^DAILY_STEPS/,/}/p' $OLD/backend/server.py | grep -o '"[a-z0-9_]*"' | tr '\n' ',' | sed 's/,$//')
$M --eval "printjson(db.migrations.deleteMany({step: {\$nin: [$OLDSTEPS]}}).deletedCount)" > $O/removed_new_rows.txt
$M --eval 'db.migrations.find({},{_id:0}).sort({step:1}).toArray()' > $O/mig_before.txt
start() {  # tag tree [force]
  env ${3:+KKT_FORCE_STARTUP=1} bash $SRV $2 > $O/$1.up 2>&1; cp $L/bka3a_srv_8092.log $O/$1.log
  curl -s localhost:8092/api/health > $O/$1.health.json; $M --eval 'db.migrations.find({},{_id:0}).sort({step:1}).toArray()' > $O/$1.mig.txt
}
fp() { $PY /root/r12bk/r12bk_dbhash.py --uri mongodb://127.0.0.1:27141 --db kkt_bka3a_lab --out $O/fp_$1.json ${2:+--cmp $O/fp_$2.json}; }
stop() { pkill -f "uvicorn.*port 8092"; sleep 3; }
start old0 $OLD; stop; step old0; fp old0
start new1 /app; stop; step new1; fp new1 old0 > $O/cmp_new1.json
start new2 /app; stop; step new2; fp new2 new1 > $O/cmp_new2.json
start force3 /app force; stop; step force3; fp force3 new2 > $O/cmp_force3.json
env MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab LAB_DB=kkt_bka3a_lab PYTHONPATH=$A:$A/tools/lab $PY $A/tools/lab/cnt1_count.py --db kkt_bka3a_lab --out $O/count_after.json > /dev/null 2>&1
env MONGO_URL=mongodb://127.0.0.1:27141 LAB_DB=kkt_bka3a_lab PYTHONPATH=$A:$A/tools/lab $PY $A/tools/lab/trf1r_lab.py dry > $O/trf1r_after.txt 2>&1
step recount
# item 2: rollback on the upgraded data
start back4 $OLD
DB_NAME=kkt_bka3a_lab MONGO_URL=mongodb://127.0.0.1:27141 timeout 3000 $PY tools/isolation_proof.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab \
  --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/rollback_proof > $O/rollback_proof.log 2>&1
step rollback_sweep "$(grep -E 'GET routes|5xx' $O/rollback_proof.md | tr '\n' ' ' | cut -c1-200)"
stop; cp $L/bka3a_srv_8092.log $O/back4_after.log
step ALLDONE
