#!/bin/bash
# waits for core, then: scans (seeded SE companies + owner-app invisibility), the speed bisect over the R8 merges, the lab part
until grep -q "R8 CORE DONE" /root/r8/gate/steps.txt 2>/dev/null; do sleep 60; done
/root/r8/scans.sh /root/r8/scans > /root/r8/scans.out 2>&1
/root/r8/bisect.sh d5e94a7 199bb36 c95f3cb 658dc99 4b59ef7 d54acfe ffd6fcf dd75a5c > /root/r8/bisect.out 2>&1
/root/r8/lab_gate.sh > /root/r8/lab_gate.out 2>&1
echo "AFTER DONE $(date -u +%T)" >> /root/r8/after.txt
