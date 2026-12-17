"""F-42 gate (REQ-67…73): every action × every surface on the private test copy; the grid is saved for the record."""

import os

import pytest
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB
from tools import connection_matrix as cm

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "memory", "qa", "phase2", "connection_matrix.md")


@pytest.mark.load_sensitive  # company-wide surfaces (Home, Roznamcha, cheque register) must only move by this action
def test_connection_matrix_all_green(admin_headers):
    cells = cm.run(
        BASE,
        admin_headers,
        (os.environ.get("MATRIX_ONLY") or None) and os.environ["MATRIX_ONLY"].split(","),
        db=MongoClient(os.environ["MONGO_URL"])[TEST_DB],
    )
    if not os.environ.get("MATRIX_ONLY"):
        with open(OUT, "w") as fh:
            fh.write(cm.report(cells))
    # FLK1: a company-wide surface can move by ANOTHER test's write (its async tail) inside this action's window. Such an
    # action is measured again in a fresh window (up to twice); a red that is this action's own stays red every time.
    for _ in range(2):
        again = sorted({a for a, _s, st, *_ in cells if st == "red"})
        if not again:
            break
        redo = {
            (c[0], c[1]): c
            for c in cm.run(BASE, admin_headers, again, db=MongoClient(os.environ["MONGO_URL"])[TEST_DB])
        }
        cells = [redo.get((c[0], c[1]), c) if c[0] in again else c for c in cells]
    reds = [f"{a} × {s}: {'; '.join(bad)}" for a, s, st, _t, _b, _a, bad in cells if st == "red"]
    assert not reds, "\n".join(reds)
