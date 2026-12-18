cd /app/backend; set -a && . ./.env && set +a; O=$1
sleep 120
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
bash tools/golden.sh record phase-rc-r2 > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
bash tools/fin_golden.sh compare > $O/fin_golden.log 2>&1; echo "EXIT $?" >> $O/fin_golden.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
timeout 3000 python -m pytest tests -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1; echo "EXIT $?" >> $O/full_sa.log
bash tools/served_build_check.sh > $O/served.log 2>&1; echo "EXIT $?" >> $O/served.log
echo REL1B DONE >> $O/served.log
