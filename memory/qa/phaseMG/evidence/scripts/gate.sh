#!/bin/bash
# MG after-merge gate: gate.sh X FE(0|1) "own test files" -> /root/mg/gate_X.txt. Run AFTER the merge commit exists (snap X_pre taken before the merge).
X=$1; FE=$2; OWN=$3
. /root/mg/mg.sh
G=$M/gate_$X.txt; : > $G
H=$(git -C /app rev-parse --short HEAD); PRE=pre-merge-$X
{ echo "merge $X = $H (parent pre-merge-$X $(git -C /app rev-parse --short $PRE^{commit}))"
  echo "deps diff (requirements.txt, package.json, yarn.lock):"; git -C /app diff --stat $PRE HEAD -- backend/requirements.txt frontend/package.json frontend/yarn.lock; git -C /app diff $PRE HEAD -- backend/requirements.txt | grep -E "^[+-][^+-]"
  echo "frontend files changed: $(git -C /app diff --name-only $PRE HEAD -- frontend | wc -l)"; } >> $G
restart_be >> $G 2>&1; [ "$FE" = 1 ] && restart_fe >> $G 2>&1
wait_boot $H >> $G; echo "openapi $(openapi)" >> $G
[ "$FE" = 1 ] && for i in $(seq 90); do curl -sf -o /dev/null localhost:3000/ && break; sleep 5; done
sleep 30; snap ${X}_post >> $G
echo "== DB diff pre -> post (control: a plain restart writes speed_samples +1; job_runs grows ~9/min)" >> $G
python3 $M/snapdiff.py $M/snaps/${X}_pre.json $M/snaps/${X}_post.json >> $G
echo "== served build" >> $G; (cd /app && KKT_LAB_TMP=/var/lib/kkt_lab bash backend/tools/served_build_check.sh) >> $G 2>&1; echo "served rc=$?" >> $G
echo "health after: $(health | cut -c1-160)" >> $G
wt_sync >> $G
for m in sa rs; do RUN=own_${X}_$m TREE=/var/lib/kkt_lab/mg_wt FILES="$OWN tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py" $M/runf.sh $m; echo "own $m: $(grep -E 'passed|failed' $M/own_${X}_$m/result.txt | tail -1) $(tail -1 $M/own_${X}_$m/result.txt)" >> $G; done
$M/iso.sh $X /var/lib/kkt_lab/mg_wt > /dev/null 2>&1; echo "isolation: $(grep -E '5xx|leak|PASS|FAIL' $M/iso_$X/proof.log | tail -3 | tr '\n' ' ') $(tail -1 $M/iso_$X/proof.log)" >> $G
echo "wt status: $(git -C /var/lib/kkt_lab/mg_wt status --short | wc -l); /app status: $(git -C /app status --short | wc -l)" >> $G
echo "GATE DONE $(date -u +%T)" >> $G
