#!/bin/bash
# KA chain 4 (after chain3): control = shard 1 of the full suite on phase-oa2-r1 (/root/oa2wt, preview python = uvicorn 0.25.0), sa and rs:
# are the test_mc1_company_lock order-dependent fails + the B023 static gate pre-existing?
while ! grep -q "CHAIN3 DONE" /root/ka/runs/steps.txt 2>/dev/null; do sleep 30; done
cd /root/ka
for m in sa rs; do
  [ -f ctl_oa2_shard1_$m/done ] || RUN=ctl_oa2_shard1_$m TREE=/root/oa2wt PY=/root/.venv/bin/python FILES="$(cat /root/ka/full_rs/shard_1.txt | tr '\n' ' ')" ./runf.sh $m
done
echo done > chain4.done
