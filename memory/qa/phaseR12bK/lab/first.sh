#!/bin/bash
# R12b-K: Orion stages, read by 12.2.2 / 12.2.1 / 12.0.2 in-process on ONE copy with NO startup; then after a 12.2.1 start. ALONE.
O=/root/r12bk/g1; . /root/r12bk/lib.sh; R=$O/first.txt; : > $R
export MONGO_URL=$M R12BK_DB=kkt_r12bk_first KKT_ROLE=test BACKUP_ENABLED=0
mup; rest $KKT_LAB_TMP/r12bk_up2.archive $R12BK_DB
rd() { for t in $T22 $T21 $T02; do (cd $t/backend && timeout 300 $PY /root/r12bk/first_read.py 2>>$O/first.err | grep '^{"version"') >> $R; done; }
echo "-- copy as dumped (no start)" >> $R; rd
mdown; echo DONE >> $R
