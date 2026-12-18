"""B1b REQ-908: ONE gate for every report. A report opens when the user holds its OWN code (report_codes) OR today's
shared code(s). Existing roles therefore keep exactly what they open today; P5-gated reports have no own code."""

from contextlib import asynccontextmanager

from deps import REPORT_GRANT
from permissions import canonical
from report_codes import UNIVERSAL, classic_code, powerful_code

FIN_PERMS = ("reports.project_statement.view", "reports.outstanding.view")
CUS_PERMS = ("reports.outstanding.view",)
CUS5_PERMS = ("reports.cancellations_refunds.view",)
INV_PERMS = {  # A3-4 REQ-853: each INV report keeps the permission of the classic report it merges
    "INV-1": ("reports.inventory_control.view",),
    "INV-2": ("reports.inventory.view",),
    "INV-3": ("reports.sales_team.view",),
    "INV-4": ("reports.inventory.view",),
    "INV-5": ("reports.inventory.view",),
}
PRJ_PERMS = {  # A4 REQ-862
    "PRJ-1": ("reports.project_statement.view",),
    "PRJ-2": ("reports.construction_vs_plan.view",),
    "PRJ-3": ("reports.outstanding.view",),
    "PRJ-4": ("reports.project_statement.view",),
    "PRJ-5": ("reports.construction_vs_plan.view",),
}
ENQ_PERMS = {  # A5 REQ-878
    "ENQ-1": ("reports.lead_funnel.view",),
    "ENQ-2": ("reports.lead_funnel.view",),
    "ENQ-3": ("reports.lead_funnel.view",),
    "ENQ-4": ("reports.site_visit_conversion.view",),
    "ENQ-5": ("reports.lead_funnel.view",),
}
SAL_PERMS = {  # A6 REQ-892 (SAL-2's Velocity tab also needs reports.inventory.view: checked in the builder)
    "SAL-1": ("reports.sales_team.view",),
    "SAL-2": ("reports.sales_team.view",),
    "SAL-3": ("reports.discount_register.view",),
    "SAL-4": ("reports.sales_team.view",),
    "SAL-5": ("reports.outstanding.view",),
}
SEC_PERMS = INV_PERMS | PRJ_PERMS | ENQ_PERMS | SAL_PERMS
UNIVERSAL_SHARED = "reports.outstanding.view"  # = REGISTRY["customer-status"]["permission"] (tested)
P5 = {"reports.cash_vs_account.view", "reports.cash_vs_account.export"}


def powerful_shared(code: str) -> tuple:
    if code in SEC_PERMS:
        return SEC_PERMS[code]
    return FIN_PERMS if code.startswith("FIN") else CUS5_PERMS if code == "CUS-5" else CUS_PERMS


def _is_powerful(rid: str) -> bool:
    return len(rid) == 5 and rid[3] == "-" and rid[:3].isupper()


def gate(rid: str, spec: dict | None = None) -> tuple[tuple, str | None]:
    """(shared codes, own code) for a Powerful code ("FIN-2"), a classic v3 key (pass its spec) or "universal"."""
    if rid == "universal":
        return (UNIVERSAL_SHARED,), UNIVERSAL
    if _is_powerful(rid):
        return powerful_shared(rid), powerful_code(rid)
    shared = (spec["permission"], *spec.get("permission_any", ()))
    return shared, (None if set(shared) & P5 else classic_code(rid))


def may_open(user_or_perms, rid: str, spec: dict | None = None) -> bool:
    perms = user_or_perms["permissions"] if isinstance(user_or_perms, dict) else user_or_perms
    shared, own = gate(rid, spec)
    return (own is not None and own in perms) or any(canonical(p) in perms for p in shared)


def may_export(user_or_perms, key: str, spec: dict) -> bool:
    """Classic v3 export: today's export code(s) OR the report's own export code."""
    perms = user_or_perms["permissions"] if isinstance(user_or_perms, dict) else user_or_perms
    own = None if {spec["permission"], spec["export_permission"]} & P5 else classic_code(key, "export")
    return (
        spec["export_permission"] in perms
        or any(p in perms for p in spec.get("export_any", ()))
        or (own is not None and own in perms)
    )


def all_view_codes() -> set[str]:
    """Every code that opens at least one Powerful report (Powerful's section-level VIEW gate)."""
    from report_codes import POWERFUL

    shared = {*FIN_PERMS, *CUS_PERMS, *CUS5_PERMS, *{p for ps in SEC_PERMS.values() for p in ps}}
    return shared | {powerful_code(c) for c, _n in POWERFUL}


@asynccontextmanager
async def opened_as(user: dict, rid: str, spec: dict | None = None):
    """A report opened through its OWN code is built exactly as a holder of today's shared code would see it: the
    shared code(s) are lent to this build only (the user copy and in-process provider calls), never stored."""
    shared, own = gate(rid, spec)
    perms = set(user["permissions"])
    if own is None or own not in perms or any(canonical(p) in perms for p in shared):
        yield user
        return
    lend = tuple(canonical(p) for p in shared)
    tok = REPORT_GRANT.set(lend)
    try:
        yield {**user, "permissions": perms | set(lend)}
    finally:
        REPORT_GRANT.reset(tok)
