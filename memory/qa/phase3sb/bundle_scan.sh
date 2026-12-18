#!/bin/bash
# Q-86: the Supabase service-role key (and its env name) never reaches the browser bundle; buckets private; no long links.
B=/app/frontend/build
fail=0
for needle in SUPABASE_SERVICE_ROLE_KEY service_role fake-service-role-key KKT_SUPABASE_KEY; do
  if grep -rlq -- "$needle" $B; then echo "FOUND in bundle: $needle"; fail=1; else echo "absent: $needle"; fi
done
KEY=$(grep -E '^SUPABASE_SERVICE_ROLE_KEY=' /app/backend/.env | cut -d= -f2- | tr -d '"')
if [ -n "$KEY" ]; then
  if grep -rlqF -- "$KEY" $B; then echo "FOUND: the real service key value"; fail=1; else echo "absent: real service key value"; fi
else
  echo "real service key not set (keys not provided) — value scan skipped"
fi
grep -rn "REACT_APP_SUPABASE" /app/frontend/.env /app/frontend/src 2>/dev/null && { echo "FOUND: a REACT_APP_SUPABASE variable"; fail=1; }
echo "bundle files scanned: $(find $B -type f | wc -l)"
exit $fail
