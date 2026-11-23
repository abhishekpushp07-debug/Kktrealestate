#!/bin/bash
# 3D2: download allotment + cost-sheet PDFs for the given booking numbers into $1 (before/after evidence).
# Usage: bash tools/pdf_pair.sh <out_dir> BK-1,BK-2,...
OUT=$1; NUMS=$2
mkdir -p "$OUT"
API=$(grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d= -f2)
TOK=$(curl -s -X POST "$API/api/auth/login" -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@kkt.in\",\"password\":\"$TEST_PASSWORD\"}" | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
for N in ${NUMS//,/ }; do
  ID=$(curl -s "$API/api/bookings?search=$N&page_size=1" -H "Authorization: Bearer $TOK" | python3 -c "import sys,json;print(json.load(sys.stdin)['items'][0]['id'])")
  for K in allotment cost-sheet; do
    curl -s -o "$OUT/$N-$K.pdf" -w "$N $K %{http_code}\n" "$API/api/bookings/$ID/$K.pdf" -H "Authorization: Bearer $TOK"
  done
done
