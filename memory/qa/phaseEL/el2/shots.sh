#!/bin/bash
# EL2 lab: private mongod 27122 with a kkt_oa2_src copy, el2 backend 8057, el2 build served on 8099 (one origin).
cd /root/el2wt/backend && set -a && . ./.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
O=/root/el2/shots; mkdir -p $O; D=/var/lib/kkt_lab/el2_shots; B=/var/lib/kkt_lab/el2_build
down() { pkill -f "mc4_scan_serve.py --build $B"; pkill -f "port 8057"; mongosh --port 27122 --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 2; rm -rf $D; }
down; mkdir -p $D
prlimit --nofile=1048576:1048576 mongod --port 27122 --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongodump --uri="$MONGO_URL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri=mongodb://127.0.0.1:27122 --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_el2_shots.*"
KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false bash /root/bk2_srv.sh /root/el2wt kkt_el2_shots 8057 mongodb://127.0.0.1:27122 > /dev/null
for i in $(seq 200); do grep -q "background tasks complete" /var/lib/kkt_lab/bk2_srv_8057.log && break; sleep 3; done
[ "$REBUILD" = 1 ] && rm -rf $B
[ -f $B/index.html ] || { (cd /root/el2wt/frontend && REACT_APP_BACKEND_URL= yarn build > $O/build.log 2>&1 && rm -rf $B && cp -r build $B && rm -rf build); }
(python tools/lab/mc4_scan_serve.py --build $B --api http://127.0.0.1:8057 --port 8099 > $O/serve.log 2>&1 &); sleep 3
DEMO_PASSWORD=$(python -c "import sys;sys.path.insert(0,'tools');from _env import DEMO_PASSWORD;print(DEMO_PASSWORD)") timeout 600 /root/.venv/bin/python /root/el2/shots.py http://127.0.0.1:8099 $O > $O/shots.log 2>&1
echo "SHOTS rc=$?" >> $O/shots.log
DEMO_PASSWORD=$(python -c "import sys;sys.path.insert(0,'tools');from _env import DEMO_PASSWORD;print(DEMO_PASSWORD)") timeout 900 /root/.venv/bin/python /root/el2/pulse.py http://127.0.0.1:8099 http://127.0.0.1:8057 $O > $O/pulse.log 2>&1
echo "PULSE rc=$?" >> $O/pulse.log
down
