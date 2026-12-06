"""3T REQ-703: a flat type's saleable area — one rule for every reader (no app imports, so no cycles)."""

from db import db


def type_area(ft: dict, sbu_ids: set | frozenset = frozenset()) -> float | None:
    """3T REQ-703: a flat type's saleable area — its Saleable area first, then the old SBU area row."""
    if ft.get("default_saleable_sqft"):
        return ft["default_saleable_sqft"]
    if (ft.get("area_values") or {}).get("super_builtup_sqft"):
        return ft["area_values"]["super_builtup_sqft"]
    for a in ft.get("areas_snapshot") or []:
        if a.get("area_type_code") == "SUPER_BUILTUP":
            return a.get("value_sqft")
    for a in ft.get("areas") or []:
        if a.get("area_type_id") in sbu_ids:
            return a.get("value_sqft")
    return None


async def sbu_area_ids() -> set:
    return {a["id"] async for a in db.area_types.find({"code": "SUPER_BUILTUP"}, {"_id": 0, "id": 1})}


async def type_area_db(ft: dict | None) -> float | None:
    """type_area for a flat type read straight from the database (areas carry only the area type id)."""
    return type_area(ft or {}, await sbu_area_ids()) if ft else None
