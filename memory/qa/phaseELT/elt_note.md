# Pocket ELT (tests only): the Emergency Lock test modules run alone

**Why.** `tests/test_el1_emergency_lock.py` (and `test_el2_screens.py`, which reuses its fixture) lock the shared KKT
company from a module fixture: a lock bumps every KKT user's session epoch, and the fixture restores the epochs only
at module end. With two workers on one test DB (the pytest.ini default `-n 2 --dist loadscope`, one session), the
other worker's sessions ended mid-run (SESSION_ENDED / 401). Found during STP (see `phaseSTP/stp_report.md`).
The other candidates were checked: `test_el1r2_lock_race.py` uses a fake DB; `test_oa1/oa2`, `test_permission_matrix`
call `/unlink` / `/panic` only without a valid device key; `test_b3_staff` bumps only its own staff user's epoch.

**Change.** `tests/conftest.py`: a module whose `pytestmark` is `load_sensitive` now holds the existing exclusive
cross-worker flock from its first fixture to its last teardown (`_load_sensitive_module`; drains after-commit work
first); per-test and module-fixture shared locks are skipped while it is held (no self-deadlock). Both EL modules carry
`pytestmark = pytest.mark.load_sensitive`. `pytest.ini` marker text updated. No product code, no assertion changed.

**Proof** (same mode as the failing runs: one session, `-n 2 --dist loadscope`, private server, test DB copied from
preview; selection = EL1 + EL2 + the 10 modules that failed in the STP run):

| Tree | Result |
|---|---|
| main 8039f63 (before) | 26 failed, 4 errors, 51 passed — SESSION_ENDED / 401 in `test_kkt_erp`, `phase3i`, `booking_page`, … |
| elt (after) | **81 passed, 0 failed** |
| elt, serial `-n 0` (EL1 + EL2 + b2) | 24 passed (no lock deadlock) |

**Full suite.** Not run standalone, by decision: its full-suite proof is the R12 gate.
