"""SEC P3: project covers / gallery photos are public only for published projects. Staff screens still show them for
unpublished projects through URLs that carry a per-project signature (`s=`), stamped at write time and back-filled."""

import hashlib
import hmac
import os

from db import db


def media_sig(project_id: str) -> str:
    key = os.environ["JWT_SECRET"].encode()
    return hmac.new(key, f"pmedia:{project_id}".encode(), hashlib.sha256).hexdigest()[:24]


def signed(url: str | None, project_id: str) -> str | None:
    if not url or "s=" in url:
        return url
    return f"{url}{'&' if '?' in url else '?'}s={media_sig(project_id)}"


def staff_ok(project_id: str, s: str) -> bool:
    return bool(s) and hmac.compare_digest(s, media_sig(project_id))


async def backfill() -> int:
    """Idempotent: stamp the signature on stored cover / photo URLs written before it existed."""
    n = 0
    async for p in db.projects.find(
        {
            "$or": [
                {"cover_image_url": {"$regex": "^/api/public/(?!.*s=)"}},
                {"photos.url": {"$regex": "^/api/public/(?!.*s=)"}},
            ]
        },
        {"_id": 0, "id": 1, "cover_image_url": 1, "photos": 1},
    ):
        upd = {"cover_image_url": signed(p.get("cover_image_url"), p["id"])}
        if p.get("photos"):
            upd["photos"] = [{**x, "url": signed(x.get("url"), p["id"])} for x in p["photos"]]
        await db.projects.update_one({"id": p["id"]}, {"$set": upd})
        n += 1
    return n
