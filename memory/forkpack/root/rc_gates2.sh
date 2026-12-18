set -a; . /app/backend/.env; set +a; cd /app/backend; O=$1
sudo supervisorctl restart frontend; sleep 120
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
python -m pytest tests/test_format_gate.py tests/test_phase_rc.py tests/test_reports_contract.py tests/test_p5_rendered.py tests/test_phase3i_fast.py tests/test_phase3j_three_totals.py -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/targeted2.log 2>&1; echo "EXIT $?" >> $O/targeted2.log
bash tools/served_build_check.sh > $O/served.log 2>&1; echo "EXIT $?" >> $O/served.log
echo RC GATES2 DONE >> $O/served.log
