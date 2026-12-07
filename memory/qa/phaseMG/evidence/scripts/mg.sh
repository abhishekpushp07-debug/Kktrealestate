#!/bin/bash
# MG helpers: source it. snap NAME (read-only preview DB snapshot), restart_be, restart_fe, health_build, own TESTS (lab copy, worktree of main HEAD)
set -a; . /app/backend/.env; set +a
M=/root/mg
snap() { mongosh "$MONGO_URL/$DB_NAME" --quiet $M/snap.js > $M/snaps/$1.json; echo "snap $1 $(date -u +%T)"; }
health() { curl -s localhost:8001/api/health; }
wait_boot() {  # wait until the backend answers, reports build $1 and startup done
  for i in $(seq 150); do
    h=$(curl -s -m 5 localhost:8001/api/health)
    echo "$h" | python3 -c "import sys,json;d=json.load(sys.stdin);sys.exit(0 if d['build']=='$1' and d['startup']['done'] else 1)" 2>/dev/null && { echo "boot ok after ${i}x2s: $h" | cut -c1-200; return 0; }
    sleep 2
  done; echo "BOOT NOT OK: $h"; return 1
}
restart_be() { sudo supervisorctl restart backend; }
restart_fe() { sudo supervisorctl restart frontend; }
openapi() { curl -s -o /dev/null -w '%{http_code} %{size_download}B' localhost:8001/api/openapi.json; }
wt_sync() {  # detached lab worktree of main HEAD on overlay (tests never run in /app)
  W=/var/lib/kkt_lab/mg_wt
  [ -d $W ] || { git -C /app worktree add --detach --no-checkout $W main -q && git -C $W sparse-checkout set --no-cone '/*' '!/memory/qa/phase3r/'; }
  git -C $W checkout -q --detach $(git -C /app rev-parse HEAD) && cp /app/backend/.env $W/backend/.env && cp /app/frontend/.env $W/frontend/.env && ln -sfn /app/frontend/node_modules $W/frontend/node_modules && echo "wt $(git -C $W rev-parse --short HEAD)"
}
