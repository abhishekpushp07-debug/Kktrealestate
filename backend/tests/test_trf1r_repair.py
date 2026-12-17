"""TRF1R: the one-time repair of booking flat displays (live proof: tools/lab/trf1r_lab.py + trf1r_go.sh)."""

from services.flat_display import stale


def test_stale_sets_only_differing_display_fields():
    snap = {
        "flat_number": "C-1102",
        "floor": 11,
        "flat_type_code": "3BHK",
        "saleable_sqft": 1500,
        "price_paise": 1,
        "price": 5,
    }
    f = {"flat_number": "C-1103", "floor": 11, "flat_type_code": "2BHK", "saleable_sqft": 1200, "price_paise": 9}
    assert stale(snap, f) == {
        "flat_snapshot.flat_number": "C-1103",
        "flat_snapshot.flat_type_code": "2BHK",
        "flat_snapshot.saleable_sqft": 1200,
    }


def test_stale_leaves_equal_and_missing_fields():
    f = {"flat_number": "A-102", "floor": 1, "super_builtup_sqft": 900}
    assert stale({"flat_number": "A-102", "floor": 1}, f) == {}
    assert stale({}, f) == {}


def test_repair_is_a_one_time_startup_step():
    import server

    assert "trf1r_flat_display" in server.ONE_TIME_STEPS
