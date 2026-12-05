# D5 gate: reseed CONFIRM_REQUIRED on preview (never sends confirm=RESEED), hard_guard unit checks, DEMO_ONLY registry
import asyncio, os, sys
import httpx, pytest

sys.path.insert(0, "/app/backend")


def _env(path, key):
    for l in open(path):
        if l.startswith(key + "="):
            return l.split("=", 1)[1].strip().strip('"')


PUB = _env("/app/frontend/.env", "REACT_APP_BACKEND_URL").rstrip("/") + "/api"


@pytest.fixture(scope="module")
def admin():
    r = httpx.post(f"{PUB}/auth/login", json={"email": "admin@kkt.in", "password": _env("/app/backend/.env", "DEMO_PASSWORD")}, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.mark.parametrize("body", [{"confirm": "reseed"}, {"confirm": "NO"}, {"confirm": ""}])
def test_reseed_wrong_confirm_400(admin, body):
    assert body.get("confirm") != "RESEED"
    r = httpx.post(f"{PUB}/admin/reseed", json=body, headers=admin, timeout=30)
    assert r.status_code == 400, r.text
    assert "CONFIRM_REQUIRED" in r.text


def test_demo_only_registered():
    from errors import ERRORS as ERROR_CODES
    assert ERROR_CODES["DEMO_ONLY"] == (403,)


@pytest.fixture
def dr(monkeypatch):
    import routers.demo_refresh as dr
    import services.owner_bootstrap as ob
    seen = set()
    monkeypatch.setattr(ob, "_SEEN_HOSTS", seen)
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")

    async def marked():
        return True
    monkeypatch.setattr(dr, "demo_marked", marked)
    return dr, seen


def test_hard_guard_empty(dr):
    m, _ = dr
    assert "refused" in asyncio.run(m.hard_guard())


def test_hard_guard_prod_host(dr):
    m, seen = dr
    seen.update({"x.preview.emergentagent.com", "kkt.billpe.com"})
    assert "refused" in asyncio.run(m.hard_guard())


def test_hard_guard_ok(dr):
    m, seen = dr
    seen.add("x.preview.emergentagent.com")
    assert asyncio.run(m.hard_guard()) is None


def test_hard_guard_prod_erp_url(dr, monkeypatch):
    m, seen = dr
    seen.add("x.preview.emergentagent.com")
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://kkt.billpe.com")
    assert "refused" in asyncio.run(m.hard_guard())


def test_hard_guard_unmarked_db(dr, monkeypatch):
    m, seen = dr
    seen.add("x.preview.emergentagent.com")

    async def no():
        return False
    monkeypatch.setattr(m, "demo_marked", no)
    assert "refused" in asyncio.run(m.hard_guard())


def test_demo_only_http_matches_registry(dr):
    # A 403 DEMO_ONLY raised via ApiError, rendered through a FastAPI app with the project handlers, must match the registry
    from errors import ERRORS as ERROR_CODES
    from utils import ApiError
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    import server
    app = FastAPI()
    for k, h in server.app.exception_handlers.items():
        app.add_exception_handler(k, h)

    @app.get("/x")
    async def x():
        raise ApiError(403, "Reseed is only for the preview demo", "DEMO_ONLY")
    r = TestClient(app).get("/x")
    assert r.status_code in ERROR_CODES["DEMO_ONLY"]
    assert "DEMO_ONLY" in r.text
