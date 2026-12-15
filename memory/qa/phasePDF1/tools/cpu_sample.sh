#!/bin/bash
# cpu_sample.sh OUT : every 10 s, per lab server (8067/8068): server and pool-worker CPU ticks (utime+stime) and threads
while true; do
  for port in 8067 8068; do
    for srv in $(pgrep -f "port $port"); do
      s=$(awk '{print $14+$15, $20}' /proc/$srv/stat 2>/dev/null)
      w=""
      for k in $(pgrep -P $srv); do
        grep -q multiprocessing /proc/$k/cmdline 2>/dev/null && ! grep -q resource_tracker /proc/$k/cmdline && w="$w $(awk '{print $14+$15}' /proc/$k/stat)"
      done
      echo "$(date -u +%T) $port srv=$s worker=$w"
    done
  done >> $1
  sleep 10
done
