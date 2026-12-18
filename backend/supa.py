"""3SB: Supabase Storage — every uploaded picture and PDF / document. Records, text and database backups stay with Emergent.
The service-role key lives only here (backend env); browsers get short-lived signed upload / view URLs. Pooled httpx
clients, per-call timeouts inside the request time, retries with backoff; unreachable → STORAGE_UNAVAILABLE (503),
never a silent write elsewhere. Tests point KKT_SUPABASE_URL at tools/fake_supabase.py (real-write guard below)."""

import asyncio
import contextvars
import hashlib
import logging
import os
import re
import time
from datetime import UTC, datetime
from urllib.parse import quote, urlparse

import httpx

from utils import ApiError

log = logging.getLogger("kkt.supabase")
PREFIX = "sb:"
KYC_KINDS = ("kyc_pan", "kyc_aadhaar", "kyc_other", "kyc")
COMPANY = contextvars.ContextVar("storage_company", default=None)  # set per request by deps.get_current_user
TUS_MIN = 6 * 1024 * 1024
IMAGE_MIMES = ["image/jpeg", "image/png", "image/webp", "image/heic", "image/svg+xml", "image/x-icon", "image/gif"]
DOC_MIMES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/msword",
    "application/vnd.ms-excel",
    "video/mp4",
    "text/csv",
    "text/plain",
    "application/gzip",  # 3V-A: the second backup copy ({env}/_backups/)
    "application/json",  # and its manifest
]
KYC_MIMES = ["application/pdf", "image/jpeg", "image/png", "image/heic", "image/webp"]


def file_limit() -> int:
    """Per-file limit of the Supabase plan (free plan 50 MB)."""
    return int(float(os.environ.get("SUPABASE_FILE_LIMIT_MB") or 50) * 1024 * 1024)


def plan_gb() -> tuple[float, str]:
    """B4: SUPABASE_PLAN_GB wins; else production's own project is Pro (100 GB), preview the free plan (1 GB)."""
    if v := (os.environ.get("SUPABASE_PLAN_GB") or "").strip():
        return float(v), "set by SUPABASE_PLAN_GB"
    return (
        (100.0, "default for production") if env_name() == "prod" else (1.0, f"default for {env_name() or 'preview'}")
    )


def plan_bytes() -> int:
    return int(plan_gb()[0] * 1024**3)


def buckets() -> dict:
    lim = file_limit()
    return {
        "kkt-media": {"mimes": IMAGE_MIMES, "limit": lim},
        "kkt-docs": {"mimes": DOC_MIMES, "limit": lim},
        "kkt-kyc": {"mimes": KYC_MIMES, "limit": min(lim, 10 * 1024 * 1024)},
    }


class Unavailable(ApiError):
    def __init__(self, why: str = ""):
        super().__init__(
            503, "Storage unavailable — try again", "STORAGE_UNAVAILABLE", {"why": why[:200]} if why else None
        )


class Rejected(ApiError):
    def __init__(self, status: int, text: str):
        self.status, self.text = status, text
        super().__init__(
            413 if status == 413 or "size" in text.lower() else 422,
            "Storage refused the file (type or size)",
            "STORAGE_REJECTED",
        )


def _cfg() -> tuple[str, str]:
    url = (os.environ.get("KKT_SUPABASE_URL") or os.environ.get("SUPABASE_URL") or "").strip().rstrip("/")
    key = (os.environ.get("KKT_SUPABASE_KEY") or os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
    return url, key


def project_ref() -> str:
    return (urlparse(_cfg()[0]).hostname or "").split(".")[0].lower()


def dormant() -> bool:
    """D1: a prod-folder process still holding the PREVIEW project's keys (first publish copies .env) stays on Emergent
    storage — no smoke, buckets, migration or writes — until the live keys are set in Manage Publishes → Secrets."""
    ref = (os.environ.get("SUPABASE_PREVIEW_PROJECT_REF") or "").strip().lower()
    return bool(ref) and env_name() == "prod" and project_ref() == ref


_HOST = {"match": False, "mismatch": None, "how": None, "at": None}  # D4: process-local, never from a (copied) database
_FOREIGN_LOG: dict[str, float] = {}  # foreign host → last warning time (rate-limited log after verification)
_INTERNAL = re.compile(r"^(localhost|127\.0\.0\.1|\d+\.\d+\.\d+\.\d+|[^.]+|.+\.(svc|local|internal|cluster\.local))$")
HEALTH_PATHS = ("/api/health", "/api/ready", "/api/live", "/health", "/healthz", "/readyz")


def expected_host() -> str:
    return (urlparse((os.environ.get("ERP_PUBLIC_URL") or "").strip()).hostname or "").lower()


def same_site(a: str, b: str) -> bool:
    """D6: apex and www of one host are the same site (billpe.com ≡ www.billpe.com) — nothing else."""
    return bool(a and b) and a.removeprefix("www.") == b.removeprefix("www.")


def _verified(how: str) -> None:
    if not _HOST["match"]:
        _HOST.update(how=how, at=datetime.now(UTC).isoformat())
        log.info("[3SB] site verified (%s)", how)
    _HOST["match"], _HOST["mismatch"] = True, None


def note_host(host: str, path: str = "", via: str = "staff request on host") -> None:
    """D4: called ONLY for authenticated staff requests (deps.get_current_user). The first one on ERP_PUBLIC_URL's own site
    verifies this process (and clears any red diagnostic); before that a foreign host only sets the diagnostic; after it
    a foreign host is logged (rate-limited) and changes nothing. Probes and internal hosts never count."""
    host = (host or "").split(",")[0].strip().split(":")[0].lower()
    if not host or path in HEALTH_PATHS or _INTERNAL.match(host):
        return
    if same_site(host, expected_host()):
        _verified(via)
    elif not _HOST["match"]:
        _HOST["mismatch"] = host
    elif time.monotonic() - _FOREIGN_LOG.get(host, -1e9) > 600:
        _FOREIGN_LOG[host] = time.monotonic()
        log.warning("[3SB] authenticated request on %s, not %s — ignored (already verified)", host, expected_host())


def _assume_real() -> bool:
    """Test backends only: treat the local fake like a real project, so the host proof is exercised end to end."""
    return os.environ.get("KKT_ROLE") == "test" and os.environ.get("KKT_SUPABASE_ASSUME_REAL") == "1"


def host_ok() -> bool:
    """A local fake Supabase (dev / test servers, no real files at stake) needs no host proof."""
    return (not is_real() and not _assume_real()) or _HOST["match"]


_PROOF = {"failed_at": -1e9, "error": None, "tried_at": None}
SERVING = {"on": False}  # set by infra.ObservabilityMiddleware on the first request this process handles
_PROOF_LOCK = __import__("threading").Lock()
PROOF_PATH = "/api/health/host-proof"


def self_verify_sync(timeout: float = 5.0, every: float = 10.0) -> bool:
    """3V-D r1 (no dormancy): prove, without waiting for a staff request, that ERP_PUBLIC_URL reaches a copy of THIS
    deployment. A one-time nonce goes into this process's own database, then GET {ERP_PUBLIC_URL}/api/health/host-proof
    asks whichever copy answers there whether its database holds that nonce. Live copies share the live database → yes.
    A fork (its own copied database, copied .env) asks the real site, which has never seen the fork's nonce → no, and the
    fork stays on Emergent storage. Concurrent callers share one attempt; a failure is retried at most every 10 s."""
    import secrets

    import requests

    if host_ok():
        return True
    u = urlparse((os.environ.get("ERP_PUBLIC_URL") or "").strip())
    if not (u.scheme and u.hostname) or not _cfg()[0] or dormant():
        return False
    with _PROOF_LOCK:
        if host_ok():
            return True
        if (
            time.monotonic() - _PROOF["failed_at"] < every
        ):  # a rightful request retries after 1 s, background after 10 s
            return False
        from storage import _db

        d, nonce = _db(), secrets.token_hex(16)
        d.host_proofs.insert_one({"nonce": nonce, "created_at": datetime.now(UTC).isoformat()})
        ok, err = False, None
        _PROOF["tried_at"] = datetime.now(UTC).isoformat()
        try:
            r = requests.get(f"{u.scheme}://{u.netloc}{PROOF_PATH}", params={"n": nonce}, timeout=timeout)
            ok = r.status_code == 200 and r.json().get("ok") is True
            if not ok:
                err = "answered by another deployment" if r.status_code == 200 else f"HTTP {r.status_code}"
        except Exception as e:  # noqa: BLE001 — not reachable (cold start, no hairpin egress, DNS, proxy): retried
            err = f"{u.netloc} not reachable from here ({type(e).__name__})"
        finally:
            d.host_proofs.delete_one({"nonce": nonce})
        if ok:
            _verified(f"self-check via {u.netloc}")
        else:
            # R2: a failure before this process has answered any request (not listening yet) is "not yet proven" —
            # it must not hold the next real request back for the retry window
            _PROOF.update(error=err, **({"failed_at": time.monotonic()} if SERVING["on"] else {}))
            log.info(
                "[3SB] host self-check failed: %s (a staff / portal / signed-link request on the host still verifies)",
                err,
            )
        return ok


def routing_how() -> dict:
    """System Health → Storage: how routing came on, or why it is off (3V-D r2)."""
    url, key = _cfg()
    if routing_on():
        return {"on": True, "via": _HOST["how"] or "local test storage (no host proof needed)", "at": _HOST["at"]}
    why = (
        "no Supabase keys"
        if not (url and key)
        else "live process still holds the preview project's keys (D1)"
        if dormant()
        else "media folder unknown (ERP_PUBLIC_URL)"
        if env_name() is None
        else f"waiting for the host proof — self-check: {_PROOF['error'] or 'not tried yet'}; "
        f"or a staff / portal / signed-link request on {expected_host() or 'ERP_PUBLIC_URL'}"
        if not host_ok()
        else "bucket check not finished"
    )
    out = {"on": False, "reason": why, "self_check_error": _PROOF["error"], "self_check_at": _PROOF["tried_at"]}
    return out | ({"via": _HOST["how"], "at": _HOST["at"]} if _HOST["match"] else {})


async def self_verify(timeout: float = 5.0, every: float = 10.0) -> bool:
    return host_ok() or await asyncio.to_thread(self_verify_sync, timeout, every)


def _wakeable() -> bool:
    url, key = _cfg()
    return bool(url and key) and not dormant()


def host_mismatch() -> tuple[str, str] | None:
    return (expected_host(), _HOST["mismatch"]) if _HOST["mismatch"] and not _HOST["match"] else None


def active() -> bool:
    url, key = _cfg()
    return bool(url and key) and not dormant() and host_ok()


_ready = {"buckets": False}


def routing_on() -> bool:
    """New uploads go to Supabase only once the keys exist AND this process has verified the three private buckets."""
    return active() and _ready["buckets"] and env_name() is not None


def is_real() -> bool:
    host = urlparse(_cfg()[0]).hostname or ""
    return host not in ("127.0.0.1", "localhost", "")


def env_name() -> str | None:
    """Media folder from the deployment's own public URL (ERP_PUBLIC_URL has separate test / live values):
    a preview.emergentagent.com or localhost host → preview, any other host → prod. No usable host → None: the folder
    is not positively known, so nothing routes to Supabase (preview and live share one project)."""
    host = (urlparse((os.environ.get("ERP_PUBLIC_URL") or "").strip()).hostname or "").lower()
    if not host:
        return None
    return "preview" if "preview.emergentagent.com" in host or host in ("localhost", "127.0.0.1") else "prod"


def _guard(size: int):
    """With KKT_STORAGE_GUARD=1 (test suite / QA tools) nothing reaches the real Supabase project — except one ≤ 1 KB
    smoke when KKT_SUPABASE_SMOKE=1 is set explicitly."""
    if is_real() and os.environ.get("KKT_STORAGE_GUARD") == "1":
        if not (os.environ.get("KKT_SUPABASE_SMOKE") == "1" and size <= 1024):
            raise RuntimeError("REAL_SUPABASE_FORBIDDEN: tests and QA tools must use the fake Supabase server")


# ---- keys / paths -------------------------------------------------------------------------------------------------
def key(bucket: str, path: str) -> str:
    return f"{PREFIX}{bucket}/{path}"


def split(k: str) -> tuple[str, str]:
    b, _, p = k[len(PREFIX) :].partition("/")
    return b, p


def bucket_for(kind: str | None, mime: str) -> str:
    if (kind or "") in KYC_KINDS:
        return "kkt-kyc"
    return "kkt-media" if (mime or "").startswith("image/") else "kkt-docs"


def kind_dir(kind: str | None, mime: str) -> str:
    if (kind or "") in KYC_KINDS:
        return "kyc"
    return "photo" if (mime or "").startswith("image/") else "document"


def object_path(company: str | None, kind: str, sha: str, ext: str, when: datetime | None = None) -> str:
    if env_name() is None:
        raise Unavailable("media folder unknown: ERP_PUBLIC_URL is not set")
    w = when or datetime.now(UTC)
    ext = (ext or "bin").lstrip(".").lower()
    company = company or __import__("core.company_scope", fromlist=["x"]).COMPANY.get()  # MC1c: jobs / portal too
    return f"{env_name()}/{company or 'shared'}/{kind}/{w:%Y}/{w:%m}/{sha}.{ext}"


# ---- HTTP ---------------------------------------------------------------------------------------------------------
_clients: dict = {}
_LIMITS = httpx.Limits(max_connections=40, max_keepalive_connections=20, keepalive_expiry=120)
WARM_EVERY_S = 90  # Q-126: keep one warm HTTP/2 connection so the first Test storage / file open pays no TLS set-up


async def warm() -> bool:
    """Open (or keep) the pooled connection to the Supabase host. Sends no key and touches no storage — a bare GET on
    the API root; any answer (even 401/404) leaves a live TLS + HTTP/2 connection in the pool."""
    url = _cfg()[0]
    if not url:
        return False
    try:
        await _aclient().get(f"{url}/storage/v1/version", timeout=httpx.Timeout(5.0))
        return True
    except Exception as e:  # noqa: BLE001 — warming is best-effort
        log.info("[3SB] warm-up not answered: %s", type(e).__name__)
        return False


async def keep_warm() -> None:
    while True:
        await warm()
        await asyncio.sleep(WARM_EVERY_S)


def _headers(extra: dict | None = None) -> dict:
    k = _cfg()[1]
    return {"apikey": k, "Authorization": f"Bearer {k}", **(extra or {})}


def _aclient() -> httpx.AsyncClient:
    loop = asyncio.get_running_loop()
    c = _clients.get(id(loop))
    if c is None or c.is_closed:
        c = _clients[id(loop)] = httpx.AsyncClient(limits=_LIMITS, http2=True)  # keep-alive, one TLS per connection
    return c


def _sclient() -> httpx.Client:
    c = _clients.get("sync")
    if c is None or c.is_closed:
        c = _clients["sync"] = httpx.Client(limits=_LIMITS, http2=True)
    return c


def _url(p: str) -> str:
    return f"{_cfg()[0]}/storage/v1{p}"


def _q(path: str) -> str:
    return quote(path, safe="/")


def _timeout(size: int = 0) -> httpx.Timeout:
    return httpx.Timeout(connect=3.0, read=10.0 + size / (2 * 1024 * 1024), write=10.0 + size / (1024 * 1024), pool=3.0)


TRIES = 4
MAX_WAIT_S = 8.0  # one Retry-After is honoured up to this; the whole call stays bounded (≤ ~3 × 8 s)


def _wait(e: Exception, attempt: int) -> float:
    """Backoff 0.15 s × 3^n; a 429 waits what Retry-After asks (bounded), never less than the backoff."""
    base = 0.15 * 3**attempt
    r = getattr(e, "response", None)
    if r is not None and r.status_code == 429:
        try:
            return min(MAX_WAIT_S, max(base, float(r.headers.get("Retry-After") or 1)))
        except ValueError:
            return min(MAX_WAIT_S, max(base, 1.0))
    return base


def _missing(r: httpx.Response) -> bool:
    """Real Supabase answers a missing object with 400/422 + {"statusCode":"404","code":"NoSuchKey"}; a HEAD has no
    body to read, so a HEAD 400/422 is the same "not found"."""
    if r.status_code == 404:
        return True
    if r.status_code in (400, 422):
        if r.request.method == "HEAD":
            return True
        t = r.text.lower()
        return "not found" in t or "nosuchkey" in t or '"statuscode":"404"' in t.replace(" ", "")
    return False


def _check(r: httpx.Response, ok404: bool) -> httpx.Response | None:
    if _missing(r):
        if ok404:
            return None
        raise ApiError(404, "File not found in storage", "NOT_FOUND")
    if r.status_code in (400, 409, 413, 415, 422):
        raise Rejected(r.status_code, r.text)
    if r.status_code in (401, 403):
        raise Unavailable(f"auth {r.status_code}")
    r.raise_for_status()
    return r


async def req(method: str, p: str, *, ok404=False, size=0, headers=None, **kw) -> httpx.Response | None:
    if not active() and not (_wakeable() and await self_verify(every=1.0)):  # 3V-D r1: wake in-line, bounded
        raise Unavailable("not configured")
    last = None
    for attempt in range(TRIES):
        try:
            r = await _aclient().request(method, _url(p), headers=_headers(headers), timeout=_timeout(size), **kw)
            if r.status_code >= 500 or r.status_code == 429:
                raise httpx.HTTPStatusError(f"supabase {r.status_code}", request=r.request, response=r)
            return _check(r, ok404)
        except (httpx.TransportError, httpx.HTTPStatusError) as e:
            last = e
            log.warning("supabase %s %s transient (attempt %d): %s", method, p.split("?")[0], attempt + 1, e)
            if attempt < TRIES - 1:
                await asyncio.sleep(_wait(e, attempt))
    raise Unavailable(type(last).__name__)


def req_sync(method: str, p: str, *, ok404=False, size=0, headers=None, **kw) -> httpx.Response | None:
    if not active() and not (_wakeable() and self_verify_sync(every=1.0)):  # 3V-D r1: wake in-line, bounded
        raise Unavailable("not configured")
    last = None
    for attempt in range(TRIES):
        try:
            if "content" in kw and hasattr(kw["content"], "seek"):
                kw["content"].seek(0)
            r = _sclient().request(method, _url(p), headers=_headers(headers), timeout=_timeout(size), **kw)
            if r.status_code >= 500 or r.status_code == 429:
                raise httpx.HTTPStatusError(f"supabase {r.status_code}", request=r.request, response=r)
            return _check(r, ok404)
        except (httpx.TransportError, httpx.HTTPStatusError) as e:
            last = e
            log.warning("supabase %s transient (attempt %d): %s", method, attempt + 1, e)
            if attempt < TRIES - 1:
                time.sleep(_wait(e, attempt))
    raise Unavailable(type(last).__name__)


# ---- buckets ------------------------------------------------------------------------------------------------------
async def ensure_buckets() -> list[dict]:
    """Create the three private buckets (or bring their limits / MIME lists / privacy back to the policy)."""
    have = {b["id"]: b for b in (await req("GET", "/bucket")).json()}
    out = []
    for name, cfg in buckets().items():
        body = {"public": False, "file_size_limit": cfg["limit"], "allowed_mime_types": cfg["mimes"]}
        if name in have:
            await req("PUT", f"/bucket/{name}", json=body)
        else:
            try:
                await req("POST", "/bucket", json={"id": name, "name": name, **body})
            except Rejected as e:  # first boot: another worker created it a moment ago — that is success
                if e.status != 409 and "already exists" not in e.text.lower():
                    raise
                await req("PUT", f"/bucket/{name}", json=body)
        b = (await req("GET", f"/bucket/{name}")).json()
        out.append({"id": name, "public": bool(b.get("public")), "file_size_limit": b.get("file_size_limit")})
    _ready["buckets"] = all(not b["public"] for b in out) and len(out) == len(buckets())
    return out


async def ping() -> float:
    t0 = time.perf_counter()
    await req("GET", "/bucket")
    return round((time.perf_counter() - t0) * 1000, 1)


# ---- objects ------------------------------------------------------------------------------------------------------
class WrongFolder(ApiError):
    def __init__(self, path: str):
        super().__init__(403, f"A {env_name()} process may not touch {path.split('/', 1)[0]}/", "STORAGE_WRONG_FOLDER")


CROSS_READS: dict[str, int] = {}  # key → reads of a record stored under the other environment's folder (3V-B shows it)


def own_folder(path: str, write: bool = True) -> None:
    """Defence in depth, both ways (3V-C REQ-727): a process never writes, overwrites, deletes or lists under the
    other environment's folder. A READ (view / sign_view / get / stream / head) of an existing record there is allowed —
    never break a file a record points at — logged once per key and counted in CROSS_READS."""
    p, env = path.lstrip("/"), env_name()
    if not ((env != "prod" and p.startswith("prod")) or (env == "prod" and p.startswith("preview"))):
        return
    if write:
        raise WrongFolder(path)
    if p not in CROSS_READS:
        log.warning("[3V-C] %s process read a file under the other folder: %s", env, p)
    CROSS_READS[p] = CROSS_READS.get(p, 0) + 1


async def put(bucket: str, path: str, data: bytes, ctype: str) -> str:
    _guard(len(data))
    own_folder(path)
    await req(
        "POST",
        f"/object/{bucket}/{_q(path)}",
        size=len(data),
        content=data,
        headers={"Content-Type": ctype, "x-upsert": "true", "cache-control": "31536000"},
    )
    return key(bucket, path)


def put_sync(bucket: str, path: str, data: bytes, ctype: str) -> str:
    own_folder(path)
    _guard(len(data))
    req_sync(
        "POST",
        f"/object/{bucket}/{_q(path)}",
        size=len(data),
        content=data,
        headers={"Content-Type": ctype, "x-upsert": "true", "cache-control": "31536000"},
    )
    return key(bucket, path)


def put_file_sync(bucket: str, path: str, fileobj, ctype: str, size: int) -> str:
    own_folder(path)
    _guard(size)
    req_sync(
        "POST",
        f"/object/{bucket}/{_q(path)}",
        size=size,
        content=fileobj,
        headers={"Content-Type": ctype, "x-upsert": "true", "Content-Length": str(size), "cache-control": "31536000"},
    )
    return key(bucket, path)


async def head(bucket: str, path: str) -> dict | None:
    own_folder(path, write=False)
    r = await req("HEAD", f"/object/authenticated/{bucket}/{_q(path)}", ok404=True)
    if r is None:
        return None
    return {"size": int(r.headers.get("content-length") or 0), "content_type": r.headers.get("content-type", "")}


async def read_range(bucket: str, path: str, start: int, end: int) -> bytes:
    own_folder(path, write=False)
    r = await req("GET", f"/object/authenticated/{bucket}/{_q(path)}", headers={"Range": f"bytes={start}-{end}"})
    return r.content[: end - start + 1]


async def get(bucket: str, path: str) -> tuple[bytes, str]:
    own_folder(path, write=False)
    r = await req("GET", f"/object/authenticated/{bucket}/{_q(path)}", size=8 * 1024 * 1024)
    return r.content, r.headers.get("content-type", "application/octet-stream")


def get_sync(bucket: str, path: str) -> tuple[bytes, str]:
    own_folder(path, write=False)
    r = req_sync("GET", f"/object/authenticated/{bucket}/{_q(path)}", size=8 * 1024 * 1024)
    return r.content, r.headers.get("content-type", "application/octet-stream")


def iter_sync(bucket: str, path: str, chunk: int = 1 << 20):
    own_folder(path, write=False)
    if not active():
        raise Unavailable("not configured")
    try:
        with _sclient().stream(
            "GET", _url(f"/object/authenticated/{bucket}/{_q(path)}"), headers=_headers(), timeout=_timeout(64 << 20)
        ) as r:
            _check(r, False)
            yield from r.iter_bytes(chunk)
    except httpx.TransportError as e:
        raise Unavailable(type(e).__name__) from e


async def sha256_of(bucket: str, path: str) -> tuple[str, int]:
    """Stream the object and hash it (checksum verification; memory O(chunk))."""
    own_folder(path, write=False)
    if not active():
        raise Unavailable("not configured")
    h, n = hashlib.sha256(), 0
    try:
        async with _aclient().stream(
            "GET", _url(f"/object/authenticated/{bucket}/{_q(path)}"), headers=_headers(), timeout=_timeout(64 << 20)
        ) as r:
            if r.status_code == 404:
                return "", -1
            r.raise_for_status()
            async for b in r.aiter_bytes(1 << 20):
                h.update(b)
                n += len(b)
    except httpx.TransportError as e:
        raise Unavailable(type(e).__name__) from e
    return h.hexdigest(), n


async def delete(bucket: str, paths: list[str]) -> None:
    for p in paths:
        own_folder(p)
    if paths:
        await req("DELETE", f"/object/{bucket}", json={"prefixes": paths})


async def list_prefix(bucket: str, prefix: str, limit: int = 1000, offset: int = 0) -> list[dict]:
    own_folder(prefix)
    r = await req(
        "POST",
        f"/object/list/{bucket}",
        json={"prefix": prefix, "limit": limit, "offset": offset, "sortBy": {"column": "name", "order": "asc"}},
    )
    return r.json()


# ---- signed URLs --------------------------------------------------------------------------------------------------
def _abs(u: str) -> str:
    return u if u.startswith("http") else _url(u if u.startswith("/") else "/" + u)


async def sign_upload(bucket: str, path: str) -> dict:
    own_folder(path)
    d = (await req("POST", f"/object/upload/sign/{bucket}/{_q(path)}", json={}, headers={"x-upsert": "true"})).json()
    return {"signed_url": _abs(d["url"]), "token": d["token"]}


def tus_endpoint() -> str:
    url = _cfg()[0]
    host = urlparse(url).hostname or ""
    if host.endswith(".supabase.co") and ".storage." not in host:
        url = url.replace(".supabase.co", ".storage.supabase.co")
    return f"{url}/storage/v1/upload/resumable/sign"  # signed (x-signature) TUS; the plain endpoint wants a JWT


_view_cache: dict = {}


async def sign_view(bucket: str, path: str, ttl: int, download: str | None = None) -> str:
    """Short-lived view link, cached until shortly before it expires (in-process; the link is per object, not per user —
    every issue still passes our permission check first)."""
    own_folder(path, write=False)
    ck = (bucket, path, ttl, download)
    hit = _view_cache.get(ck)
    now = time.time()
    if hit and hit[1] - now > max(10, ttl * 0.25):
        return hit[0]
    body = {"expiresIn": ttl}
    d = (await req("POST", f"/object/sign/{bucket}/{_q(path)}", json=body)).json()
    u = _abs(d.get("signedURL") or d.get("signedUrl"))
    if download:
        u += ("&" if "?" in u else "?") + "download=" + quote(download)
    if len(_view_cache) > 5000:
        _view_cache.clear()
    _view_cache[ck] = (u, now + ttl)
    return u


def link_life(bucket: str, path: str, ttl: int, download: str | None = None) -> int:
    """Seconds left on the cached signed link (what a browser may cache it for)."""
    hit = _view_cache.get((bucket, path, ttl, download))
    return max(0, int(hit[1] - time.time())) if hit else 0


def cache_header(bucket: str, path: str, ttl: int, sensitive: bool) -> dict:
    """A redirect to a signed link is never cached past the link's own life; KYC is never cached."""
    if sensitive:
        return {"Cache-Control": "no-store"}
    return {"Cache-Control": f"private, max-age={max(0, min(300, link_life(bucket, path, ttl) - 5))}"}


def cached_view(bucket: str, path: str, ttl: int) -> bool:
    hit = _view_cache.get((bucket, path, ttl, None))
    return bool(hit and hit[1] - time.time() > max(10, ttl * 0.25))


async def prewarm(keys: list[str], ttl: int) -> int:
    """One signing call per bucket for a whole list (cross-region RTT ~250 ms: never one call per file)."""
    by: dict[str, list[str]] = {}
    for k in dict.fromkeys(keys):
        b, p = split(k)
        if not cached_view(b, p, ttl):
            by.setdefault(b, []).append(p)
    now, n = time.time(), 0
    for b, paths in by.items():
        for i in range(0, len(paths), 500):
            got = (await req("POST", f"/object/sign/{b}", json={"expiresIn": ttl, "paths": paths[i : i + 500]})).json()
            for g in got:
                u = g.get("signedURL") or g.get("signedUrl")
                if u and not g.get("error"):
                    _view_cache[(b, g["path"], ttl, None)] = (_abs(u), now + ttl)
                    n += 1
    return n


# ---- ledger (3S) --------------------------------------------------------------------------------------------------
def ledger_row(bucket: str, path: str, size: int, ctype: str, sha: str | None, by: str | None) -> dict:
    return {
        "provider": "supabase",
        "bucket": bucket,
        "path": path,
        "bytes": int(size),
        "purpose": {"kkt-media": "photo", "kkt-kyc": "kyc"}.get(bucket, "document"),
        "content_type": ctype,
        "sha256": sha,
        "real": is_real(),
        "store": "supabase" if is_real() else "supabase-test",
        "company_id": COMPANY.get() or __import__("core.company_scope", fromlist=["x"]).COMPANY.get(),
        "by": by or "system",
        "created_at": datetime.now(UTC).isoformat(),
    }


async def ledger(db, bucket: str, path: str, size: int, ctype: str, sha: str | None, by: str | None = None):
    row = ledger_row(bucket, path, size, ctype, sha, by)
    try:  # one row per stored object: a content-hash path put again (dedupe, upsert) is not counted twice
        await db.storage_ledger.update_one(
            {"provider": "supabase", "bucket": bucket, "path": path, "real": row["real"]},
            {
                "$set": {k: row[k] for k in ("bytes", "purpose", "content_type", "sha256", "store", "company_id")},
                "$setOnInsert": {"by": row["by"], "created_at": row["created_at"]},
            },
            upsert=True,
        )
    except Exception:  # a ledger hiccup never fails the upload
        log.exception("supabase ledger write failed for %s", path)


async def find_same(db, company: str | None, bucket: str, sha: str) -> str | None:
    """REQ-520: the same content already stored for this company → its path (stored once, linked again)."""
    r = await db.storage_ledger.find_one(
        {
            "provider": "supabase",
            "bucket": bucket,
            "sha256": sha,
            "real": is_real(),
            "path": {"$regex": "^" + re.escape(f"{env_name()}/{company or 'shared'}/")},
        },
        {"path": 1},
    )
    return r["path"] if r else None
