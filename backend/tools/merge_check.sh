#!/bin/bash
# After each merge into /app main: restart preview, health shows HEAD, SERVED == FRESH, isolation proof on a scratch copy.
# Repo copy (R12a-r1). /root/merge_check.sh just execs this file.
# usage: merge_check.sh NAME   (writes /root/merge/NAME/*)
N=$1; O=/root/merge/$N; mkdir -p $O
cd /app/backend && set -a && . ./.env && set +a
HEAD=$(git -C /app rev-parse --short HEAD)
sudo supervisorctl restart backend frontend > $O/restart.txt 2>&1
for i in $(seq 1 120); do curl -sf localhost:8001/api/health > $O/health.json 2>/dev/null && break; sleep 5; done
for i in $(seq 1 120); do [ "$(curl -s -o /dev/null -w '%{http_code}' localhost:3000/)" = "200" ] && break; sleep 5; done
python3 -c "import json;d=json.load(open('$O/health.json'));print('health', d['status'], 'db', d['db'], 'build', d.get('build'), 'HEAD $HEAD', 'MATCH' if d.get('build')=='$HEAD' else 'MISMATCH')" | tee $O/summary.txt
curl -s -o /dev/null -w "openapi %{http_code}\n" localhost:8001/api/openapi.json | tee -a $O/summary.txt
# R12a-r1: the frontend must be rebuilt and match HEAD on every gated fast-forward, not only the backend
bash tools/served_build_check.sh > $O/served_build.txt 2>&1; FE=$?
tail -2 $O/served_build.txt | tee -a $O/summary.txt
PUB=$(grep '^REACT_APP_BACKEND_URL=' /app/frontend/.env | cut -d= -f2)
echo "public main.js $(curl -s -m 20 $PUB/ | grep -o 'static/js/main\.[a-f0-9]*\.js') · :3000 main.js $(curl -s localhost:3000/ | grep -o 'static/js/main\.[a-f0-9]*\.js')" | tee -a $O/summary.txt
# Expo preview (not under supervisor): restart it if it is down after the preview restart
e=$(curl -s -o /dev/null -m 10 -w "%{http_code}" localhost:3001)
if [ "$e" != "200" ]; then (cd /app/mobile && (nohup /etc/supervisor/emergent-env-exec yarn expo start --port 3001 > /tmp/mobile.log 2>&1 &))
  for i in $(seq 40); do sleep 3; e=$(curl -s -o /dev/null -m 10 -w "%{http_code}" localhost:3001); [ "$e" = "200" ] && break; done; echo "expo restarted" | tee -a $O/summary.txt; fi
echo "Expo preview $e" | tee -a $O/summary.txt
# dotslash (React Native DevTools, ~400 MB) comes back with every `expo start`: delete it once Expo is 200 and no process holds it
if [ "$e" = 200 ] && [ -d /root/.cache/dotslash ]; then
  held=0; for p in /proc/[0-9]*; do ls -l $p/fd 2>/dev/null | grep -q /root/.cache/dotslash && held=1 && break; done
  [ $held = 0 ] && rm -rf /root/.cache/dotslash && echo "dotslash cache removed" | tee -a $O/summary.txt
fi
P=kkt_merge_proof
[ "$P" = "$DB_NAME" ] && { echo "refused"; exit 2; }
mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$P.*"
bash /root/bk_srv.sh /app $P 8035 > /dev/null
DB_NAME=$P timeout 3600 /root/.venv/bin/python tools/isolation_proof.py --base http://127.0.0.1:8035 --db $P \
  --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
pkill -f "port 8035"
grep -E "GET routes|Leaks|5xx" $O/proof.md | cut -c1-200 | tee -a $O/summary.txt
mongosh --quiet "$MONGO_URL/$P" --eval 'db.dropDatabase().ok' > /dev/null
[ $FE -eq 0 ] && echo "FRONTEND == HEAD" | tee -a $O/summary.txt || { echo "FRONTEND STALE: do not report the release done" | tee -a $O/summary.txt; exit 1; }
