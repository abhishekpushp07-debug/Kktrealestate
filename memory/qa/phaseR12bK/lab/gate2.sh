#!/bin/bash
# R12b-K items 5-11 on 12.2.2 (+ 12.0.2 where a before-side is needed). Resumable: steps.txt. Run ALONE (never next to
# the suites or another lab). Usage: gate2.sh
O=/root/r12bk/g2; mkdir -p $O; . /root/r12bk/lib.sh; cd $T22/backend
L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L; AR=/root/kkt_db_backups/kkt_volume.archive.gz; PA=$KKT_LAB_TMP/r12bk_prev.archive; PIN=582913
echo "RUN $(git -C $T22 rev-parse --short HEAD) $(date -u +%T)" >> $O/steps.txt
fresh() { mup; [ -f $PA ] || snap $PA; rest $PA $1; }
# 1 (forensic add-on): the same upgrade path on OLDER data (preview snapshot 2026-11-24, before the TRF1R/CNT1 repairs)
OA=/root/kkt_db_backups/test_database-20261124T190000Z.archive.gz; DBO=kkt_golden_old; G1=/root/r12bk/g1
step o_copy || { mup; mongorestore --uri=$M --gzip --archive=$OA --quiet --drop --nsFrom="test_database.*" --nsTo="$DBO.*" && migs $DBO > $G1/o0_migs.json && mark o_copy; }
for s in "o02 $T02" "o21 $T21" "o22a $T22" "o22b $T22 BUILD_SHA=r12bkwm"; do set -- $s
  step $1 || { mup; O=$G1 srv $2 $DBO $L/$1.log $3; (O=$G1; facts $1 $DBO $L/$1.log); cp $L/$1.log $G1/$1.log; stop
    (cd $T22/backend && MONGO_URL=$M DB_NAME=$DBO $PY -m tools.lab.trf1_mismatch_count > $G1/$1_trf1.txt 2>&1; MONGO_URL=$M $PY tools/lab/cnt1_count.py --db $DBO --out $G1/$1_cnt1.json > /dev/null 2>&1)
    mark $1 "$(tail -1 $G1/facts.txt)"; }
done
drop $DBO
# 3 (laws add-on): the tie-out laws, each code's own r1_tieout (in-process), on the FIN copy after that code's start-up
for s in "l02 $T02" "l21 $T21" "l22 $T22"; do set -- $s; D=kkt_fingold_$1
  step $1 || { mup; rest $KKT_LAB_TMP/r12bk_fin.archive $D; srv $2 $D $L/$1.log; stop
    (cd $2/backend && MONGO_URL=$M R1_BASE=http://r1.lab timeout 1200 $PY -m tools.r1_tieout --db $D > /root/r12bk/g1/$1_laws.txt 2>&1; echo "EXIT $?" >> /root/r12bk/g1/$1_laws.txt)
    drop $D; mark $1 "$(grep -h '^{' /root/r12bk/g1/$1_laws.txt | tail -1 | cut -c1-200)"; }
done
# 5 isolation: preview copy (KKT / TS7101 / TS7202 + a TS7101 staff) and the volume copy
step iso_preview || { fresh kkt_r12bk_iso; PORT=8054 srv $T22 kkt_r12bk_iso $L/iso.log
  MONGO_URL=$M DB_NAME=kkt_r12bk_iso timeout 3000 $PY tools/isolation_proof.py --base http://127.0.0.1:8054 --db kkt_r12bk_iso --a TS7101:9876571001:$PIN \
    --b TS7202:9876572002:$PIN --staff TS7101:9710100001:605918 --out $O/iso_preview > $O/iso_preview.log 2>&1; PORT=8054 stop; drop kkt_r12bk_iso
  mark iso_preview "$(tail -1 $O/iso_preview.log | cut -c1-200)"; }
step iso_vol || { mup; MONGO_URL=$M timeout 3000 $PY tools/lab/mc3_labs.py --src $AR:kkt_volume --dst kkt_r12bk_isovol --out $O/iso_vol > $O/iso_vol.log 2>&1
  drop kkt_r12bk_isovol; mark iso_vol "$(tail -1 $O/iso_vol.log | cut -c1-200)"; }
# 6 P5: owner app (oa3a_lab) + website leak labs A4/A5/A6, on a preview copy served by 12.2.2
step p5_app || { fresh kkt_r12bk_p5a; PORT=8054 srv $T22 kkt_r12bk_p5a $L/p5a.log
  MONGO_URL=$M timeout 3000 $PY tools/lab/oa3a_lab.py --base http://127.0.0.1:8054 --db kkt_r12bk_p5a --out $O/p5_app.json > $O/p5_app.log 2>&1
  PORT=8054 stop; drop kkt_r12bk_p5a; mark p5_app "$(tail -1 $O/p5_app.log | cut -c1-200)"; }
step p5_web || { fresh kkt_p5web_lab; PORT=8054 srv $T22 kkt_p5web_lab $L/p5w.log
  export DEMO_PASSWORD=$($PY -c "import sys; sys.path.insert(0, 'tools'); from _env import DEMO_PASSWORD; print(DEMO_PASSWORD)")
  MONGO_URL=$M DB_NAME=kkt_p5web_lab timeout 900 $PY tools/lab/a4_leak.py > $O/p5_web_a4.log 2>&1; echo "EXIT $?" >> $O/p5_web_a4.log
  for a in a5 a6; do MONGO_URL=$M DB_NAME=kkt_p5web_lab timeout 900 $PY tools/lab/${a}_leak.py http://127.0.0.1:8054 > $O/p5_web_$a.log 2>&1; echo "EXIT $?" >> $O/p5_web_$a.log; done
  PORT=8054 stop; drop kkt_p5web_lab; mark p5_web "$(for a in a4 a5 a6; do echo -n "$a: $(tail -2 $O/p5_web_$a.log | tr '\n' ' ' | cut -c1-90) "; done)"; }
# 11 Emergency Lock lab with writes: 12.2.2 on 8054 + 8055 (same DB), 12.0.2 on 8056 (wrong-PIN before-side)
step el || { fresh kkt_el1_lab; rest $PA kkt_el1_r9; PORT=8054 srv $T22 kkt_el1_lab $L/el_8054.log; PORT=8055 srv $T22 kkt_el1_lab $L/el_8055.log; PORT=8056 srv $T02 kkt_el1_r9 $L/el_8056.log
  MONGO_URL=$M EL_LOGS=$L/el_8054.log,$L/el_8055.log timeout 2400 $PY -m tools.lab.el1_lab --base http://127.0.0.1:8054 --base2 http://127.0.0.1:8055 \
    --r9 http://127.0.0.1:8056 --db kkt_el1_lab --out $O/el1_lab.json --n 200 > $O/el1_lab.log 2>&1
  for p in 8054 8055 8056; do PORT=$p stop; done; drop kkt_el1_lab; drop kkt_el1_r9; mark el "$(tail -1 $O/el1_lab.log | cut -c1-200)"; }
# 9 boot: optional keys missing; KKT_EXPECT_TRANSACTIONS=1 on a standalone mongod (must not be ready) and on the replica set (ready); no MONGO_URL (must fail)
step boot || { fresh kkt_r12bk_boot; (cd $T22/backend && grep -rlE 'os\.environ\["' --include=*.py . | grep -v '^./tests\|^./tools\|^./e1_tests' | xargs grep -hoE 'os\.environ\["[A-Z0-9_]+"\]' | grep -oE '[A-Z0-9_]{3,}' | sort -u) > $O/boot_required.txt
  OPT=$(grep -oE '^[A-Z][A-Z0-9_]*' /app/backend/.env | grep -vxF -f $O/boot_required.txt | grep -vx 'MONGO_URL\|DB_NAME' | sed 's/$/=/' | tr '\n' ' '); echo "blanked: $(echo $OPT | tr -d '=')" > $O/boot.txt
  PORT=8054 srv $T22 kkt_r12bk_boot $L/boot_opt.log $OPT KKT_EXPECT_TRANSACTIONS=1
  for p in /api/health /api/ready /api/owner-app/v1/health /api/openapi.json; do echo "optional-keys-off+expect-tx(RS) $p $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8054$p)" >> $O/boot.txt; done
  curl -s http://127.0.0.1:8054/api/ready >> $O/boot.txt; echo >> $O/boot.txt; echo "tracebacks $(grep -c Traceback $L/boot_opt.log)" >> $O/boot.txt; PORT=8054 stop
  SD=$KKT_LAB_TMP/r12bk_sa_mongo; rm -rf $SD; mkdir -p $SD; mongod --port 27142 --dbpath $SD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $SD/mongod.log >/dev/null
  mongodump --uri=$M --db=kkt_r12bk_boot --archive --quiet | mongorestore --uri=mongodb://127.0.0.1:27142 --archive --quiet --drop
  (M=mongodb://127.0.0.1:27142; PORT=8054; srv $T22 kkt_r12bk_boot $L/boot_sa.log KKT_EXPECT_TRANSACTIONS=1
   for p in /api/health /api/ready; do echo "expect-tx(standalone) $p $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8054$p)" >> $O/boot.txt; done
   curl -s http://127.0.0.1:8054/api/ready >> $O/boot.txt; echo >> $O/boot.txt; stop)
  mongosh --port 27142 --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; rm -rf $SD
  (cd $T22/backend && env -u MONGO_URL timeout 60 $PY -c "import server" > $L/boot_nomongo.log 2>&1; echo "no-MONGO_URL import rc=$? $(grep -oE "KeyError: '[A-Z_]+'|[A-Za-z]+Error: .{0,80}" $L/boot_nomongo.log | tail -1)" >> $O/boot.txt)
  drop kkt_r12bk_boot; mark boot "$(grep -c '' $O/boot.txt) lines"; }
# 7 speed: 12.0.2 vs 12.2.2 x3 + control 12.0.2 vs 12.0.2 (r3_speed_ab, volume copies, interleaved), + 12.2.1 as a 4th arm x1
for n in sp1 sp2 sp3 spc sp21; do step $n || { mup; C=$T22/backend; [ $n = spc ] && C=$T02/backend; [ $n = sp21 ] && C=$T21/backend
  MONGO_URL=$M timeout 1800 $PY tools/lab/r3_speed_ab.py --r1 $T02/backend --cur $C --rounds 24 --out $O/$n.json > $O/$n.log 2>&1
  for d in $(mongosh --port $MP --quiet --eval 'db.getMongo().getDBNames().filter(n=>n.startsWith("kkt_r3")).join(" ")'); do drop $d; done
  mark $n "$(tail -1 $O/$n.log | cut -c1-240)"; }; done
# 8 KKT-scale load (S9 load lab on a preview copy, 1 worker, 12.2.2)
step load || { mup; [ -f $PA ] || snap $PA; gzip -c $PA > $KKT_LAB_TMP/r12bk_prev.archive.gz
  MONGO_URL=$M timeout 3600 $PY tools/lab/load_lab.py --archive $KKT_LAB_TMP/r12bk_prev.archive.gz --src $PREVIEW_DB --workers 1 --out $O/load.md > $O/load.log 2>&1; echo "EXIT $?" >> $O/load.log
  mark load "$(tail -3 $O/load.log | tr '\n' ' ' | cut -c1-240)"; }
mdown; echo "GATE2 DONE $(date -u +%T)" >> $O/steps.txt
