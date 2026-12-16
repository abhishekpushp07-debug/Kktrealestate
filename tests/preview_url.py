"""TF: the running preview's address for the e2e / explore scripts, read like the app does (env, else frontend/.env)."""

import os
from pathlib import Path


def preview_base() -> str:
    url = os.environ.get("REACT_APP_BACKEND_URL")
    if not url:
        fe = Path(__file__).resolve().parents[1] / "frontend" / ".env"
        url = next(ln.split("=", 1)[1] for ln in fe.read_text().splitlines() if ln.startswith("REACT_APP_BACKEND_URL="))
    return url.strip().rstrip("/")
