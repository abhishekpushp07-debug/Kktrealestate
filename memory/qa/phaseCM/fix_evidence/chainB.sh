#!/bin/bash
# CM fix Q-285: full suites 4 shards x 1 worker sa + rs on cm; isolation proof on cm (private mongod); live-like boot kkt_r5_src
cd /root/cm/fix
[ -f full_sa/done.txt ] || /root/tf/shards.sh /root/cmwt sa /root/cm/fix/full_sa
[ -f full_rs/done.txt ] || /root/tf/shards.sh /root/cmwt rs /root/cm/fix/full_rs
git -C /root/cmwt checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
# isolation proof on a private mongod with a fresh kkt_oa2_src copy
if [ ! -f iso/done ]; then
  mkdir -p iso; P=27075; D=/var/lib/kkt_lab/cm_iso; rm -rf $D; mkdir -p $D
  cd /app/backend; set -a && . ./.env && set +a; SRCURL=$MONGO_URL; cd /root/cm/fix
  mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  URL="mongodb://127.0.0.1:$P"
  mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_cm_iso.*"
  bash /root/bk2_srv.sh /root/cmwt kkt_cm_iso 8035 "$URL" > iso/srv.txt
  (cd /root/cmwt/backend && MONGO_URL="$URL" DB_NAME=kkt_cm_iso timeout 3600 /root/.venv/bin/python tools/isolation_proof.py --base http://127.0.0.1:8035 --db kkt_cm_iso \
    --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out /root/cm/fix/iso/proof > /root/cm/fix/iso/proof.log 2>&1; echo "EXIT $?" >> /root/cm/fix/iso/proof.log)
  cp /var/lib/kkt_lab/bk2_srv_8035.log iso/server.log 2>/dev/null; pkill -f "port 8035"; sleep 2
  mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; touch iso/done
fi
# live-like boot: bk2_boot.py (from oa2, temporarily untracked in the cm tree), base = main (/app), private mongod
if [ ! -f boot/done ]; then
  mkdir -p boot; P=27076; D=/var/lib/kkt_lab/cm_boot; rm -rf $D; mkdir -p $D
  cd /app/backend; set -a && . ./.env && set +a; SRCURL=$MONGO_URL; cd /root/cm/fix
  mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  URL="mongodb://127.0.0.1:$P"
  mongodump --uri="$SRCURL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop
  cp /root/oa2wt/backend/tools/lab/bk2_boot.py /root/cmwt/backend/tools/lab/bk2_boot.py
  (cd /root/cmwt/backend && MONGO_URL="$URL" DB_NAME=kkt_bk2_boot timeout 3600 /root/.venv/bin/python tools/lab/bk2_boot.py --src kkt_r5_src --base-tree /app --out /root/cm/fix/boot/boot.json > /root/cm/fix/boot/boot.log 2>&1; echo "EXIT $?" >> /root/cm/fix/boot/boot.log)
  rm -f /root/cmwt/backend/tools/lab/bk2_boot.py
  mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; touch boot/done
fi
# JRN-734 trial merge (oa2 + cm, throwaway worktree /root/cm/fix/mergewt): CM + BK2/OA1/OA2 own tests, sa and rs
cd /root/cm
for m in sa rs; do
  [ -f fix/merge_$m/done ] || RUN=merge_$m TREE=/root/cm/fix/mergewt FILES="tests/test_cm_read_model_owner.py tests/test_phase5s_s4_flush_lease.py tests/test_bk2_numbers.py tests/test_oa0_docs.py tests/test_oa1_owner_app.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py" ./runf.sh $m -rA
done
cd /root/cm/fix
git -C /root/cmwt status --short > status_after.txt
echo done > chainB.done
