#!/bin/bash
# OA2-r2 bisect helper: bis.sh NAME "files..." -> runs files + probe (+ mc1 if MC1=1) on /root/oa2wt sa; prints probe BOOT/MODES[bookings]
cd /root/oa2r2; N=$1; F=$2
RUN=$N TREE=${TREE:-/root/oa2wt} PY=/root/.venv/bin/python PROBE_OUT=/root/oa2r2/$N.probe FILES="$F tests/test_zz_probe_mc1.py ${MC1:+tests/test_mc1_company_lock.py}" ./runf.sh sa > /dev/null 2>&1
python3 -c "
import json;d=json.loads(open('/root/oa2r2/$N.probe').readline());print('$N', 'BOOT',d['BOOT'],'bookings',d['MODES'].get('bookings'),'n_modes',len(d['MODES']),'DEFAULT',d['DEFAULT'])"
grep -E "passed|failed" $N/result.txt | tail -1
