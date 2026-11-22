import pytest
from _r1 import book, TA
@pytest.mark.parametrize("preset", ["finance","inventory","project","company","customer"])
@pytest.mark.parametrize("fmt", ["pdf","xlsx"])
def test_book(api, preset, fmt):
    f = {"towers":[TA]} if preset == "customer" else {}
    meta = api.get("/universal/meta").json()["presets"][preset]
    j, data, _ = book(api, {"preset": preset, "format": fmt, "filters": f}, limit=240)
    assert j["sections"] == [s for s in j["sections"] if s in meta["sections"]] and set(j["sections"]) == set(meta["sections"])
    assert data[:4] == (b"%PDF" if fmt == "pdf" else b"PK\x03\x04")
