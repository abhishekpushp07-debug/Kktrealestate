"""3SB smoke against the fake Supabase: buckets, put / head / range / sign view, signed upload PUT, TUS create + patch."""

import asyncio
import base64
import os
import sys

import httpx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tools import fake_supabase  # noqa: E402

fake_supabase.use_fake()
import supa  # noqa: E402


async def main():
    print("buckets", await supa.ensure_buckets())
    k = await supa.put("kkt-docs", "preview/c1/document/2026/11/abc.pdf", b"%PDF-1.4 hello", "application/pdf")
    print("put", k, await supa.head(*supa.split(k)), await supa.read_range(*supa.split(k), 0, 4))
    u = await supa.sign_view(*supa.split(k), 60)
    async with httpx.AsyncClient() as c:
        r = await c.get(u)
        print("view", r.status_code, r.content[:8], "cached", u == await supa.sign_view(*supa.split(k), 60))
        s = await supa.sign_upload("kkt-media", "preview/c1/photo/2026/11/x.png")
        r = await c.put(s["signed_url"], content=b"\x89PNG\r\n\x1a\nxx", headers={"Content-Type": "image/png"})
        print("signed put", r.status_code)
        bad = await supa.sign_upload("kkt-media", "preview/c1/photo/2026/11/y.exe")
        r = await c.put(bad["signed_url"], content=b"MZ", headers={"Content-Type": "application/x-msdownload"})
        print("bad mime", r.status_code)
        s = await supa.sign_upload("kkt-docs", "preview/c1/document/2026/11/big.pdf")
        b64 = lambda v: base64.b64encode(v.encode()).decode()  # noqa: E731
        md = f"bucketName {b64('kkt-docs')},objectName {b64('preview/c1/document/2026/11/big.pdf')},contentType {b64('application/pdf')}"
        r = await c.post(
            supa.tus_endpoint(),
            headers={"x-signature": s["token"], "Upload-Length": "10", "Upload-Metadata": md, "Tus-Resumable": "1.0.0"},
        )
        loc = r.headers["location"]
        r = await c.patch(
            loc,
            content=b"%PDF-12345",
            headers={"Upload-Offset": "0", "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream"},
        )
        print("tus", r.status_code, await supa.head("kkt-docs", "preview/c1/document/2026/11/big.pdf"))
    print("sha", await supa.sha256_of(*supa.split(k)))


asyncio.run(main())
