"""B4: a direct Supabase Storage client for the restore tool and lab drills — works when the app (and its host proof)
is down. Reads any path of its own project. Writes and deletes only under preview/ and, when
SUPABASE_PREVIEW_PROJECT_REF is set, only on that project (Q-187: a lab run can never touch production storage)."""

import os
from urllib.parse import quote, urlparse

import httpx

BUCKET = "kkt-docs"


class DirectStore:
    def __init__(self, url: str | None = None, key: str | None = None):
        self.url = (url or os.environ.get("KKT_SUPABASE_URL") or os.environ.get("SUPABASE_URL") or "").rstrip("/")
        self.key = key or os.environ.get("KKT_SUPABASE_KEY") or os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or ""
        if not (self.url and self.key):
            raise SystemExit("set KKT_SUPABASE_URL and KKT_SUPABASE_KEY (the project's URL and service-role key)")
        self.c = httpx.Client(timeout=httpx.Timeout(120.0, connect=10.0))

    def _h(self, extra=None):
        return {"Authorization": f"Bearer {self.key}", "apikey": self.key} | (extra or {})

    def _u(self, p: str) -> str:
        return f"{self.url}/storage/v1{p}"

    def _write_ok(self, path: str) -> None:
        ref = (urlparse(self.url).hostname or "").split(".")[0].lower()
        want = (os.environ.get("SUPABASE_PREVIEW_PROJECT_REF") or "").strip().lower()
        if not path.lstrip("/").startswith("preview/") or (want and ref != want):
            raise PermissionError(f"lab writes only under preview/ of the preview project, not {path}")

    def put_file(self, path, f, size):
        self._write_ok(path)
        f.seek(0)
        h = self._h({"Content-Type": "application/gzip", "x-upsert": "true", "Content-Length": str(size)})
        self.c.post(self._u(f"/object/{BUCKET}/{quote(path)}"), content=f, headers=h).raise_for_status()

    async def put(self, path, data: bytes):
        self._write_ok(path)
        h = self._h({"Content-Type": "application/json", "x-upsert": "true"})
        self.c.post(self._u(f"/object/{BUCKET}/{quote(path)}"), content=data, headers=h).raise_for_status()

    def iter(self, path):
        with self.c.stream("GET", self._u(f"/object/authenticated/{BUCKET}/{quote(path)}"), headers=self._h()) as r:
            r.raise_for_status()
            yield from r.iter_bytes(1 << 20)

    def get_sync(self, path) -> bytes:
        r = self.c.get(self._u(f"/object/authenticated/{BUCKET}/{quote(path)}"), headers=self._h())
        r.raise_for_status()
        return r.content

    async def get(self, path) -> bytes:
        return self.get_sync(path)

    async def delete(self, paths):
        for p in paths:
            self._write_ok(p)
        if paths:
            self.c.request("DELETE", self._u(f"/object/{BUCKET}"), json={"prefixes": paths}, headers=self._h())

    def list(self, prefix: str) -> list[dict]:
        body = {"prefix": prefix, "limit": 1000, "offset": 0, "sortBy": {"column": "name", "order": "desc"}}
        r = self.c.post(self._u(f"/object/list/{BUCKET}"), json=body, headers=self._h())
        r.raise_for_status()
        return r.json()
