# ruff: noqa: F403, F405
from _b1 import *
def test_powerful_sections_gating():
    a=admin().get("/powerful/sections"); assert a.status_code==200
    assert len(a.json().get("sections",a.json()))==6, a.text[:300]
    c=admin(); role,email=make_role_user(c,["reports.project_statement.view"],"hub")
    s=ulogin(email).get("/powerful/sections").json(); s=s.get("sections",s)
    assert 0<len(s)<6, s
    assert ulogin(email).get("/reports/outstanding").status_code in (403,404)
