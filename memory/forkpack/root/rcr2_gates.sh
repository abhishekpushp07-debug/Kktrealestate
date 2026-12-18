set -a; . /app/backend/.env; set +a; cd /app/backend; O=$1
bash tools/golden.sh record phase-rc-r1 > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; echo "EXIT $?" >> $O/fin_golden.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
python -m pytest tests/test_phase_rc.py tests/test_phase_a2_leak_tie.py tests/test_phase_a1a_powerful.py tests/test_phase_a1b_r1_leak.py tests/test_format_gate.py tests/test_pocket_r1.py tests/test_reports_contract.py tests/test_p5_rendered.py tests/test_phase3i_fast.py tests/test_phase3j_three_totals.py $(ls tests/test_phase_a2_*.py | grep -v leak_tie) -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/targeted.log 2>&1; echo "EXIT $?" >> $O/targeted.log
bash tools/served_build_check.sh > $O/served.log 2>&1; echo "EXIT $?" >> $O/served.log
echo RC-R2 GATES DONE >> $O/served.log
