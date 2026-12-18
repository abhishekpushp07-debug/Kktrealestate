"""phase-pay1 WPF2 probe (measure only): every website write route (POST/PUT/PATCH/DELETE) whose path names a
project-bearing record (booking, payment, demand, refund, credit note, cancellation, transfer, swap, parking, flat, hold,
customer document), and whether its handler — or any module helper it reaches by name — calls ensure_project_access /
project_scope_filter / a scope-aware fetch. Static: a route marked "no check" is a candidate to probe, not a proven hole.
python tools/lab/wpf2_scan.py > out.json"""

import ast
import json
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2] / "routers"
IDS = re.compile(r"\{[a-z_]+\}")  # any record named in the path
CHECK = (
    "ensure_project_access",
    "project_scope_filter",
    "scoped_booking",
    "_booking_in_scope",
    "check_scope",
    "in_scope",
)


def names(fn) -> set:
    return {
        n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", "")
        for n in ast.walk(fn)
        if isinstance(n, ast.Call)
    }


def main():
    out = []
    for f in sorted(R.glob("*.py")):
        if f.name.startswith("owner_app"):
            continue
        tree = ast.parse(f.read_text())
        fns = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)}
        for fn in fns.values():
            for d in fn.decorator_list:
                if not (isinstance(d, ast.Call) and getattr(d.func, "attr", "") in ("post", "put", "patch", "delete")):
                    continue
                path = d.args[0].value if d.args and isinstance(d.args[0], ast.Constant) else ""
                if not IDS.search(path):
                    continue
                deep, todo = set(), [fn.name]
                while todo:  # through the module's own helpers, every level
                    c = todo.pop()
                    if c in deep:
                        continue
                    deep.add(c)
                    todo += [x for x in names(fns[c]) if x in fns and x not in deep]
                deep = set().union(*(names(fns[c]) for c in deep))
                ok = sorted(c for c in CHECK if c in deep)
                out.append({"file": f.name, "method": d.func.attr.upper(), "path": path, "handler": fn.name,
                            "scope_check": ok or None})  # fmt: skip
    miss = [r for r in out if not r["scope_check"]]
    print(json.dumps({"write_routes_with_an_id": len(out), "no_check_found": len(miss), "routes": out}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
