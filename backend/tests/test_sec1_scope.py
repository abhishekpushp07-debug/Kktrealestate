"""SEC1 (P15 WPF2b, REQ-1723/1724): the website routes the probe proved open now check the person's project scope right
after the record is loaded and before any write or answer. The live proof (one-, two-, all-project people × in / out of
scope, and in-scope answers equal before vs after): tools/lab/sec1_lab.py, memory/qa/phaseSEC/sec1_report.md."""

import inspect

from routers import cms, construction, demand_register, files, messaging, support, visits, waivers

WRITES = {
    construction.assign_plan: "ensure_project_access(user, body.project_id)",
    visits.erp_create: "ensure_project_access(user, body.project_id)",
    support.create_notice: "ensure_project_access(user, pid)",
}
READS = {
    waivers.credit_note_pdf: 'ensure_project_access(user, w["project_id"])',
    waivers.waiver_register: "ensure_project_access(user, project_id)",
    visits.erp_availability: "ensure_project_access(user, project_id)",
    construction.upcoming_dues: "ensure_project_access(user, project_id)",
    messaging.reminder_log: "ensure_project_access(user, project_id)",
    demand_register.calendar: "ensure_project_access(user, project_id)",
    files.list_files: "ensure_project_access(user, pid)",
    cms.list_items: "ensure_project_access(user, project_id)",
}


def _src(fn):
    return inspect.getsource(inspect.unwrap(fn))


def test_each_fixed_write_checks_the_scope_before_it_writes():
    for fn, check in WRITES.items():
        s = _src(fn)
        assert check in s, fn.__name__
        first_write = min(i for i in (s.find(".insert_one("), s.find(".update_one("), s.find("write_audit(")) if i >= 0)
        assert s.index(check) < first_write, fn.__name__


def test_each_fixed_read_checks_the_scope_before_it_answers():
    for fn, check in READS.items():
        s = _src(fn)
        assert check in s, fn.__name__
        assert s.index(check) < s.index("return"), fn.__name__


def test_unfiltered_lists_keep_only_the_persons_projects():
    for fn in (construction.upcoming_dues, messaging.reminder_log):
        assert "project_scope_filter(user)" in _src(fn), fn.__name__
    for fn in (files.list_files, cms.list_items):  # company-level rows (no project) stay visible
        assert '[*(user.get("project_scope") or []), None]' in _src(fn), fn.__name__
