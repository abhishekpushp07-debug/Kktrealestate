#!/bin/bash
# R1222 A: JRN-1139 (inherited NODE_OPTIONS / GENERATE_SOURCEMAP=true / PUBLIC_URL in the parent env: the test still passes)
# + REQ-1773 mutation demo (the same env, INHERITED emptied in a scratch copy of the test: it must FAIL). Resumable.
T=/root/mem1wt; SHA=$(git -C $T rev-parse --short HEAD)
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
export NODE_OPTIONS=--max-old-space-size=1536 GENERATE_SOURCEMAP=true PUBLIC_URL=/inherited
M=tests/test_zz_mem1_mutant.py
for arm in inherited mutant; do
  S=/root/r1222/mem1_${arm}_$SHA; [ -f $S/done.txt ] && continue; mkdir -p $S
  if [ $arm = mutant ]; then
    sed 's/^INHERITED = {.*/INHERITED: set = set()  # MUTANT: nothing stripped/; /^             "PUBLIC_URL", "REACT_APP_BASE_PATH", "BUILD_PATH"}  # fmt: skip$/d' tests/test_ci_build.py > $M
    grep -c MUTANT $M > $S/mutant_check.txt; echo $M > $S/files.txt
  else echo tests/test_ci_build.py > $S/files.txt; fi
  bash /root/ka/shards.sh $T sa $S >> $S/run.out 2>&1
  rm -f $M; git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
done
echo "DONE $(date -u +%T)" > /root/r1222/mem1_jrn1139.done
