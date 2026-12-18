"""URL1 cross-tree twin (lab, no DB: MONGO_URL points at a closed port): build the 4 links with the test's own builders
on the tree given in argv[1] (its tests/ must hold url1's test_url1_links.py) for each value, print JSON. Run on phase-release-12.2.1's tree and on url1's, then diff."""

import asyncio
import json
import os
import sys

tree = sys.argv[1]
sys.path.insert(0, f"{tree}/backend")
os.chdir(f"{tree}/backend")
from _pytest.monkeypatch import MonkeyPatch  # noqa: E402

import tests.test_url1_links as T  # noqa: E402

assert T.R.__file__.startswith(f"{tree}/backend"), T.R.__file__
out = {}
for v in ["https://billpe.com", "https://billpe.com/", T.PREVIEW_URL + "/login", T.PREVIEW_URL + "/login/", None, "", "billpe.com"]:
    mp = MonkeyPatch()
    try:
        out[repr(v)] = asyncio.run(T.links(mp, v))
    finally:
        mp.undo()
print(json.dumps(out, indent=1))
