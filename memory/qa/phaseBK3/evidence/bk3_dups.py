"""BK3 lab (read-only): duplicates per company for the 5 series. python bk3_dups.py URL DB"""

import json
import sys

from pymongo import MongoClient

SERIES = {"customers": "customer_code", "leads": "lead_number", "refunds": "refund_number", "waivers": "waiver_number",
          "service_requests": "ticket_number"}  # fmt: skip
db = MongoClient(sys.argv[1])[sys.argv[2]]
out = {}
for coll, f in SERIES.items():
    key = {"c": "$company_id", "n": f"${f}"} | ({"b": "$bucket"} if coll == "refunds" else {})
    d = list(db[coll].aggregate([{"$match": {f: {"$type": "string"}}}, {"$group": {"_id": key, "k": {"$sum": 1}}},
                                 {"$match": {"k": {"$gt": 1}}}, {"$count": "dups"}]))  # fmt: skip
    out[coll] = {"rows": db[coll].count_documents({}), "duplicate_numbers": d[0]["dups"] if d else 0}
print(json.dumps({"db": sys.argv[2], **out}))
