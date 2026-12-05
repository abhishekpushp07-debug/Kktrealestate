cd /app/backend
set -a; . ./.env; set +a
timeout 3000 python -m pytest tests -q -p no:cacheprovider --tb=line -rfE > /app/memory/qa/phase3r/full_final.log 2>&1
echo "EXIT $?" >> /app/memory/qa/phase3r/full_final.log
