#!/bin/bash
# JRN-693: the regression test on uvicorn 0.25.0 (throwaway --target copy, must FAIL) and 0.27.1 (ka venv, must PASS), sa, x2 each
cd /root/ka
for r in 1 2; do
  [ -f j693_u025_$r/done ] || RUN=j693_u025_$r TREE=/root/kawt FILES=tests/test_ka_keepalive.py UPATH=/var/lib/kkt_lab/ka_u025 ./runf.sh sa -rA
  [ -f j693_u0271_$r/done ] || RUN=j693_u0271_$r TREE=/root/kawt FILES=tests/test_ka_keepalive.py ./runf.sh sa -rA
done
echo done > j693.done
