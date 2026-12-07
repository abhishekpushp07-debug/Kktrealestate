#!/bin/bash
# OA2-r2 gates (resumable, strictly one at a time; nothing else may use test port 8091 meanwhile)
cd /root/oa2r2
S1="$(cat /root/ka/full_rs/shard_1.txt | tr '\n' ' ')"
MIN="tests/test_index_audit.py tests/test_mc1_company_lock.py"; K="(bookings and by and block) or observe_changes or runtime_sweep"
# JRN-735: static gate on the new oa2 tip and the rebased ka
[ -f g_static_oa2/done ] || RUN=g_static_oa2 TREE=/root/oa2wt PY=/root/.venv/bin/python FILES="tests/test_static_gates.py tests/test_format_gate.py" ./runf.sh sa
[ -f g_static_ka/done ] || RUN=g_static_ka TREE=/root/kawt FILES="tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py tests/test_ka_keepalive.py" ./runf.sh sa
# JRN-737: minimal failing order after the fix on the rebased ka (before = b_min_t0 on phase-oa2-r1, b_min_main on main)
for m in sa rs; do [ -f g_min_after_$m/done ] || RUN=g_min_after_$m TREE=/root/kawt FILES="$MIN" ./runf.sh $m -n 0 -rA -k "$K"; done
for r in 1 2 3; do [ -f g_shard1_$r/done ] || RUN=g_shard1_$r TREE=/root/kawt FILES="$S1" ./runf.sh $([ $r = 2 ] && echo rs || echo sa); done
# JRN-738: full suites
[ -f full_sa/done.txt ] || /root/ka/shards.sh /root/kawt sa /root/oa2r2/full_sa
[ -f full_rs/done.txt ] || /root/ka/shards.sh /root/kawt rs /root/oa2r2/full_rs
git -C /root/kawt checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
# JRN-739: trial merge cm onto the rebased ka
for m in sa rs; do
  [ -f merge_$m/done ] || RUN=merge_$m TREE=/var/lib/kkt_lab/r2_mergewt FILES="tests/test_ka_keepalive.py tests/test_cm_read_model_owner.py tests/test_phase5s_s4_flush_lease.py tests/test_bk2_numbers.py tests/test_oa0_docs.py tests/test_oa1_owner_app.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py tests/test_mc1_company_lock.py tests/test_static_gates.py" ./runf.sh $m -rA
done
git -C /root/kawt status --short > status_after.txt
echo done > chain.done
