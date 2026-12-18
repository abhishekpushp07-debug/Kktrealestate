"""P5T (REQ-1361/1362): scan what a non-P5 person sees for P5 labels, headers, keys and figures, never for identity names.
A flat, plot, tower, project or customer may be called "P5" (the GGV villa "P5" is real data): those values are taken from
the report's own answer and removed before the scan, so a real P5 header or figure still fails."""

import re

ID_KEYS = {
    "flat",
    "flat_number",
    "flat_no",
    "unit",
    "unit_no",
    "plot",
    "plot_no",
    "tower",
    "tower_name",
    "block",
    "project",
    "project_name",
    "customer",
    "customer_name",
    "broker",
    "sales_person",
}  # fmt: skip  (never label/name keys)
SEP = re.compile(r"\s*·\s*")


def identities(*answers) -> set[str]:
    """Every identity value in the answers (rows, drill rows), and each part of a "project · tower · flat" label."""
    out: set[str] = set()

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ID_KEYS and isinstance(v, str) and v:
                    out.add(v.strip())
                    out.update(p for p in SEP.split(v) if p)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    for a in answers:
        walk(a)
    return out


def strip_identity(text: str, ids: set[str]) -> str:
    """The text with identity values removed: whole cell, or the parts of a "·"-joined label."""
    s = str(text).strip()
    if s in ids:
        return ""
    return " · ".join(p for p in SEP.split(s) if p not in ids)


def without_identity(x):
    """A copy with every identity value blanked (keys stay, so a P5 key still fails)."""
    if isinstance(x, dict):
        return {k: ("" if k in ID_KEYS and isinstance(v, str) else without_identity(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [without_identity(v) for v in x]
    return x
