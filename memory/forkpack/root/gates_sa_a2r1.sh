#!/bin/bash
cd /app/backend; set -a && . ./.env && set +a
O=$1; REV=$2; mkdir -p $O
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
python tools/checksum_3p.py --stable > $O/q96_before.json 2>&1
bash tools/golden.sh record $REV > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
bash tools/run_tieout_copy.sh kkt_volume 8071 $O/tieout.log > /dev/null 2>&1
python tools/oldmodel_copy_check.py > $O/oldmodel.log 2>&1; echo "EXIT $?" >> $O/oldmodel.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
bash tools/served_build_check.sh > $O/served.log 2>&1
timeout 3000 python -m pytest tests -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "EXIT $?" >> $O/full_sa.log
python tools/checksum_3p.py --stable > $O/q96_after.json 2>&1
cmp -s $O/q96_before.json $O/q96_after.json && echo IDENTICAL >> $O/q96_after.json || echo DIFFERENT >> $O/q96_after.json
echo GATES DONE >> $O/full_sa.log
