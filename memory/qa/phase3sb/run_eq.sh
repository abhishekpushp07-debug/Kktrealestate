#!/bin/bash
# 3SB equivalence (Q-87): pre-3SB code (ecac28c, R1 checkpoint, Universal off) vs working tree on fresh copies of
# preview, medium, volume — one at a time. Supabase keys absent → the working tree runs dormant (Emergent storage).
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phase3sb
: > $O/equivalence.log
for SRC in test_database kkt_medium kkt_volume; do
  grep -q "^$SRC DONE" $O/equivalence.state 2>/dev/null && continue
  [ "$(df --output=avail -B1 /app | tail -1)" -gt 1610612736 ] || { echo "STOP: /app < 1.5 GB free" >> $O/equivalence.log; exit 3; }
  EQ_LOG=$O/eq_$SRC.log bash tools/run_equivalence_db.sh ecac28c auto auto $SRC
  echo "$SRC: $(grep -E 'DIFF EXIT|differences|identical' $O/eq_$SRC.log | tr '\n' ' ')" >> $O/equivalence.log
  echo "$SRC DONE" >> $O/equivalence.state
done
echo ALLDONE >> $O/equivalence.log
