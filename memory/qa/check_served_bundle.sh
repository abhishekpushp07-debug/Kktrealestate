#!/bin/bash
# Gate: the bundle preview serves is the current build and is newer than every frontend source change. Exit 1 if stale.
F=/app/frontend; URL=$(grep REACT_APP_BACKEND_URL $F/.env | cut -d= -f2)
src=$(find $F/src $F/public -type f -printf '%T@ %p\n' | sort -n | tail -1)
built=$(stat -c %Y $F/build/index.html)
local_js=$(grep -o 'static/js/main\.[0-9a-f]*\.js' $F/build/index.html | head -1)
served_js=$(curl -s "$URL/?nocache=$(date +%s)" | grep -o 'static/js/main\.[0-9a-f]*\.js' | head -1)
echo "newest source: $(date -u -d @${src%%.*} +%FT%TZ) ${src#* }"
echo "build:         $(date -u -d @$built +%FT%TZ) $local_js"
echo "served:        $served_js"
[ "${src%%.*}" -le "$built" ] || { echo "STALE: build older than source"; exit 1; }
[ "$local_js" = "$served_js" ] || { echo "STALE: served bundle differs from build"; exit 1; }
echo "OK"
