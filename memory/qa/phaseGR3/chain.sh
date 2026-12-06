#!/bin/bash
cd /root/gr3
[ -f suite_sa/done ] || ./suites.sh sa
[ -f suite_rs/done ] || ./suites.sh rs
[ -f suite_sa_own/done ] || TAG=own FILES="tests/test_bk2_numbers.py tests/test_oa0_docs.py tests/test_oa1_owner_app.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py" ./suites.sh sa -rA
echo chain done > chain.done
