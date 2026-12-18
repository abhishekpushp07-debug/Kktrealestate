#!/bin/bash
# KA chain 2 (resumable; after chain1): full suites 4x1 sa + rs on ka with the ka venv (Q-268, JRN-698); then the trial merge
# (ka + cm, /var/lib/kkt_lab/ka_mergewt): CM + KA + BK2/OA1/OA2 own tests, sa and rs, ka venv.
while ! grep -q "CHAIN1 DONE" /root/ka/runs/steps.txt 2>/dev/null; do sleep 30; done
cd /root/ka
[ -f full_sa/done.txt ] || ./shards.sh /root/kawt sa /root/ka/full_sa
[ -f full_rs/done.txt ] || ./shards.sh /root/kawt rs /root/ka/full_rs
git -C /root/kawt checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
for m in sa rs; do
  [ -f merge_$m/done ] || RUN=merge_$m TREE=/var/lib/kkt_lab/ka_mergewt FILES="tests/test_ka_keepalive.py tests/test_cm_read_model_owner.py tests/test_phase5s_s4_flush_lease.py tests/test_bk2_numbers.py tests/test_oa0_docs.py tests/test_oa1_owner_app.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py" ./runf.sh $m -rA
done
git -C /root/kawt status --short > status_after.txt
echo done > chain2.done
