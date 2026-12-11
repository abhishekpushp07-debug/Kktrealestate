"""Phase A1-a: royal jewel themes. Every project and tower gets one STORED jewel, assigned lazily on first need (never at
startup) and never reassigned. Unique index (company_id, kind, ref_id) makes concurrent first assignment safe: the first
insert wins, every other writer reads it back. The fixed order reproduces the approved gallery v3 mapping."""

from pymongo.errors import DuplicateKeyError

from db import db
from utils import now_iso

# name, crest gradient g1/g2, ring, running-border triad, card tint, text-safe accent (contrast checked ≥ 4.8, see docs)
JEWELS = [
    ("Emerald", "#0b5d40", "#127a55", "#8fe3bb", ["#2fa865", "#d9b45a", "#0b5d40"], "#eef7f2", "#0b6b47"),
    ("Sapphire", "#143b8c", "#2350b8", "#a9c6ff", ["#2f6fe4", "#c9d2de", "#143b8c"], "#eef2fb", "#1d4fb8"),
    ("Amethyst", "#4b2a8a", "#6340ab", "#d3bfff", ["#8a63d2", "#e2c7ff", "#4b2a8a"], "#f4effb", "#5b37a3"),
    ("Ruby", "#8e1630", "#ab1f3d", "#ffb8c5", ["#e0475b", "#f3d58c", "#8e1630"], "#fcf0f2", "#9e1a36"),
    ("Topaz", "#7d4704", "#9a5a08", "#ffd28a", ["#e29a2a", "#f0dcaa", "#7d4704"], "#fbf4e6", "#7d4704"),
    ("Royal Teal", "#0a5a60", "#0e737a", "#8fe6ea", ["#1fb5c9", "#efe7d6", "#0a5a60"], "#ecf6f6", "#0b6a70"),
    ("Rose-gold", "#86453a", "#9c5747", "#f6c6b6", ["#e2a790", "#f3d58c", "#86453a"], "#fbf2ee", "#86453a"),
    ("Indigo", "#2a2d78", "#3a40a0", "#bcc0ff", ["#5b62d6", "#c9cbf2", "#2a2d78"], "#f0f0fa", "#343a96"),
    ("Copper", "#743810", "#8f4818", "#f3bb8e", ["#c8733a", "#f0d2b0", "#743810"], "#faf1e9", "#743810"),
    ("Jade", "#2f5e1c", "#3f7427", "#c6eaa9", ["#6fae45", "#dcefc9", "#2f5e1c"], "#f1f7ec", "#2f6a1f"),
    ("Burgundy", "#561229", "#701a38", "#f0aac2", ["#a83a5e", "#e8c3cf", "#561229"], "#f9eff3", "#6e1a3a"),
    ("Champagne-gold", "#634b12", "#7d5f1a", "#f3d58c", ["#d9b45a", "#fff1c9", "#634b12"], "#fbf7e8", "#634b12"),
]
PALETTE = [
    {"name": n, "g1": a, "g2": b, "ring": r, "triad": t, "tint": ti, "acc": ac} for n, a, b, r, t, ti, ac in JEWELS
]
PROJECT_PICK = ["Champagne-gold", "Sapphire", "Burgundy", "Jade"]
TOWER_ORDER = [
    "Emerald",
    "Amethyst",
    "Topaz",
    "Royal Teal",
    "Ruby",
    "Indigo",
    "Copper",
    "Rose-gold",
    "Sapphire",
    "Jade",
    "Champagne-gold",
    "Burgundy",
]
# the approved gallery v3 mapping (preview): seeded first, by project code and (project code, tower name)
GALLERY_V3 = {"2022-01": "Champagne-gold", "GGV": "Sapphire", "SGH": "Burgundy", "YE": "Jade"}
GALLERY_V3_TOWERS = {
    ("2022-01", "Block A"): "Emerald",
    ("2022-01", "TOWER B"): "Amethyst",
    ("GGV", "Villa Block P (Premium)"): "Topaz",
    ("GGV", "Villa Block V"): "Royal Teal",
    ("SGH", "Tower A"): "Ruby",
    ("SGH", "Tower B"): "Indigo",
    ("SGH", "Tower C"): "Copper",
    ("YE", "Orion"): "Rose-gold",
}
MEANING = {"received": "#146c47", "due": "#c0392b", "notbilled": "#8a93a3"}


async def _insert(cid: str, kind: str, ref: str, jewel: str) -> None:
    try:
        await db.jewel_assignments.insert_one(
            {"company_id": cid, "kind": kind, "ref_id": ref, "jewel": jewel, "assigned_at": now_iso()}
        )
    except DuplicateKeyError:
        pass  # another copy assigned it first — that stored one wins


async def _stored(cid: str) -> dict:
    out = {"project": {}, "tower": {}}
    async for a in db.jewel_assignments.find({"company_id": cid}, {"_id": 0, "kind": 1, "ref_id": 1, "jewel": 1}):
        out[a["kind"]][a["ref_id"]] = a["jewel"]
    return out


async def assignments(cid: str) -> dict:
    """{project: {project_id: jewel}, tower: {block_id: jewel}} — missing ones are assigned now, in the fixed order."""
    st = await _stored(cid)
    projects = await db.projects.find({"company_id": cid}, {"_id": 0, "id": 1, "code": 1}).sort("code", 1).to_list(None)
    blocks = await db.blocks.find(
        {"company_id": cid}, {"_id": 0, "id": 1, "name": 1, "project_id": 1, "position": 1}
    ).to_list(None)
    if all(p["id"] in st["project"] for p in projects) and all(b["id"] in st["tower"] for b in blocks):
        return st
    for i, p in enumerate(projects):
        if p["id"] not in st["project"]:
            await _insert(cid, "project", p["id"], GALLERY_V3.get(p["code"]) or PROJECT_PICK[i % len(PROJECT_PICK)])
    st = await _stored(cid)
    code = {p["id"]: p["code"] for p in projects}
    used = set(st["tower"].values()) | {
        GALLERY_V3_TOWERS[k] for b in blocks if (k := (code.get(b["project_id"]), b["name"])) in GALLERY_V3_TOWERS
    }
    seeded = lambda b: (code.get(b["project_id"]), b["name"]) in GALLERY_V3_TOWERS  # noqa: E731
    # a project's seeded towers first, so the "unique inside the project" fallback (> 12 towers) already counts them
    for b in sorted(
        blocks, key=lambda b: (code.get(b["project_id"], ""), not seeded(b), b.get("position") or 0, b["name"])
    ):
        if b["id"] in st["tower"]:
            continue
        own = st["project"].get(b["project_id"])
        seed = GALLERY_V3_TOWERS.get((code.get(b["project_id"]), b["name"]))
        if seed and seed != own:
            await _insert(cid, "tower", b["id"], seed)
            st["tower"][b["id"]] = seed
            continue
        mine = {st["tower"].get(x["id"]) for x in blocks if x["project_id"] == b["project_id"]}
        free = (
            [t for t in TOWER_ORDER if t not in used and t != own]
            or [t for t in TOWER_ORDER if t not in mine and t != own]  # all 12 in use: still unique inside the project
            or [t for t in TOWER_ORDER if t != own]
        )
        await _insert(cid, "tower", b["id"], free[0])
        used.add(free[0])
        st["tower"][b["id"]] = free[0]
    return await _stored(cid)
