import json, re
from conftest import login
from _a1 import run, drill
def test_account_only_no_p5():
    c = login("accounts.ao@kkt.in")
    for code in ("FIN-1", "FIN-2", "FIN-3"):
        d = run(c, code); s = json.dumps(d)
        assert d["account_only"] is True
        assert '"p5"' not in s and '"P5"' not in s, code
        assert not re.search(r"\bP5\b", s), (code, re.findall(r".{50}\bP5\b.{40}", s)[:3])
    s = json.dumps(drill(c, "FIN-3", "band", "90+"))
    assert not re.search(r"\bP5\b", s), re.findall(r".{40}\bP5\b.{20}", s)[:2]
def test_admin_sees_both():
    d = run(login("admin@kkt.in"), "FIN-1")
    assert d["account_only"] is False and d["totals"]["p5"] > 0 and d["totals"]["account"] > 0
