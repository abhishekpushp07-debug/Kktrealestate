"""PDF1: the website PDF builders render in the shared BW1 worker; the parent's VOID watermark does not depend on history."""

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDERS = {
    "services/pdf_builders.py": (
        "build_receipt_pdf",
        "build_demand_pdf",
        "build_statement_pdf",
        "build_cost_sheet_pdf",
        "build_allotment_pdf",
    ),
    "services/documents.py": ("build_reminder_pdf", "build_schedule_pdf", "build_cancellation_pdf"),
}


def _calls(fn) -> list[str]:
    return [ast.unparse(n.func) for n in ast.walk(fn) if isinstance(n, ast.Call)]


def test_every_builder_renders_in_the_pool_not_on_the_loop():
    for f, names in BUILDERS.items():
        tree = ast.parse((ROOT / f).read_text())
        fns = {n.name: n for n in tree.body if isinstance(n, ast.AsyncFunctionDef)}
        for name in names:
            calls = _calls(fns[name])
            assert "_pool.run_ctx" in calls, name
            assert not any(c.endswith(".build") or c == "asyncio.to_thread" for c in calls), name


def test_the_void_watermark_is_the_same_before_and_after_a_pdf_build_in_the_process():
    code = (
        "from services import pdf as P\n"
        "d = P.BrandedDoc('T', {}, number='1', date='2026-01-01'); d.p('x'); src = d.build()\n"
        "import importlib, reportlab.pdfbase.pdfmetrics as m\n"
        "m._fonts.clear(); importlib.reload(m)\n"
        "a = P.watermark(src, 'VOID', 'f')\n"
        "d2 = P.BrandedDoc('T', {}, number='1', date='2026-01-01'); d2.p('x'); d2.build()\n"
        "b = P.watermark(src, 'VOID', 'f')\n"
        "print(a == b, len(a))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert out.split()[0] == "True", out


def test_a_worker_killed_while_idle_does_not_wedge_the_pool():
    import asyncio
    import os
    import signal

    from reports_powerful import export_pool as P

    async def go():
        first = await P.run(os.getpid)
        os.kill(first, signal.SIGKILL)  # idle: blocked on the task queue, holding its lock
        await asyncio.sleep(0.5)
        return first, await asyncio.wait_for(P.run(os.getpid), 30)

    P.shutdown(5)
    try:
        first, second = asyncio.run(go())
    finally:
        P.shutdown(5)
    assert second != first
