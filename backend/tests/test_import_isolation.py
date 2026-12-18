"""Every production module imports cleanly on its own in a fresh interpreter (no import-time cycles), in random order."""

import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"tests", "e1_tests", "tools", "load", "loadtest", "docs", "__pycache__", "assets"}


def _modules() -> list[str]:
    out = []
    for p in BACKEND.rglob("*.py"):
        rel = p.relative_to(BACKEND)
        if rel.parts[0] in SKIP_DIRS or any(part.startswith(".") for part in rel.parts):
            continue
        if len(rel.parts) > 1 and not (BACKEND / rel.parts[0] / "__init__.py").exists():
            continue
        name = ".".join(rel.with_suffix("").parts)
        out.append(name.removesuffix(".__init__"))
    return sorted(out)


def _import(mod: str) -> tuple[str, int, str]:
    r = subprocess.run(
        [sys.executable, "-c", f"import {mod}"], cwd=BACKEND, capture_output=True, text=True, timeout=120, check=False
    )
    return mod, r.returncode, (r.stderr or "")[-600:]


def test_every_module_imports_alone_in_random_order():
    mods = _modules()
    assert len(mods) > 100, mods
    seed = int(os.environ.get("IMPORT_ORDER_SEED") or random.SystemRandom().randrange(1 << 30))
    random.Random(seed).shuffle(mods)
    with ThreadPoolExecutor(4) as ex:
        bad = [(m, err) for m, rc, err in ex.map(_import, mods) if rc != 0]
    assert not bad, f"seed={seed}: " + "\n\n".join(f"{m}:\n{e}" for m, e in bad)
