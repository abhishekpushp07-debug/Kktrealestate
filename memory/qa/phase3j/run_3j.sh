#!/bin/bash
# Phase 3J close-out, strictly one heavy run at a time, resumable (state: run_3j.state). Order set by root:
# dataset rebuild (rebuild_datasets.sh) → old-model check → tie-outs on preview / medium / volume → suites rs + sa → speed.
# Usage: setsid nohup bash /app/memory/qa/phase3j/run_3j.sh > /dev/null 2>&1 < /dev/null &
cd /app/backend
O=/app/memory/qa/phase3j; S=$O/run_3j.state; L=$O/run_3j.log; Q=/app/memory/qa/phase3i
touch $S
log() { echo "$(date -u +%FT%T) $* · df=$(df --output=avail -h /app | tail -1 | tr -d ' ') · $(git -C /app rev-parse --short HEAD)" >> $L; }
step() { grep -qx "DONE $1" $S && return 1; log "start $1"; pkill -f "port 8002"; sleep 2; return 0; }
mark() { echo "DONE $1" >> $S; log "done $1"; }
set -a; . ./.env; set +a

while [ "$(cat $O/rebuild.state 2>/dev/null)" != "done" ]; do sleep 30; done
if step oldmodel; then
  for d in kkt_volume kkt_medium; do bash $O/oldmodel_equiv.sh $d; cp $O/oldmodel_equiv.log $O/oldmodel_equiv_$d.log; done
  mark oldmodel
fi
if step gates_preview; then
  : > $O/gates.log
  python tools/tieout.py --base http://localhost:8001 --out $O/tieout_preview.md > $O/tieout_preview.log 2>&1; echo "preview tieout exit $?" >> $O/gates.log
  python tools/tieout_reports.py --base http://localhost:8001 > $O/tieout_reports_preview.log 2>&1; echo "preview tieout_reports exit $?" >> $O/gates.log
  python tools/asof_replay.py --base http://localhost:8001 --out $O/asof_replay_preview.md > /dev/null 2>&1; echo "preview asof_replay exit $?" >> $O/gates.log
  python tools/exports_3h.py --base http://localhost:8001 --out $O/exports_preview.md > /dev/null 2>&1; echo "preview exports exit $?" >> $O/gates.log
  mark gates_preview
fi
for DB in kkt_medium kkt_volume; do
  if step gates_$DB; then
    DB_NAME=$DB LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false \
      nohup python -m uvicorn server:app --host 127.0.0.1 --port 8002 --log-level warning > /tmp/g3j_$DB.log 2>&1 &
    P=$!
    for i in $(seq 1 180); do curl -s localhost:8002/api/health | grep -q '"done":true' && break; sleep 1; done
    export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
    DB_NAME=$DB python tools/tieout.py --base http://localhost:8002 --out $O/tieout_$DB.md > $O/tieout_$DB.log 2>&1; echo "$DB tieout exit $?" >> $O/gates.log
    DB_NAME=$DB python tools/tieout_reports.py --base http://localhost:8002 > $O/tieout_reports_$DB.log 2>&1; echo "$DB tieout_reports exit $?" >> $O/gates.log
    DB_NAME=$DB python tools/asof_replay.py --base http://localhost:8002 --out $O/asof_replay_$DB.md > /dev/null 2>&1; echo "$DB asof_replay exit $?" >> $O/gates.log
    DB_NAME=$DB python tools/exports_3h.py --base http://localhost:8002 --out $O/exports_$DB.md > /dev/null 2>&1; echo "$DB exports exit $?" >> $O/gates.log
    DB_NAME=$DB python tools/connection_matrix.py --base http://localhost:8002 --email admin@kkt.in --password "$DEMO_PASSWORD" --out $O/connection_matrix_$DB.md > $O/connection_matrix_$DB.log 2>&1; echo "$DB connection_matrix exit $?" >> $O/gates.log
    kill $P; sleep 3
    mark gates_$DB
  fi
done
log "gates: $(tr '\n' ' ' < $O/gates.log)"
if step suites; then
  PREV_TREE="" bash $Q/run_chunks2.sh rs
  PREV_TREE="" bash $Q/run_chunks2.sh sa
  bash $Q/collect_rs.sh
  mark suites
fi
if step budget; then
  for n in 1 2 3; do python tools/perf_budget.py --source kkt_volume --runs 30 --workers 2 --cpus 0,1 --out $O/perf_budget_$n.md > $O/perf_budget_$n.log 2>&1; done
  mark budget
fi
if step reports_perf; then
  python tools/perf_reports_v3.py --source kkt_volume --workers 2 --cpus 0,1 --cold 10 --warm 30 --out $O/perf_reports.md > $O/perf_reports.log 2>&1
  mark reports_perf
fi
mongosh --quiet --eval 'db.getSiblingDB("kkt_perf_scratch").dropDatabase()' > /dev/null 2>&1
log "=== 3J RUN DONE"
