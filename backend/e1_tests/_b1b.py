# ruff: noqa: F403, F405
from _b1 import *
from conftest import SGH

PW = {"FIN-1": "fin", "FIN-2": "fin", "FIN-3": "fin", "FIN-4": "fin", "FIN-5": "fin", "PRJ-1": "prj", "PRJ-4": "prj"}


def pw_run(c, code):
    return c.post(f"/powerful/{PW[code]}/{code}", json={"filters": {}}, timeout=180).status_code


def pw_drill(c, code):
    return c.post(f"/powerful/{PW[code]}/{code}/drill", json={"filters": {}, "by": "all"}, timeout=180).status_code


def pw_export(c, code):
    return c.post(f"/powerful/{PW[code]}/{code}/export/xlsx", json={"filters": {}}, timeout=240).status_code


def classic(c, key):
    return c.get(f"/reports/v3/{key}", params={"page_size": 5}, timeout=180).status_code


def classic_export(c, key):
    return c.get(f"/reports/v3/{key}/export.xlsx", timeout=240).status_code


def old_project_statement(c):
    return c.get("/reports/project-statement", params={"project_id": SGH}, timeout=180).status_code


def universal(c):
    return c.get("/universal/meta", timeout=60).status_code


def audits(c, rid):
    j = c.get("/audit-logs", params={"entity_id": rid, "limit": 50}).json()
    items = j.get("items", j if isinstance(j, list) else [])
    return [a for a in items if a.get("action") == "role.section_access"]
