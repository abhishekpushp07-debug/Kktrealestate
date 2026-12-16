#!/bin/bash
# R0 equivalence: pre-R0 code (3S d88e162) vs working tree on fresh copies of preview, medium, volume — one at a time.
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phaseR0
: > $O/equivalence.log
for SRC in test_database kkt_medium kkt_volume; do
  grep -q "^$SRC DONE" $O/equivalence.state 2>/dev/null && continue
  EQ_LOG=$O/eq_$SRC.log bash tools/run_equivalence_db.sh d88e162 auto auto $SRC
  echo "$SRC: $(grep -E 'DIFF EXIT|differences|identical' $O/eq_$SRC.log | tr '\n' ' ')" >> $O/equivalence.log
  echo "$SRC DONE" >> $O/equivalence.state
done
echo ALLDONE >> $O/equivalence.log
