#!/bin/bash
# P5 probe: effects/test_events.py + test_a3_inv.py + probe, on tree $1 (name $2); DB kept for origin search
N=$2; T=$1; O=/root/a2x/p5; mkdir -p $O
cp $O/test_zz_p5_probe.py $T/backend/tests/
cd $T/backend; set -a && . /app/backend/.env && set +a; PREVIEW_URL=$MONGO_URL
P=27052; D=/var/lib/kkt_lab/p5_$N; rm -rf $D; mkdir -p $D
prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log >/dev/null
URL="mongodb://127.0.0.1:$P"
mongodump --uri="$PREVIEW_URL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_tf_src.*"
pkill -f "port 8091"; sleep 2
env MONGO_URL="$URL" DB_NAME=kkt_tf_src KKT_PREVIEW_DB=kkt_tf_src KKT_TEST_DB=kkt_tf_test KKT_TEST_PORT=8091 PYTHONDONTWRITEBYTECODE=1 P5_PROBE_OUT=$O/probe_$N.json \
  timeout 1800 /root/.venv/bin/python -m pytest tests/effects/test_events.py tests/test_a3_inv.py tests/test_zz_p5_probe.py -n 1 -p no:cacheprovider -q --tb=short -rfE > $O/run_$N.log 2>&1
echo "EXIT $?" >> $O/run_$N.log
rm -f $T/backend/tests/test_zz_p5_probe.py; git -C $T status --short > $O/git_status_$N.txt
pkill -f "port 8091"; pkill -f sitepe_standin
echo "P5 $N DONE $(date -u +%T)" >> $O/done.txt
