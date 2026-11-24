"""3J deploy blocker proof on a copy that looks like production (old-model bookings, no Flat cost anywhere):
start-up runs, a new booking on an uncosted flat is refused (COST_NOT_SET), an old-model booking opens and revises,
Flat cost offers the old rate as a suggestion (nothing saved). Usage: python tools/oldmodel_copy_check.py"""

import os
import subprocess
import sys
import time
import uuid
from datetime import date

import requests
from dotenv import dotenv_values

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = dotenv_values(os.path.join(HERE, ".env"))["MONGO_URL"]
ARC = "/root/kkt_db_backups/oldmodel/kkt_volume-oldmodel.archive.gz"
DB, PORT = "kkt_oldcopy", 8053
API = f"http://127.0.0.1:{PORT}/api"
OK = []


def check(name, cond, info=""):
    OK.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info and not cond else ""))


def main():
    subprocess.run(
        [
            "mongorestore",
            "--uri",
            URL,
            f"--archive={ARC}",
            "--gzip",
            "--drop",
            "--quiet",
            "--nsFrom=kkt_volume.*",
            f"--nsTo={DB}.*",
        ],
        check=True,
    )
    env = {**os.environ, "DB_NAME": DB, "DEMO_AUTO_REFRESH": "false", "BACKUP_ENABLED": "0"}
    srv = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=HERE,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(240):
            try:
                if requests.get(f"{API}/health", timeout=2).json().get("startup", {}).get("done"):
                    break
            except Exception:
                pass
            time.sleep(1)
        tok = requests.post(
            f"{API}/auth/login",
            json={"email": "admin@kkt.in", "password": os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]},
            timeout=30,
        )
        j = tok.json()
        assert j.get("token") or j.get("access_token"), j
        h = {"Authorization": f"Bearer {j.get('token') or j.get('access_token')}"}
        g = lambda p: requests.get(f"{API}{p}", headers=h, timeout=60).json()  # noqa: E731
        old = [b for b in g("/bookings?page_size=50&status=Active")["items"]]
        check("copy has old-model bookings", old and all((b.get("price_model") or "old") != "3j-v2" for b in old))
        d = g(f"/bookings/{old[0]['id']}")
        check("old-model booking opens with its three totals", d["three_totals"]["total_deal_value_paise"] > 0)
        av, cash = d["agreement_value_paise"], d["cash_agreed_paise"]
        step = 100000 if cash >= 200000 else -100000
        r = requests.post(
            f"{API}/bookings/{d['id']}/agreement-revisions",
            json={
                "cash_agreed": (cash - step) / 100,
                "account_agreed": (av - cash + step) / 100,
                "reason": "3J copy check",
                "version": d["version"],
            },
            headers={**h, "Idempotency-Key": str(uuid.uuid4())},
            timeout=60,
        )
        check("old-model booking revises", r.status_code in (200, 201), r.text[:200])
        proj = g("/projects?page_size=5")["items"][0]
        rows = g(f"/flat-cost?project_id={proj['id']}")["items"]
        free = [f for f in rows if f["status"] == "Available" and not f["ready"]]
        check("every flat starts without a Flat cost", rows and not any(f["ready"] for f in rows))
        sug = [f for f in free if f.get("old_rate")]
        check("Flat cost suggests the old rate", sug, f"{len(free)} free")
        one = g(f"/flat-cost/{sug[0]['id']}")
        check("suggestion is not saved", not one["ready"] and one["old_rate"] == sug[0]["old_rate"])
        cust = g("/customers?page_size=1")["items"][0]
        for label, body in (
            ("old-model body", {"agreement_value": 5000000, "cash_agreed": 1000000, "account_agreed": 4000000}),
            ("price card", {"price": {"p5": 0}}),
        ):
            r = requests.post(
                f"{API}/bookings",
                json={
                    "flat_id": sug[0]["id"],
                    "customer_id": cust["id"],
                    "booking_date": date.today().isoformat(),
                    **body,
                },
                headers={**h, "Idempotency-Key": str(uuid.uuid4())},
                timeout=60,
            )
            check(
                f"new booking on an uncosted flat refused ({label})",
                r.status_code == 409 and r.json().get("code") == "COST_NOT_SET",
                r.text[:200],
            )
    finally:
        srv.terminate()
        srv.wait(30)
        subprocess.run(
            ["mongosh", "--quiet", URL, "--eval", f'db.getSiblingDB("{DB}").dropDatabase()'], stdout=subprocess.DEVNULL
        )
    print(f"{sum(OK)}/{len(OK)} checks passed")
    return 0 if all(OK) else 1


if __name__ == "__main__":
    sys.exit(main())
