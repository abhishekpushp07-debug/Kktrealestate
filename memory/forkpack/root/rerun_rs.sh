cd /app/backend; set -a; . ./.env; set +a
mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:27019/?replicaSet=rs9" --archive --quiet --drop
for i in 1 2 3; do env KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:27019/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 900 python -m pytest -q -n 1 -p no:cacheprovider tests/test_phase3i_txn_runner.py 2>&1 | tail -1; done
timeout 900 python -m pytest -q -n 1 -p no:cacheprovider tests/test_phase3i_txn_runner.py tests/test_mc1_company_lock.py 2>&1 | tail -1
echo DONE
