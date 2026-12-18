"""MC2 (REQ-1023/1027): the standard roles and masters a new company starts with — code-defined (the same lists the
production shell uses), never copied from any company's database."""

from permissions import SYSTEM_ROLES
from seed import AREA_TYPES, BLOCK_TYPES, DOCUMENT_TYPES, PAYMENT_MODES, ROOM_TYPES
from services.rbac import SUPER  # noqa: F401  (company_signup reads T.SUPER)

STATES = (
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
)  # fmt: skip


def roles():
    return list(SYSTEM_ROLES.items())


def masters():
    return [
        (
            "room_types",
            [{"name": n, "code": c, "icon": i, "sort_order": k + 1} for k, (n, c, i) in enumerate(ROOM_TYPES)],
        ),
        ("area_types", [{"name": n, "code": c, "sort_order": k + 1} for k, (n, c) in enumerate(AREA_TYPES)]),
        ("block_types", [{"name": n, "code": c, "has_floors": hf} for n, c, hf in BLOCK_TYPES]),
        ("payment_modes", [{"name": n, "code": c, "requires_reference": r} for n, c, r in PAYMENT_MODES]),
        ("document_types", [{"name": n, "code": c, "applies_to": a} for n, c, a in DOCUMENT_TYPES]),
    ]
