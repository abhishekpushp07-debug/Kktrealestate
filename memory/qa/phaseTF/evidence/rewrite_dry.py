#!/usr/bin/env python3
"""TF rewrite: every real preview slug literal in the tracked test folders → the shared helper / the environment."""

import re
import sys
from pathlib import Path

A = Path("/root/tf/wrap/dry")
U = '"https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com"'
H = '"flat-ledger-11.preview.emergentagent.com"'
EH = '"flat-ledger-11.emergent.host"'
API = '"https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com/api"'
done = []


def edit(rel, subs, names=(), env=False):
    p = A / rel
    s = o = p.read_text()
    for a, b in subs:
        if isinstance(a, re.Pattern):
            s, n = a.subn(b, s)
        else:
            n = s.count(a)
            s = s.replace(a, b)
        if not n:
            sys.exit(f"no match in {rel}: {a}")
    if names or env:
        imp = "from tests.sample_hosts import " + ", ".join(
            sorted(set(names) | ({"running_preview_url"} if env else set()))
        )
        lines = s.split("\n")
        last = max(
            i
            for i, ln in enumerate(lines[:80])
            if re.match(r"(import |from \S+ import )", ln)
        )
        while lines[last].rstrip().endswith(("(", ",")) or (
            lines[last].count("(") > lines[last].count(")")
        ):
            last += 1
            while not lines[last].startswith(")"):
                last += 1
        lines.insert(
            last + 1,
            imp
            + (
                "  # noqa: E402" if "noqa: E402" in "\n".join(lines[: last + 1]) else ""
            ),
        )
        s = "\n".join(lines)
    if s != o:
        p.write_text(s)
        done.append(rel)


BASEURL = re.compile(
    r'BASE_URL = os\.environ\.get\("REACT_APP_BACKEND_URL", "https://owner-pulse--9wex5o8j\.preview\.emergentagent\.com"\)\.rstrip\(\n\s*"/"\n\)'
)
for f in (
    "test_kkt_erp",
    "test_phase_11b",
    "test_phase_1_5",
    "test_phase_8b",
    "test_phase_c_refocus",
):
    edit(
        f"backend/tests/{f}.py",
        [
            (
                BASEURL,
                'BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")  # conftest sets it',
            )
        ],
    )
for f in (
    "test_b4_backup",
    "test_dr_off",
    "test_phase3sb",
    "test_phase3sb_review",
    "test_prod_seed",
    "test_first_launch",
):
    edit(f"backend/tests/{f}.py", [(U, "PREVIEW_URL")], ["PREVIEW_URL"])
edit(
    "backend/tests/test_publish_hold.py",
    [(f"PREVIEW = {U}", "PREVIEW = PREVIEW_URL")],
    ["PREVIEW_URL"],
)
edit("backend/tests/test_cors_matcher.py",
     [('RAW = "https://billpe.com, https://www.billpe.com,https://*.emergent.host,https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com"',
       'RAW = f"https://billpe.com, https://www.billpe.com,https://*.emergent.host,{PREVIEW_URL}"'), (U, "PREVIEW_URL")],
     ["PREVIEW_URL"])  # fmt: skip
edit("backend/tests/test_round3.py", [(U, "PREVIEW_URL"), (H, "PREVIEW_HOST"), (EH, "EMERGENT_HOST")],
     ["PREVIEW_URL", "PREVIEW_HOST", "EMERGENT_HOST"])  # fmt: skip
edit(
    "backend/e1_tests/test_d5_hard_guard_gate.py", [(U, "PREVIEW_URL")], ["PREVIEW_URL"]
)
edit(
    "backend/e1_tests/test_d6_apex_www_same_site.py",
    [(H, "PREVIEW_HOST")],
    ["PREVIEW_HOST"],
)
edit(
    "backend/e1_tests/test_tscheck_3v_storage_files.py",
    [(f"PUBLIC = {API}", 'PUBLIC = running_preview_url() + "/api"')],
    env=True,
)
edit(
    "backend/e1_tests/test_tscheck_b3_session_end.py",
    [(f"PUB = {API}", 'PUB = running_preview_url() + "/api"')],
    env=True,
)
edit("backend/e1_tests/test_tscheck_rc2_host_spoof.py",
     [(f"PREVIEW = {API}", 'PREVIEW = running_preview_url() + "/api"'),
      ('p = "flat-ledger-11--18pq6xp9.preview.emergentagent.com"', "p = PREVIEW_HOST")], ["PREVIEW_HOST"], env=True)  # fmt: skip
PATHFIX = "sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tests/preview_url.py\nfrom preview_url import preview_base  # noqa: E402\n\n"
for d in ("e2e_3d", "e2e_3d1", "e2e_3d2", "e2e_3t"):
    edit(f"tests/{d}/h.py", [("import asyncio, os, json, sys\n", "import asyncio, os, json, sys\nfrom pathlib import Path\n"),
                            (f"\nBASE = {U[:-1]}\"\n", "\n" + PATHFIX + "BASE = preview_base()\n")])  # fmt: skip
for n in ("", "2", "3", "4"):
    p = f"tests/kkt2a/explore{n}.py"
    edit(
        p,
        [
            (
                f"B = {API}",
                "import sys\nfrom pathlib import Path\n\n"
                + PATHFIX
                + 'B = preview_base() + "/api"',
            )
        ],
    )
print(len(done), "files"), print("\n".join(done))
