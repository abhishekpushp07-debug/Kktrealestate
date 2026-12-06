"""3I: the nightly refresh's tie-out crashed because a loop variable rebound the API getter `g` inside main()."""

import ast
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"


def _rebound_helpers(path: Path) -> list[str]:
    out = []
    for fn in ast.walk(ast.parse(path.read_text())):
        if not isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        helpers = {n.name for n in fn.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)}
        for node in ast.walk(fn):
            targets = []
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, ast.AugAssign | ast.AnnAssign | ast.For | ast.comprehension):
                targets = [node.target]
            for t in targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name) and n.id in helpers:
                        out.append(f"{path.name}:{n.lineno} {fn.name}() rebinds helper {n.id}()")
    return out


def test_tieout_tools_never_rebind_their_local_helpers():
    bad = [x for f in ("tieout.py", "tieout_reports.py") if (TOOLS / f).exists() for x in _rebound_helpers(TOOLS / f)]
    assert not bad, bad
