"""Leaf: password hashing + policy (bcrypt via passlib). Shared by routers.auth, routers.portal, users, seeds and owner bootstrap."""

import asyncio
import logging
import os
import re
from concurrent.futures import ThreadPoolExecutor

from passlib.context import CryptContext

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
_DUMMY_HASH = pwd_ctx.hash("kkt-dummy-timing-equaliser")


def hash_password(pw: str) -> str:
    return pwd_ctx.hash(pw)


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return pwd_ctx.verify(pw, hashed)
    except Exception:
        logging.getLogger(__name__).debug("handled error", exc_info=True)
        return False


# SPD1: bcrypt (~220 ms CPU) runs off the event loop, in a small pool of its own: the loop keeps serving every other
# request, and a burst of sign-ins uses at most BCRYPT_THREADS cores (default 1: the same CPU as 12.0.2, never the loop).
BCRYPT_POOL = ThreadPoolExecutor(max_workers=int(os.environ.get("BCRYPT_THREADS") or "1"), thread_name_prefix="bcrypt")


async def run_bcrypt(fn, *a):
    return await asyncio.get_running_loop().run_in_executor(BCRYPT_POOL, fn, *a)


async def ahash_password(pw: str) -> str:
    return await run_bcrypt(hash_password, pw)


async def averify_password(pw: str, hashed: str) -> bool:
    """Same result, same constant cost as verify_password — only where it runs changes."""
    return await run_bcrypt(verify_password, pw, hashed)


def validate_password_policy(pw: str) -> str:
    if len(pw) < 8 or not re.search(r"\d", pw) or not re.search(r"[A-Za-z]", pw):
        raise ValueError("Password must be at least 8 characters with at least 1 letter and 1 number")
    return pw
