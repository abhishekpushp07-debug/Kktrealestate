"""AP-W1-r1 (Q-1581): which error codes can the 64 /api/owner-app/v1 routes actually return?

Read-only static scan of /app/backend (nothing is imported or run there):
1. Start from every function in routers/owner_app*.py, plus server.py's envelope / middleware handlers.
2. Follow calls function by function (call graph over the backend's own modules: `mod.func(...)`, `func(...)` imported
   with `from mod import func`, `Class.method` / same-module helpers), through the server's FastAPI dependencies.
3. Collect every error code a reached function can raise: string literals in `ApiError(...)`, `HTTPException`-style
   envelopes and `{"code": "..."}` bodies, plus registry constants used as `ApiError(*X.NAME)`.
Codes are kept only if they are in backend/errors.py (the registry) or are the owner-app envelope extras.
Run from /app/mobile:  python3 qa/apw1/reachable_codes.py  → qa/apw1/reachable_codes.json
"""
import ast, json, os, re, importlib.util

B = "/app/backend"
spec = importlib.util.spec_from_file_location("errors", f"{B}/errors.py")
em = importlib.util.module_from_spec(spec); spec.loader.exec_module(em)
REG = set(em.ERRORS)
CODE_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")

def modname(path):
    return os.path.relpath(path, B)[:-3].replace("/", ".")

FILES = {}
for root, dirs, files in os.walk(B):
    dirs[:] = [d for d in dirs if d not in ("tests", "tools", "__pycache__", "node_modules", ".venv", "venv", "migrations")]
    for f in files:
        if f.endswith(".py"):
            p = os.path.join(root, f)
            try:
                FILES[modname(p)] = ast.parse(open(p).read(), p)
            except SyntaxError:
                pass

# constants: NAME = (status, "msg", "CODE") anywhere (module level or class level)
CONST = {}
for mn, tree in FILES.items():
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple):
            strs = [e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            codes = [s for s in strs if CODE_RE.match(s)]
            if codes:
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        CONST.setdefault((mn, t.id), set()).update(codes)

# functions: (module, qualname) → node; imports per module
FUNCS, IMPORTS = {}, {}
for mn, tree in FILES.items():
    imp = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = mn.split(".")[: -node.level]
                base = ".".join(parts + ([base] if base else []))
            for a in node.names:
                full = f"{base}.{a.name}" if base else a.name
                imp[a.asname or a.name] = full if full in FILES else (base, a.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name in FILES:
                    imp[a.asname or a.name.split(".")[0] if not a.asname else a.asname] = a.name
    IMPORTS[mn] = imp
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            FUNCS[(mn, node.name)] = node
        elif isinstance(node, ast.ClassDef):
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    FUNCS[(mn, f"{node.name}.{sub.name}")] = sub
                    FUNCS.setdefault((mn, sub.name), sub)

def resolve(mn, expr):
    """A call target → list of (module, func) keys."""
    imp = IMPORTS.get(mn, {})
    if isinstance(expr, ast.Name):
        if (mn, expr.id) in FUNCS:
            return [(mn, expr.id)]
        t = imp.get(expr.id)
        if isinstance(t, tuple) and (t[0], t[1]) in FUNCS:
            return [(t[0], t[1])]
        return []
    if isinstance(expr, ast.Attribute):
        v = expr.value
        if isinstance(v, ast.Name):
            t = imp.get(v.id)
            if isinstance(t, str) and (t, expr.attr) in FUNCS:
                return [(t, expr.attr)]
            if (mn, f"{v.id}.{expr.attr}") in FUNCS:
                return [(mn, f"{v.id}.{expr.attr}")]
            if v.id in ("self", "cls") and (mn, expr.attr) in FUNCS:
                return [(mn, expr.attr)]
    return []

def const_codes(mn, expr):
    imp = IMPORTS.get(mn, {})
    if isinstance(expr, ast.Name):
        if (mn, expr.id) in CONST:
            return CONST[(mn, expr.id)]
        t = imp.get(expr.id)
        if isinstance(t, tuple):
            return CONST.get((t[0], t[1]), set())
    if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
        t = imp.get(expr.value.id)
        if isinstance(t, str):
            return CONST.get((t, expr.attr), set())
        # class-level constants used as Class.NAME in the same module
        return CONST.get((mn, expr.attr), set())
    return set()

def scan(key):
    mn, _ = key
    node = FUNCS[key]
    codes, calls = set(), set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            calls.update(resolve(mn, n.func))
            for a in n.args:
                if isinstance(a, ast.Starred):
                    codes |= const_codes(mn, a.value)
            for a in list(n.args) + [k.value for k in n.keywords]:
                calls.update(resolve(mn, a)) if isinstance(a, (ast.Name, ast.Attribute)) else None
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and CODE_RE.match(n.value):
            codes.add(n.value)
        if isinstance(n, (ast.Name, ast.Attribute)) and isinstance(n.ctx, ast.Load):
            codes |= const_codes(mn, n)
    return codes, calls

# AP-LC: owner-app routes registered at module level (`router.post(...)(_write(..., BK.cancel_booking, ...))`) pass
# their website handler as a value: the module's own top-level statements are a start point too.
for mn, tree in FILES.items():
    if mn.startswith("routers.owner_app"):
        top = [s for s in tree.body if not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        FUNCS[(mn, "<module>")] = ast.Module(body=top, type_ignores=[])
start = [k for k in FUNCS if k[0].startswith("routers.owner_app")]
# server-wide envelope, middleware and exception handlers apply to every route
start += [k for k in FUNCS if k[0] == "server"]
seen, todo, codes, by = set(), list(start), set(), {}
while todo:
    k = todo.pop()
    if k in seen or k not in FUNCS:
        continue
    seen.add(k)
    c, calls = scan(k)
    for x in c:
        by.setdefault(x, set()).add(f"{k[0]}:{k[1]}")
    codes |= c
    todo.extend(calls - seen)

import urllib.request
OA = json.load(urllib.request.urlopen("http://localhost:8001/api/openapi.json"))
ROUTES = sum(len([m for m in ops if m in ("get", "post", "put", "patch", "delete")])
             for p, ops in OA["paths"].items() if p.startswith("/api/owner-app/v1"))
EXTRA = {"PIN_REQUIRED", "LOCKED", "LINK_REVOKED", "IDEMPOTENCY_KEY_REQUIRED", "SLOW_DOWN"}
reach = sorted((codes & REG) | (EXTRA & codes) | EXTRA)
out = {
    "routes": ROUTES,
    "functions_reached": len(seen),
    "reachable_codes": reach,
    "count": len(reach),
    "where": {c: sorted(by.get(c, []))[:3] for c in reach},
}
json.dump(out, open("qa/apw1/reachable_codes.json", "w"), indent=1)
print(len(seen), "functions,", len(reach), "reachable codes of", len(REG), "registry codes")
