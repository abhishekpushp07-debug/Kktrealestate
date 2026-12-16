#!/bin/bash
cd /app/backend; set -a && . ./.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
export KKT_STORAGE_URL=$(python -c "from tools import fake_storage; print(fake_storage.ensure())") KKT_STORAGE_GUARD=1
O=/app/memory/qa/phaseR0
DB_NAME=kkt_r0_drill KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false ACCESS_TOKEN_MINUTES=120 python -m uvicorn server:app --host 127.0.0.1 --port 8071 --log-level warning > $O/lt_backend.log 2>&1 &
for i in $(seq 1 60); do curl -sf -o /dev/null http://127.0.0.1:8071/api/health && break; sleep 1; done
LT_BASE_URL=http://127.0.0.1:8071 LT_EMAIL=admin@kkt.in LT_PASSWORD=$DEMO_PASSWORD timeout 900 python tools/loadtest_journeys.py --stages 10,10,10,30 --stage-min 1 > $O/lt.log 2>&1; echo "EXIT $?" >> $O/lt.log
pkill -f "port 8071"
