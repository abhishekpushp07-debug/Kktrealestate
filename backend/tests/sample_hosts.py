"""TF: the ONE place tests get a sample preview-style host, and the running preview's address.

The sample slug is built from parts and is not any real preview slug, so a fork's host-name rewrite can never match or
split it (REQ-1202…1204). Tests that need the running preview read it from the environment, like the app (REQ-1201).
"""

import os
from pathlib import Path

SAMPLE_SLUG = "-".join(("sample", "preview")) + "--" + "tf" + "0" * 6  # sample-preview--tf000000
PREVIEW_HOST = f"{SAMPLE_SLUG}.preview.emergentagent.com"
PREVIEW_URL = f"https://{PREVIEW_HOST}"
EMERGENT_HOST = f"{SAMPLE_SLUG}.emergent.host"


def running_preview_url() -> str:
    """REACT_APP_BACKEND_URL from the environment, else from frontend/.env (as conftest does)."""
    url = os.environ.get("REACT_APP_BACKEND_URL")
    if not url:
        fe = Path(__file__).resolve().parents[2] / "frontend" / ".env"
        url = next(ln.split("=", 1)[1] for ln in fe.read_text().splitlines() if ln.startswith("REACT_APP_BACKEND_URL="))
    return url.strip().rstrip("/")
