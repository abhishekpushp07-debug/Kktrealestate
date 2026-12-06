#!/bin/bash
# oa2r1f phase 2 (after drops.sh): HTTP gate race, then suites sa + rs, then openapi + owner_app_docs --check. Resumable.
. /root/oa2r1f/lab.sh
until grep -q "DROPS DONE" $O/steps.txt 2>/dev/null; do sleep 10; done
mongo_up; vol_archive
cd /root/oa2wt/backend
step http_race || {
  fresh kkt_r1f_race; PYTHONPATH=/root/oa2r1f APP=gate_srv:app srv kkt_r1f_race 8062 1 > /dev/null
  MONGO_URL=$LURL PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local /root/.venv/bin/python /root/oa2r1f/http_race.py \
    http://127.0.0.1:8062 kkt_r1f_race $O/http_race.json > $O/http_race.log 2>&1
  pkill -f "port 8062"; sleep 2; cp $O/srv_8062.log $O/srv_http_race.log
  mongosh "$LURL/kkt_r1f_race" --quiet --eval 'db.dropDatabase()' > /dev/null
  mark http_race "$(tail -1 $O/http_race.log)"; }
step openapi || {
  fresh kkt_r1f_api; srv kkt_r1f_api 8063 1 > /dev/null
  curl -s -o $O/openapi.json -w "openapi %{http_code} %{size_download} B\n" localhost:8063/api/openapi.json > $O/openapi.txt
  pkill -f "port 8063"; mongosh "$LURL/kkt_r1f_api" --quiet --eval 'db.dropDatabase()' > /dev/null; rm -f $O/openapi.json
  /root/.venv/bin/python -m tools.owner_app_docs --check > $O/docs_check.txt 2>&1; echo "rc=$?" >> $O/docs_check.txt
  mark openapi "$(cat $O/openapi.txt) docs: $(tail -2 $O/docs_check.txt | tr '\n' ' ')"; }
for m in sa rs; do step suite_$m || { TAG=r1f bash /root/gr2/suites.sh $m; mark suite_$m "$(tail -3 /root/gr2/suite_${m}_r1f/result.txt | tr '\n' ' ')"; }; done
echo "PHASE2 DONE $(date -u +%T)" >> $O/steps.txt
