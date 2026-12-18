#!/bin/bash
# MEM1 measure: the CI frontend build alone (CI=true, no cache, temp BUILD_PATH, as test_ci_build), 3 runs per NODE_OPTIONS arm.
# Samples every 1 s: the build's process-tree RSS sum, cgroup memory.current and inactive_file. Resumable per run.
O=/root/mem1; mkdir -p $O; F=/app/frontend
tree_rss() { ps -eo pid=,ppid=,rss= | awk -v r=$1 '{p[$1]=$2; s[$1]=$3} END {t=0; for (i in p) {j=i; while (j>1) {if (j==r) {t+=s[i]; break}; j=p[j]}}; print int(t/1024)}'; }
for arm in default 1536; do for n in 1 2 3; do
  R=$O/${arm}_$n.json; [ -f $R ] && continue
  rm -rf $F/node_modules/.cache /var/lib/kkt_lab/mem1_out; mkdir -p /var/lib/kkt_lab
  E=(env -u NODE_OPTIONS CI=true BUILD_PATH=/var/lib/kkt_lab/mem1_out); [ $arm = 1536 ] && E+=(NODE_OPTIONS=--max-old-space-size=1536)
  t0=$(date +%s); (cd $F && exec "${E[@]}" yarn build > $O/${arm}_$n.log 2>&1) & P=$!
  mt=0; mc=0; mp=0
  while kill -0 $P 2>/dev/null; do
    t=$(tree_rss $P); c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); i=$(( $(awk '$1=="inactive_file"{print $2}' /sys/fs/cgroup/memory.stat) / 1048576 ))
    [ $t -gt $mt ] && mt=$t; [ $c -gt $mc ] && mc=$c; [ $((c - i)) -gt $mp ] && mp=$((c - i)); sleep 1
  done; wait $P; rc=$?
  echo "{\"arm\": \"$arm\", \"run\": $n, \"rc\": $rc, \"secs\": $(( $(date +%s) - t0 )), \"build_tree_rss_peak_mb\": $mt, \"cgroup_current_peak_mb\": $mc, \"pressure_peak_mb\": $mp, \"ok_line\": \"$(grep -c '\[build\] ok' $O/${arm}_$n.log)\"}" > $R
  rm -rf /var/lib/kkt_lab/mem1_out
done; done; echo DONE > $O/done.txt
