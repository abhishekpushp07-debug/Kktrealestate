"""MC2-r1: PREVIEW-ONLY — mint a short-lived (<= 2 h) browser session for a named account, so the tester can act as an
account whose password is not known (e.g. the Platform Owner) without changing it. Refuses on production / any host
that is not a preview host. Writes a history row in the account's company. Rotation never extends the 2 h cap.
Usage: python tools/mint_test_session.py --email <account email> [--minutes 120] --reason "MC2 console test"
Prints the kkt_rt (httpOnly, path /api/auth) and kkt_csrf (path /) cookie values to add on the preview domain."""

import argparse
import asyncio
import hashlib
import json
import os
import secrets
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)
MAX_MINUTES = 120


def refuse(msg: str) -> None:
    print(f"REFUSED: {msg}")
    sys.exit(2)


async def mint(email: str, minutes: int, reason: str) -> dict:
    from core import company_scope as cs
    from db import db
    from utils import new_id, now_iso, write_audit

    with cs.platform("MC2-r1 mint test session: find the account"):
        u = await db.users.find_one({"email": email.strip().lower(), "is_active": True}, {"_id": 0})
    if not u:
        refuse(f"no active account {email}")
    cap = datetime.now(UTC) + timedelta(minutes=minutes)
    token, csrf = secrets.token_urlsafe(48), secrets.token_hex(16)
    with cs.use_company(u["company_id"], "mc2r1.mint_test_session"):
        await db.refresh_tokens.insert_one({
            "id": new_id(), "user_id": u["id"], "company_id": u["company_id"],
            "token_hash": hashlib.sha256(token.encode()).hexdigest(), "revoked": False, "ip": "mint-tool",
            "user_agent": "tools/mint_test_session.py", "created_at": now_iso(), "last_seen_at": now_iso(),
            "expires_at": cap.isoformat(), "expires_dt": cap, "cap_at": cap.isoformat(), "csrf": csrf, "minted": True,
        })  # fmt: skip
        await write_audit({"id": "system", "name": "Test session tool"}, "session.minted", "user", u["id"],
                          company_id=u["company_id"], before={},
                          after={"how": "Preview test session minted", "minutes": minutes, "reason": reason})  # fmt: skip
    return {"email": u["email"], "kkt_rt": token, "kkt_csrf": csrf, "expires_at": cap.isoformat()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--email", required=True)
    ap.add_argument("--minutes", type=int, default=MAX_MINUTES)
    ap.add_argument("--reason", required=True)
    a = ap.parse_args()
    import supa

    if supa.env_name() != "preview" or os.environ.get("KKT_ROLE") == "prod":
        refuse("preview hosts only — this host is not a preview")
    if not 1 <= a.minutes <= MAX_MINUTES:
        refuse(f"--minutes must be 1..{MAX_MINUTES}")
    print(json.dumps(asyncio.run(mint(a.email, a.minutes, a.reason)), indent=1))


if __name__ == "__main__":
    main()
