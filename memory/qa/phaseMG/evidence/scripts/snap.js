// MG: read-only snapshot of the preview DB (counts, indexes, counters, permission codes, role permissions). mongosh "$MONGO_URL/$DB_NAME" --quiet snap.js
const out = { at: new Date().toISOString(), db: db.getName(), colls: {} };
db.getCollectionNames().sort().forEach((c) => {
  if (c.startsWith("system.")) return;
  const col = db.getCollection(c);
  out.colls[c] = {
    count: col.countDocuments({}),
    indexes: col.getIndexes().map((i) => JSON.stringify({ name: i.name, key: i.key, unique: !!i.unique, sparse: !!i.sparse, partial: i.partialFilterExpression || null, ttl: i.expireAfterSeconds ?? null })).sort(),
  };
});
const ctr = db.getCollectionNames().includes("counters") ? db.counters.find({}, { _id: 0 }).toArray() : [];
out.counters = ctr.map((d) => JSON.stringify(d)).sort();
out.permission_codes = db.permissions.find({}, { _id: 0, code: 1 }).toArray().map((p) => p.code).sort();
out.roles = db.roles.find({}, { _id: 0, id: 1, name: 1, company_id: 1, permissions: 1 }).toArray()
  .map((r) => ({ k: `${r.company_id || "-"}|${r.name}|${r.id}`, p: (r.permissions || []).slice().sort() })).sort((a, b) => (a.k < b.k ? -1 : 1));
print(JSON.stringify(out));
