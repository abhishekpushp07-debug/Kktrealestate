#!/bin/bash
# Samples the container's memory every 2 s (cgroup v2): peak memory.current and peak anon (non-reclaimable), vs memory.max.
OUT=$1; M=0; A=0; LIM=$(( $(cat /sys/fs/cgroup/memory.max) / 1048576 ))
while true; do
  C=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); N=$(( $(awk '/^anon /{print $2}' /sys/fs/cgroup/memory.stat) / 1048576 ))
  [ $C -gt $M ] && M=$C; [ $N -gt $A ] && A=$N
  echo "peak total ${M} MB · peak anon ${A} MB · limit ${LIM} MB · oom_kill $(awk '/^oom_kill /{print $2}' /sys/fs/cgroup/memory.events)" > $OUT
  sleep 2
done
