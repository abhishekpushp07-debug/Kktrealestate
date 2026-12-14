"""MC0 data map (REQ-988…995): read-only scan of the code (AST) and the preview database. Writes
/app/memory/qa/phaseMC0/data_map.json — collections, query sites, cache keys, counters, unique indexes, settings docs,
storage paths, jobs, exports, searches, notifications, single-company assumptions and KKT wording, each with a company
status and a risk. Never writes to the database.  python tools/mc0_map.py [--out PATH] [--no-db]"""

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
FRONT = BACKEND.parent / "frontend" / "src"
OUT = BACKEND.parent / "memory" / "qa" / "phaseMC0" / "data_map.json"
SKIP_DIRS = {"tests", "e1_tests", "tools", "__pycache__", "load", "loadtest", "docs", "assets", "security", "ops"}
READ = {"find", "find_one", "count_documents", "aggregate", "distinct", "estimated_document_count", "find_raw_batches"}
FIND_MOD = {"find_one_and_update", "find_one_and_replace", "find_one_and_delete"}
WRITE = {
    "insert_one",
    "insert_many",
    "update_one",
    "update_many",
    "replace_one",
    "delete_one",
    "delete_many",
    "bulk_write",
}
OPS = READ | FIND_MOD | WRITE
SCOPE_RX = re.compile(r"company_id|scope_key\(|company_filter|\bcid\b")

# Classification: platform = one copy for the whole platform by design; ops = telemetry / plumbing (no customer data).
PLATFORM = {
    "companies",
    "permissions",
    "migrations",
    "served_hosts",
    "host_proofs",
    "demo_marker",
    "platform_settings",
    "platform_log",  # MC2: Platform console actions (company-level facts)
    "signup_requests",  # MC2: pending sign-ups (10-min TTL) — no company exists yet
    "owner_reset_tokens",  # MC2: single-use Owner reset links (15-min TTL)
    "test_email_sink",  # MC2: @kkt-test.invalid mail (refused on production)
    "scope_modes",
}
OPS_C = {
    "locks", "rate_limits", "speed_samples", "system_checks", "job_runs", "read_model_leases", "read_model_marks",
    "idempotency_claims", "idempotency_keys", "upload_parts", "backup_files.chunks", "backup_files.files", "backups",
    "backup_runs", "storage_ledger", "login_events", "login_events_archive", "trends_watermarks", "flat_status_undo",
    "scope_observations", "db_versions",
}  # fmt: skip
READ_MODELS = {
    "cache", "cache_stamps", "report_cache", "report_book_chunks", "history_export_chunks", "dashboard_snapshots",
    "monthly_buckets", "project_summaries", "block_summaries", "customer_summaries",
}  # fmt: skip


def _lock_phase() -> str:
    sys.path.insert(0, str(BACKEND))
    from core import company_scope

    return company_scope.LOCK_PHASE


ALLOW_RAW = {  # MC1d: files that hold a raw (unguarded) database handle on purpose
    "services/backup_py.py": "the backup copies every company's data",
    "services/backup_child.py": "the backup copies every company's data",
}
GUARDED = None  # set on each scan: MC1d — every business / read-model query through `db` gets the company added


def _guarded(node) -> bool:
    """db.X / db["X"] / d.X … go through the guard; only the explicit raw handles (`_db_raw`, `storage._db()`) are not."""
    base = node.value
    return not (isinstance(base, ast.Call) or getattr(base, "id", None) == "_db_raw")


def kind(c: str) -> str:
    if c in PLATFORM:
        return "platform"
    if c in OPS_C:
        return "ops"
    return "read-model" if c in READ_MODELS else "business"


def py_files():
    for p in sorted(BACKEND.rglob("*.py")):
        rel = p.relative_to(BACKEND)
        if rel.parts[0] in SKIP_DIRS or any(x.startswith(".") for x in rel.parts):
            continue
        yield p, str(rel)


def _coll(node) -> str | None:
    """db.X / db["X"] / d.X / self.db.X / storage._db().X / target[c] → collection name (or '*dynamic*')."""
    if isinstance(node, ast.Attribute):
        base = node.value
        bname = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
        if isinstance(base, ast.Call) and getattr(base.func, "attr", "") == "_db":
            bname = "db"
        if bname in ("db", "_db", "d", "mdb", "sdb", "pdb", "DB"):
            return node.attr
        return None
    if isinstance(node, ast.Subscript):
        base = node.value
        bname = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
        if bname in ("db", "_db", "d", "mdb", "sdb", "pdb"):
            s = node.slice
            return s.value if isinstance(s, ast.Constant) and isinstance(s.value, str) else "*dynamic*"
    return None


class Funcs(ast.NodeVisitor):
    def __init__(self):
        self.spans = []

    def visit_FunctionDef(self, n):
        self.spans.append((n.lineno, n.end_lineno, n.name))
        self.generic_visit(n)

    visit_AsyncFunctionDef = visit_FunctionDef


def scan_queries():
    global GUARDED
    GUARDED = _lock_phase() == "enforce"
    out, names = [], set()
    for p, rel in py_files():
        src = p.read_text()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        lines = src.splitlines()
        fv = Funcs()
        fv.visit(tree)
        for n in ast.walk(tree):
            if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in OPS):
                continue
            c = _coll(n.func.value)
            if not c:
                continue
            names.add(c)
            call = ast.get_source_segment(src, n) or ""
            span = [s for s in fv.spans if s[0] <= n.lineno <= s[1]]
            fn = min(span, key=lambda s: s[1] - s[0]) if span else (1, len(lines), "<module>")
            body = "\n".join(lines[fn[0] - 1 : n.end_lineno])
            k = kind(c) if c != "*dynamic*" else "dynamic"
            if k in ("platform", "ops"):
                st = "platform-level by design"
            elif GUARDED and rel in ALLOW_RAW:
                st = f"platform (allow-listed: {ALLOW_RAW[rel]})"
            elif GUARDED and k in ("business", "read-model", "dynamic") and _guarded(n.func.value):
                st = "scoped by the company guard"  # a dynamic name is wrapped by the guard when it is a business one
            elif SCOPE_RX.search(call):
                st = "scoped by company"
            elif SCOPE_RX.search(body):
                st = "scoped (company set earlier in the function)"
            else:
                st = "not scoped"
            op = "read" if n.func.attr in READ else "write"
            risk = "Low"
            if st == "not scoped":
                risk = (
                    "High"
                    if (op == "read" or n.func.attr in FIND_MOD) and k in ("business", "read-model")
                    else "Medium"
                )
            elif st.startswith("scoped (") and k == "business":
                risk = "Low"
            out.append({"file": rel, "line": n.lineno, "function": fn[2], "collection": c, "kind": k, "op": n.func.attr,
                        "rw": op, "status": st, "risk": risk})  # fmt: skip
    return out, names


def grep(pattern: str, roots=None, exts=(".py",)):
    rx, hits = re.compile(pattern), []
    for root in roots or [BACKEND]:
        for p in [Path(root)] if Path(root).is_file() else sorted(Path(root).rglob("*")):
            if p.suffix not in exts or not p.is_file():
                continue
            rel = p.relative_to(BACKEND.parent)
            if any(x in SKIP_DIRS or x.startswith(".") or x == "node_modules" for x in rel.parts[1:-1]):
                continue
            for i, ln in enumerate(p.read_text(errors="ignore").splitlines(), 1):
                if rx.search(ln):
                    hits.append({"file": str(rel), "line": i, "text": ln.strip()[:180]})
    return hits


def keyed(text: str) -> bool:
    return bool(re.search(r"company|\bcid\b|scope_key\(|\bsk\b|skey|\bscope\b", text))


def _enclosing(path: Path) -> list[tuple[int, int]]:
    try:
        tree = ast.parse(path.read_text())
    except SyntaxError:
        return []
    return [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def caches():
    """Each cache call, judged on the whole enclosing function (keys are often built well above the call)."""
    pat = r"ttlcache\.(cached|put|get|memo_stamp)\(|\bcache\.(get|set|rget|rset)\(|redis[a-z_]*\.(get|set|incr|hget|hset|setex|delete)\("
    rows, texts, spans = [], {}, {}
    for h in grep(pat):
        if "def " in h["text"]:
            continue
        f = BACKEND.parent / h["file"]
        if h["file"] not in texts:
            texts[h["file"]], spans[h["file"]] = f.read_text().splitlines(), _enclosing(f)
        outer = [s for s in spans[h["file"]] if s[0] <= h["line"] <= s[1]]
        lo, hi = max(outer, key=lambda s: s[1] - s[0]) if outer else (h["line"] - 10, h["line"] + 1)
        win = "\n".join(texts[h["file"]][max(0, lo - 1) : hi])
        if keyed(win) or re.search(r"\b_key\((code|\"[A-Z]+-\d)", win):
            k, risk = "company", "Low"
        elif re.search(r"user\[.id.\]|user_id|\buid\b", win):
            k, risk = "user (inside one company)", "Low"
        elif re.search(r"p\[.id.\]|project_id|project_slug", win):
            k, risk = "project (inside one company)", "Low"
        elif re.search(r"sha(1|256)\(.*(query|\bq\b)", win):
            k, risk = "hash of the query (as scoped as the query)", "Medium"
        elif 'headers.get("host"' in win:
            k, risk = "host (a public site serves one company)", "Medium"
        elif "services/cache.py" in h["file"] or "services/ttlcache.py" in h["file"]:
            k, risk = "the caller's key (cache layer itself)", "Low"
        else:
            k, risk = "nothing", "High"
        rows.append(h | {"keyed_by": k, "keyed_by_company": risk == "Low", "risk": risk})
    return rows


def routes():
    sys.path.insert(0, str(BACKEND))
    os.environ.setdefault("KKT_ROLE", "test")
    import server  # noqa: PLC0415

    out = []
    for r in server.app.routes:
        for m in sorted(getattr(r, "methods", None) or []):
            if m in ("HEAD", "OPTIONS"):
                continue
            ep = getattr(r, "endpoint", None)
            out.append(
                {
                    "method": m,
                    "path": r.path,
                    "module": getattr(ep, "__module__", "?"),
                    "name": getattr(ep, "__name__", "?"),
                }
            )
    return out


def jobs():
    rows = grep(r"(timed_job|record_job)\(\s*f?\"[a-z_.:\-]+\"")
    names = sorted({re.search(r"(timed_job|record_job)\(\s*f?\"([^\"]+)\"", h["text"]).group(2) for h in rows})
    spawn = grep(r"_spawn\(", [BACKEND / "server.py"])
    return {"named": names, "sites": rows, "startup_tasks": spawn}


def db_facts(no_db: bool):
    if no_db:
        return {}, []
    from pymongo import MongoClient  # noqa: PLC0415

    d = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    out, uniq = {}, []
    for c in sorted(d.list_collection_names()):
        n = d[c].estimated_document_count()
        w = d[c].count_documents({"company_id": {"$exists": True, "$ne": None}}) if n else 0
        out[c] = {"rows": n, "with_company_id": w, "pct": round(w * 100 / n, 1) if n else None}
        for ix in d[c].list_indexes():
            if ix.get("unique") and ix["name"] != "_id_":
                keys = list(ix["key"].keys())
                uniq.append({"collection": c, "name": ix["name"], "keys": keys, "has_company": "company_id" in keys})
    return out, uniq


def main(out: Path, no_db: bool):
    q, code_names = scan_queries()
    facts, uniq = db_facts(no_db)
    allc = sorted((set(facts) | code_names) - {"*dynamic*"})
    colls = []
    for c in allc:
        sites = [s for s in q if s["collection"] == c]
        f = facts.get(c, {})
        colls.append({"name": c, "kind": kind(c), "rows": f.get("rows"), "with_company_id": f.get("with_company_id"),
                      "pct_company_id": f.get("pct"), "in_db": c in facts, "query_sites": len(sites),
                      "unscoped_sites": sum(s["status"] == "not scoped" for s in sites)})  # fmt: skip
    parent = {"project_id", "block_id", "booking_id", "flat_id", "payment_id", "user_id"}
    for u in uniq:
        ks, k = set(u["keys"]), kind(u["collection"])
        if u["has_company"] or k != "business" or ks <= {"id", "token_hash", "idempotency_key"} or ks & parent:
            u["risk"], u["why"] = "Low", "global id, or under a parent that belongs to one company"
        elif u["collection"] in ("counters", "number_skips") or any(re.search(r"number|code|seq", x) for x in ks):
            u["risk"], u["why"] = "High", "a number series shared by every company: two companies would collide"
        else:
            u["risk"], u["why"] = "Medium", "one value for the whole platform (decide in MC1)"
    data = {
        "collections": colls,
        "query_sites": q,
        "caches": caches(),
        "counters": grep(r"next_seq|next_number|\bcounters\b|doc_numbers|number_skips|seq\("),
        "unique_indexes": uniq,
        "settings_docs": grep(r"db\.settings\.(find_one|update_one|find|replace_one|insert_one)\("),
        "storage_paths": grep(r"\"kkt-erp/|f\"kkt-erp/|_backups/|kkt-docs|kkt-kyc|kkt-media|storage_key|object_path"),
        "jobs": jobs(),
        "exports": [r for r in routes_cache if re.search(r"export|download|\.xlsx|\.pdf|csv", r["path"])],
        "searches": [r for r in routes_cache if re.search(r"search|lookup|suggest|autocomplete", r["path"])],
        "notifications": grep(r"notifications\.(insert_one|insert_many)\(|notify\(|create_notification\("),
        "single_company": grep(
            r"companies\.find_one\(\s*\{?\s*\}?\s*[,)]|companies\.find_one\(\)|\"KKT\b|KKT Builders|KKT Constructions"
            r"|GSTIN\s*[:=]|Asia/Kolkata|timedelta\(hours=5, minutes=30\)"
        ),
        "wording": grep(r"\bP5\b|\bCounter\b|\bKKT\b", [BACKEND, FRONT], (".py", ".jsx", ".js")),
        "routes": routes_cache,
    }
    data["summary"] = {
        "collections": len(colls), "business": sum(c["kind"] == "business" for c in colls),
        "read_models": sum(c["kind"] == "read-model" for c in colls),
        "ops": sum(c["kind"] == "ops" for c in colls), "platform": sum(c["kind"] == "platform" for c in colls),
        "query_sites": len(q), "unscoped": sum(s["status"] == "not scoped" for s in q),
        "unscoped_high": sum(s["status"] == "not scoped" and s["risk"] == "High" for s in q),
        "caches": len(data["caches"]), "caches_unkeyed": sum(not c["keyed_by_company"] for c in data["caches"]),
        "unique_indexes": len(uniq), "unique_number_series": sum(u["risk"] == "High" for u in uniq),
        "unique_platform_wide": sum(u["risk"] == "Medium" for u in uniq),
        "routes": len(routes_cache), "jobs": len(data["jobs"]["named"]),
        "business_rows_without_company": [c["name"] for c in colls if c["kind"] in ("business", "read-model")
                                          and c["rows"] and c["with_company_id"] != c["rows"]],
    }  # fmt: skip
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1, default=str))
    print(json.dumps(data["summary"], indent=1))


routes_cache: list = []

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--no-db", action="store_true")
    ap.add_argument(
        "--routes-only", action="store_true", help="print the app's routes as JSON (used by the Q-188 test)"
    )
    a = ap.parse_args()
    routes_cache = routes()
    if a.routes_only:
        print(json.dumps(routes_cache))
        sys.exit(0)
    main(Path(a.out), a.no_db)
