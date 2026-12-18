# start a 1-node replica set on 27029 (own dbpath under /tmp) and copy a lab DB into it: bk_rs.sh SRC_DB DST_DB
set -a; . /app/backend/.env; set +a
D=/var/lib/kkt_lab/bk2_rs; P=27029
if ! mongosh --port $P --quiet --eval 1 >/dev/null 2>&1; then
  rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --replSet rsbk --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  mongosh --port $P --quiet --eval 'rs.initiate({_id:"rsbk",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null; sleep 5
fi
mongodump --uri="$MONGO_URL" --db=$1 --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rsbk" --archive --quiet --drop --nsFrom="$1.*" --nsTo="$2.*"
mongosh --port $P --quiet "$2" --eval 'print("rs copy", db.bookings.countDocuments({}), db.flats.countDocuments({}))'
