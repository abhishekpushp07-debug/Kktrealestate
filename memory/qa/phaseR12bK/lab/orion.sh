#!/bin/bash
# R12b-K: Orion stages, read by 12.2.2 / 12.2.1 / 12.0.2 in-process on ONE copy with NO startup; then after a 12.2.1 start. ALONE.
O=/root/r12bk/g1; . /root/r12bk/lib.sh; R=$O/orion.txt; : > $R
export MONGO_URL=$M R12BK_DB=kkt_r12bk_orion KKT_ROLE=test BACKUP_ENABLED=0
mup; rest $KKT_LAB_TMP/r12bk_up2.archive $R12BK_DB
rd() { for t in $T22 $T21 $T02; do (cd $t/backend && timeout 300 $PY /root/r12bk/orion_read.py 2>>$O/orion.err | grep '^{"version"') >> $R; done; }
echo "-- copy as dumped (no start)" >> $R; rd
(cd $T21/backend; DB_NAME=$R12BK_DB srv $T21 $R12BK_DB $KKT_LAB_TMP/r12bk_logs/orion21.log >/dev/null 2>&1); stop
echo "-- after one 12.2.1 start" >> $R; rd
mdown; echo DONE >> $R
