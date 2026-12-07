# usage: oa2_srv.sh TREE DB PORT [MONGO_URL]   (W=2 for two worker processes; otherwise bk2_srv.sh)
cd $1/backend && set -a && . /app/backend/.env && set +a
[ -n "$4" ] && export MONGO_URL="$4"
pkill -f "port $3" ; sleep 1
DB_NAME=$2 KKT_PREVIEW_DB=$2 MONGO_MAX_POOL=20 API_MAX_INFLIGHT=${INFLIGHT:-256} LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $3 --workers ${W:-1} > /var/lib/kkt_lab/bk2_srv_$3.log 2>&1 &
for i in $(seq 90); do curl -sf localhost:$3/api/health > /dev/null && break; sleep 2; done; echo up $3
