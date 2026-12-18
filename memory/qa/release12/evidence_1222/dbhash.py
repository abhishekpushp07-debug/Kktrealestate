"""R1222 C (lab): per-collection count + sha256 of every document (sorted by _id) in a lab DB; prints JSON. Read-only."""

import hashlib
import json
import sys

import bson
from pymongo import MongoClient

url, name = sys.argv[1], sys.argv[2]
assert name != "test_database"
d = MongoClient(url)[name]
out = {}
for c in sorted(d.list_collection_names()):
    h, n = hashlib.sha256(), 0
    for doc in d[c].find({}).sort("_id", 1):
        h.update(bson.encode(doc))
        n += 1
    out[c] = [n, h.hexdigest()[:16]]
print(json.dumps(out, indent=0, sort_keys=True))
