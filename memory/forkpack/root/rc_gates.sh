set -a; . /app/backend/.env; set +a; cd /app/backend; O=$1
bash tools/golden.sh record phase-a2-ready > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; echo "EXIT $?" >> $O/fin_golden.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
python -m pytest tests/test_phase_rc.py tests/test_phase_a2_leak_tie.py tests/test_phase_a1a_powerful.py tests/test_phase_a1b_r1_leak.py $(ls tests/test_phase_a2_*.py tests/test_phase_a2_r1.py tests/test_phase_a1*_*.py 2>/dev/null | sort -u | grep -v "test_phase_a1a_powerful\|test_phase_a2_leak_tie\|test_phase_a1b_r1_leak") tests/test_format_gate.py tests/test_pocket_r1.py -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/targeted.log 2>&1; echo "EXIT $?" >> $O/targeted.log
bash tools/served_build_check.sh > $O/served.log 2>&1; echo "EXIT $?" >> $O/served.log
echo RC GATES DONE >> $O/served.log
