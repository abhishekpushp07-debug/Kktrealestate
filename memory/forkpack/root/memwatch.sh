#!/bin/bash
# every 10 s: date, memory.current, memory.peak, inactive_file (MB) + top 5 RSS -> /root/memwatch.log
while true; do
  c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); p=$(( $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo 0) / 1048576 ))
  i=$(( $(awk '$1=="inactive_file"{print $2}' /sys/fs/cgroup/memory.stat) / 1048576 ))
  t=$(ps -eo rss=,comm= --sort=-rss | head -5 | awk '{printf "%s:%dM ", $2, $1/1024}')
  echo "$(date -u +%FT%T) cur=${c}M peak=${p}M inactive_file=${i}M top: $t" >> /root/memwatch.log; sleep 10
done
