#!/bin/bash
# 3O: "served build == fresh build of HEAD". Builds HEAD's frontend exactly as the preview does (scripts/dev.js) into a
# temp dir and compares it with frontend/build and with what :3000 serves. Prints SERVED == FRESH or SERVED STALE.
set -u
OUT=$(mktemp -d)
cd /app/frontend
BUILD_PATH=$OUT node scripts/dev.js --build-only > /tmp/fresh_build.log 2>&1 || { echo "FRESH BUILD FAILED (see /tmp/fresh_build.log)"; rm -rf "$OUT"; exit 2; }
RC=0
diff -rq "$OUT" build > /tmp/served_vs_fresh.txt 2>&1 || RC=1
curl -s localhost:3000/ > /tmp/served_index.html
cmp -s /tmp/served_index.html "$OUT/index.html" || { echo "served index.html differs from fresh" >> /tmp/served_vs_fresh.txt; RC=1; }
echo "HEAD $(git -C /app rev-parse --short HEAD) · served $(grep -o 'static/js/main\.[a-f0-9]*\.js' /tmp/served_index.html) · fresh $(grep -o 'static/js/main\.[a-f0-9]*\.js' "$OUT/index.html")"
rm -rf "$OUT"
[ $RC -eq 0 ] && echo "SERVED == FRESH" || { cat /tmp/served_vs_fresh.txt | head -20; echo "SERVED STALE"; }
exit $RC
