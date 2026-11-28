"""A2 REQ-781 / JRN-423: every CUS-1 customer equals Customer 360, the classic customer-statement and its PDF, to the
paisa. python tools/lab/cus1_tie.py [--base http://localhost:8001] [--limit N]"""

import argparse
import io
import os
import sys

import requests
from pypdf import PdfReader


def inr(p: int) -> str:
    r = f"{abs(p) // 100}"
    head, tail = r[:-3], r[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    s = (head + "," + tail) if head else tail
    return ("−" if p < 0 else "") + "₹" + s  # the statement PDF prints a true minus sign


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default="http://localhost:8001")
    a.add_argument("--limit", type=int, default=0)
    x = a.parse_args()
    B = x.base + "/api"
    t = requests.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
    h = {"Authorization": f"Bearer {t.json()['access_token']}"}
    r = requests.post(f"{B}/powerful/cus/CUS-1", json={"filters": {}}, headers=h, timeout=120).json()
    bad, n = [], 0
    for c in r["customers"][: x.limit or None]:
        n += 1
        cid = c["customer_id"]
        mine = {b["id"]: b for b in requests.get(f"{B}/customers/{cid}", headers=h, timeout=60).json()["bookings"]}
        ss = [mine[b["booking_id"]]["summary"] for b in c["bookings"]]
        c360 = {
            "billed": sum(s["total_udhar_paise"] for s in ss),
            "received+waived": sum(s["total_jama_paise"] for s in ss),
            "due": sum(
                max(s[k], 0) for s in ss for k in ("cash_due_paise", "account_due_paise", "other_charges_due_paise")
            ),
        }
        st = requests.get(f"{B}/reports/v3/customer-statement", params={"customer": cid}, headers=h, timeout=60).json()
        tt = st["totals"]
        pdf = requests.get(
            f"{B}/reports/v3/customer-statement/export.pdf", params={"customer": cid}, headers=h, timeout=120
        )
        text = "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf.content)).pages)
        mine_cus = {"billed": c["billed"], "received+waived": c["received"] + c["waived"], "due": c["due"]}
        checks = [(f"{k} vs Customer 360", mine_cus[k], c360[k]) for k in c360] + [
            ("billed vs statement", c["billed"], tt["bill"]),
            ("received vs statement", c["received"], tt["received"]),
            ("waived vs statement", c["waived"], tt["waived"]),
            ("net vs statement balance", c["net"], tt["balance"]),
            ("statement PDF shows the balance", inr(c["net"]) in text, True),
        ]
        bad += [(c["customer"], *k) for k in checks if k[1] != k[2]]
    print(f"{n} customers × 8 checks: {len(bad)} differences")
    for b in bad[:20]:
        print("DIFF", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
