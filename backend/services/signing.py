"""HMAC for signed in-app links (files, variants, photos, books). No built-in fallback secret: fail closed."""

import hashlib
import hmac
import os
import time

_SECRET = os.environ["JWT_SECRET"].encode()
if not _SECRET:
    raise RuntimeError("JWT_SECRET is empty: signed file links cannot be issued")

PHOTO_LINK_TTL_S = 600


def sign(fid: str, exp: int) -> str:
    return hmac.new(_SECRET, f"file.{fid}.{exp}".encode(), hashlib.sha256).hexdigest()[:32]


def photo_link(pid: str, company_id: str) -> str:
    """In-app construction-photo link (staff and portal). SEC-001: the signature binds the company."""
    exp = int(time.time()) + PHOTO_LINK_TTL_S
    return f"/api/photos/{pid}/img?exp={exp}&c={company_id}&sig={sign(f'photo:{company_id}:{pid}', exp)}"
