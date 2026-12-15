#!/bin/bash
# R12a heavy gate (phaseR12a Q-1560..1564) on /root/r12awt vs R11 = /root/r11wt (314ddcb). Resumable: steps.txt.
# Every lab on its own fresh copy; each pocket's own tools, pointed at r12a (and R11 where a before side is needed).
O=/root/r12a/gate; mkdir -p $O; K=/root/ka/tools; G=$K/r12a; mkdir -p $G
T=/root/r12awt; R11=/root/r11wt; PY=/root/.venv/bin/python
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $O/steps.txt; }
restore() { git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null; }
echo "RUN on $(git -C $T rev-parse --short HEAD) $(date -u +%T)" >> $O/steps.txt
cd $T/backend

step docs || { (set -a; . /app/backend/.env; set +a; export MONGO_URL=mongodb://127.0.0.1:9 DB_NAME=r12_nodb; $PY -m tools.owner_app_docs --check > $O/docs.txt 2>&1)
  for X in $R11 $T; do (cd $X/backend && grep -rloE "os\.environ\[" --include=*.py . | grep -v "^./tests\|^./tools" | xargs grep -hoE "os\.environ\[\"[A-Z0-9_]+\"\]" | sort -u) > $O/env_$(basename $X).txt; done
  mark docs "$(tail -1 $O/docs.txt) | env R11 $(wc -l < $O/env_r11wt.txt) r12a $(wc -l < $O/env_r12awt.txt) new: $(comm -13 $O/env_r11wt.txt $O/env_r12awt.txt | tr '\n' ' ')"; }

step suite || { rm -rf $O/suite; mkdir -p $O/suite; bash $K/full_template.sh $T $O/suite > /dev/null 2>&1; restore
  mark suite "$(cat $O/suite/sa/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|')"; }

step fin || { (export KKT_TREE=$T; bash tools/fin_golden.sh snapshot > $O/fin_snap.log 2>&1; bash tools/fin_golden.sh record 314ddcb > $O/fin_record.log 2>&1; bash tools/fin_golden.sh compare > $O/fin.log 2>&1)
  mark fin "$(tail -1 $O/fin_record.log | cut -c1-120) | $(tail -1 $O/fin.log)"; }

step wpf || { bash $K/wpf_lab.sh up $T 8081 > $O/wpf_up.log 2>&1
  (set -a; . /app/backend/.env; set +a; MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_wpf_lab timeout 2400 $PY tools/tieout.py --base http://127.0.0.1:8081 --out $O/tieout.md > $O/tieout.log 2>&1; echo "EXIT $?" >> $O/tieout.log)
  mongosh --port 27141 --quiet --eval 'db.getSiblingDB("kkt_wpf_lab").scope_modes.updateMany({}, {$set: {mode: "observe", pinned: true}})' > $O/observe.txt 2>&1
  bash $K/wpf_lab.sh srv $T 8081 >> $O/wpf_up.log 2>&1
  bash $K/wpf/iso.sh r12a_obs $T 8081; cp /root/wpf/iso_r12a_obs.log $O/ 2>/dev/null; cp -r /root/wpf/iso_r12a_obs $O/ 2>/dev/null
  bash $K/wpf_lab.sh down > /dev/null 2>&1
  mark wpf "tieout: $(grep -E 'laws|ok|FAIL' $O/tieout.log | tail -1 | cut -c1-100) $(tail -1 $O/tieout.log) | observe $(cat $O/observe.txt | tr -d '\n' | cut -c1-80) | iso: $(grep -E 'PASS|FAIL|leak' $O/iso_r12a_obs.log | tail -2 | tr '\n' ' ' | cut -c1-200)"; }

step wps || { bash $K/wpf_lab.sh up $T 8081 > $O/wps_up.log 2>&1
  (set -a; . /app/backend/.env; set +a; MONGO_URL=mongodb://127.0.0.1:27141 timeout 2400 $PY tools/lab/wps_probe.py --base http://127.0.0.1:8081 --db kkt_wpf_lab --routes $T/memory/qa/phaseWPS/evidence/routes.json --out $O/wps_probe.json > $O/wps.log 2>&1; echo "EXIT $?" >> $O/wps.log)
  bash $K/wpf_lab.sh down > /dev/null 2>&1; mark wps "$(tail -2 $O/wps.log | tr '\n' ' ' | cut -c1-200)"; }

step pay1 || { sed -e "s#/root/pay1wt#$T#g; s#/root/bka5awt#$T#g" $K/pay1_run.sh > $G/pay1_run.sh; bash $G/pay1_run.sh $O/pay1 > $O/pay1_run.log 2>&1
  mark pay1 "$(for f in $O/pay1/*.txt; do echo "$(basename $f): $(grep -h '^{' $f | tail -1 | grep -oE '"PASS[a-z_0-9]*": (true|false)' | tr '\n' ' ')"; done | tr '\n' ' ' | cut -c1-400)"; }

step wpf2a || { sed -e "s#\${LABT:-/root/wpf2awt}#$T#; s#BEFORE=/root/imp1wt; AFTER=/root/wpf2awt#BEFORE=$T; AFTER=$T#" $K/wpf2a_run.sh > $G/wpf2a_run.sh
  bash $G/wpf2a_run.sh $O/wpf2a full > $O/wpf2a_run.log 2>&1
  mark wpf2a "$(for f in scope probe_after twins; do echo "$f: $(grep -h '^{' $O/wpf2a/$f.txt 2>/dev/null | tail -1 | cut -c1-160)"; done | tr '\n' ' ')"; }

step bw1 || { sed -e "s#/root/abA 8072#$R11 8072#; s#/root/bw1rwt 8073#$T 8073#" $K/bw1r/ab_up.sh > $G/ab_up.sh
  sed -e "s#/root/ka/tools/bw1r/ab_up.sh#$G/ab_up.sh#; s#O=/root/wpf/bw1r#O=$O/bw1#; s#/root/bw1rwt#$T#g" $K/bw1r/ab_run.sh > $G/ab_run.sh
  bash $G/ab_run.sh > /dev/null 2>&1
  mark bw1 "$(python3 -c "import json;d=json.load(open('$O/bw1/web_ab.json'));print({k:d[k] for k in ('exports','both_refused','differences','name_differences','status_differences','history_row_differences','PASS') if k in d}, d.get('diagnosis'))" 2>&1 | tail -1 | cut -c1-300) busy $(tail -2 $O/bw1/busy.log | head -1 | cut -c1-120)"; }

step pdf1 || { sed -e "s#srv /root/bw1rwt 8067#srv $R11 8067#; s#srv /root/pdf1wt 8068#srv $T 8068#; s#cd /root/pdf1wt/backend#cd $T/backend#; s#/root/pdf1wt/backend/tools/lab:/root/pdf1wt/backend#$T/backend/tools/lab:$T/backend#" $K/pdf1/pdf1_run.sh > $G/pdf1_run.sh
  bash $G/pdf1_run.sh $O/pdf1 "same crash" > /dev/null 2>&1
  mark pdf1 "same $(grep -h '^{"jobs"' $O/pdf1/same.txt | cut -c1-60) | crash $(python3 -c "import json;print(json.load(open('$O/pdf1/crash.json'))['PASS'])" 2>&1 | tail -1)"; }

step oabk || { bash $K/bka3a_srv.sh copy > $O/oabk_up.log 2>&1; bash $K/bka3a_srv.sh srv server 8092 $T >> $O/oabk_up.log 2>&1
  (set -a; . /app/backend/.env; set +a; export MONGO_URL=mongodb://127.0.0.1:27141
   timeout 3000 $PY tools/lab/oabk_lab.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/oabk.json > $O/oabk.log 2>&1
   timeout 1200 $PY tools/lab/oabk_lab.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --lock --out $O/oabk_lock.json > $O/oabk_lock.log 2>&1)
  pkill -f "port 8092"; bash $K/bka3a_srv.sh down > /dev/null 2>&1
  mark oabk "$(grep -h '^{' $O/oabk.log | tail -1 | grep -oE '"PASS[a-z_0-9]*": (true|false)|"FAILED[^]]*]' | tr '\n' ' ' | cut -c1-200) | lock $(grep -h '^{' $O/oabk_lock.log | tail -1 | grep -oE '"PASS[a-z_0-9]*": (true|false)' | tr '\n' ' ')"; }

step twins || { sed -e "s#/root/bka3cwt#$T#g" $K/bka3c_run.sh > $G/bka3c_run.sh; sed -e "s#/root/bka5awt#$T#g" $K/bka5a_run.sh > $G/bka5a_run.sh
  sed -e "s#/root/bka3cwt#$T#g" $K/bka3c_fin.sh > $G/bka3c_fin.sh; sed -i "s#\$T/bka3c_fin.sh#$G/bka3c_fin.sh#" $G/bka3c_run.sh
  bash $G/bka3c_run.sh $O/bka3c twins > $O/bka3c_run.log 2>&1; bash $G/bka5a_run.sh $O/bka5a twins > $O/bka5a_run.log 2>&1
  mark twins "3c: $(cat $O/bka3c/twins.txt 2>/dev/null | cut -c1-160) | 5a: $(grep -h '^{' $O/bka5a/twins.txt 2>/dev/null | tail -1 | cut -c1-160)"; }

step lane1 || { sed -e "s#B=/root/lanebase; A=/root/lane1wt#B=$T; A=$T#" $K/lane1_run.sh > $G/lane1_run.sh; bash $G/lane1_run.sh $O/lane1 flips burst > $O/lane1_run.log 2>&1
  mark lane1 "flips $(grep -h '^{' $O/lane1/flips.txt | tail -1 | grep -oE '"PASS[a-z_0-9]*": (true|false)' | tr '\n' ' ') burst $(grep -h '^{' $O/lane1/burst.txt | tail -1 | grep -oE '"PASS[a-z_0-9]*": (true|false)' | tr '\n' ' ')"; }

step mx || { for i in 1 2 3; do rm -rf $O/mx$i; timeout 1500 bash $K/one_test.sh $T $O/mx$i tests/test_connection_matrix.py > /dev/null 2>&1; restore; echo "mx$i $(date -u +%T) $(cat $O/mx$i/shard_1.result.txt)" >> $O/mx.txt; done
  mark mx "$(tr '\n' ' ' < $O/mx.txt | cut -c1-300)"; }

step speed || { LD=/var/lib/kkt_lab/r12_sp; LURL=mongodb://127.0.0.1:27125; AR=/root/kkt_db_backups/kkt_volume.archive.gz
  for X in "$T 1" "$R11 1" "$T 2" "$R11 2" "$T 3"; do set -- $X
    mongosh --port 27125 --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 2; rm -rf $LD; mkdir -p $LD
    prlimit --nofile=1048576:1048576 mongod --port 27125 --dbpath $LD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $LD/mongod.log >/dev/null
    mongorestore --uri="$LURL" --gzip --archive=$AR --quiet --drop --nsFrom="kkt_volume.*" --nsTo="kkt_r12_sp.*"
    (set -a; . /app/backend/.env; set +a; env KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false bash /root/bk2_srv.sh $1 kkt_r12_sp 8054 $LURL > /dev/null)
    for i in $(seq 200); do grep -q "background tasks complete" $KKT_LAB_TMP/bk2_srv_8054.log && break; sleep 3; done
    N=$(basename $1)_$2
    (set -a; . /app/backend/.env; set +a; cd $1/backend && MONGO_URL=$LURL timeout 1500 $PY tools/lab/oadr_speed.py --base http://127.0.0.1:8054 --db kkt_r12_sp --out $O/q252_$N.json > $O/q252_$N.log 2>&1)
    pkill -f "port 8054"; sleep 2
    echo "$N $(python3 -c "import json;d=json.load(open('$O/q252_$N.json'));q=d.get('q252',d);print({k:q.get(k) for k in ('all_change_pct','load_calls') if k in q})" 2>&1 | tail -1)" >> $O/speed.txt
  done
  mongosh --port 27125 --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; rm -rf $LD
  mark speed "$(tr '\n' ' ' < $O/speed.txt | cut -c1-400)"; }
echo "R12A GATE DONE $(date -u +%T)" >> $O/steps.txt
