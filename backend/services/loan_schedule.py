"""R0 REQ-478: project-loan repayment schedule from the terms (whole rupees, last row absorbs rounding)."""

from datetime import date


def _add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    last = [31, 29 if (y % 4 == 0 and (y % 100 or y % 400 == 0)) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return date(y, m, min(d.day, last))


def generate(principal_rs: int, rate_pa: float, tenure: int, moratorium: int, kind: str, first_due: date) -> list[dict]:
    """kind: EMI · PRINCIPAL_INTEREST (equal principal + interest) · INTEREST_BULLET. Moratorium months are
    interest-only (as sanctioned), then the repayment kind runs for the remaining months."""
    r = rate_pa / 1200
    rows, bal = [], principal_rs
    pay_months = max(tenure - moratorium, 1)
    for i in range(tenure):
        due = _add_months(first_due, i)
        interest = round(bal * r)
        if i < moratorium:
            prin, kind_row = 0, "Moratorium (interest only)"
        elif kind == "INTEREST_BULLET":
            prin = bal if i == tenure - 1 else 0
            kind_row = "Bullet" if prin else "Interest only"
        elif kind == "PRINCIPAL_INTEREST":
            k = i - moratorium
            prin = bal if k == pay_months - 1 else round(principal_rs / pay_months)
            kind_row = "Principal + interest"
        else:
            n = tenure - i
            emi = round(bal * r * (1 + r) ** n / ((1 + r) ** n - 1)) if r else round(bal / n)
            prin = bal if i == tenure - 1 else emi - interest
            kind_row = "EMI"
        bal -= prin
        rows.append(
            {
                "n": i + 1,
                "due_date": due.isoformat(),
                "kind": kind_row,
                "principal_paise": prin * 100,
                "interest_paise": interest * 100,
                "amount_paise": (prin + interest) * 100,
                "balance_paise": bal * 100,
            }  # fmt: skip
        )
    return rows
