"""BKA1a (MASTER_PLAN P06): the owner app's inventory read, /api/owner-app/v1/sales. Thin wrappers (BKA D1): owner-app
key → the website route's own rights check → the website handler itself, in-process, with web_user → the same answer.
Home company only and 409 while locked (owner_app.device). No cache: indexed reads, measured by Q-1456."""

import orjson
from fastapi import APIRouter, Depends, Query

from core.errors import ApiError
from deps import ensure_project_access
from models_out import BlocksOutPage, ProjectsOutPage
from permissions import canonical
from routers import blocks as BL
from routers import inventory as IV
from routers import projects as PR
from routers.owner_app import reader, web_user
from services import owner_app_reports as OR
from utils import ListParams

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
MAX_BYTES = 60_000  # per response (the BKA1 size rule); a big tower's floors come in pages


def need(wu: dict, *codes: str) -> None:
    """The website's require_any(), word for word (deps.require_any): same 403, same code."""
    codes = [canonical(c) for c in codes]
    if not any(c in wu["permissions"] for c in codes):
        raise ApiError(403, f"Missing permission: {' or '.join(codes)}", "PERMISSION_DENIED",
                       {"missing": codes[0], "any_of": codes})  # fmt: skip


def list_params(page: int, page_size: int) -> ListParams:
    """ListParams as FastAPI builds it for ?page=&page_size= (a direct call would keep the Query() defaults)."""
    return ListParams(page=page, page_size=page_size, search=None, sort="name", include_inactive=False, cursor=None,
                      limit=None, format=None, with_total=None, fields=None, include=None, exact=False)  # fmt: skip


def as_website(model, res) -> dict:
    """What FastAPI sends for response_model=…, response_model_exclude_unset=True (a direct call skips it)."""
    return model.model_validate(res).model_dump(mode="json", by_alias=True, exclude_unset=True)


@router.get("/projects")
async def projects(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), d=Depends(reader)):
    """GET /api/projects for this person, plus each project's GET /api/inventory/summary as inventory_summary."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    out = as_website(ProjectsOutPage, await PR.list_projects(list_params(page, page_size), None, wu))
    for p in out["items"]:
        p["inventory_summary"] = await IV.summary(p["id"], None, wu)
    return out


@router.get("/projects/{project_id}/towers")
async def towers(project_id: str, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200),
                 d=Depends(reader)):  # fmt: skip
    """GET /api/blocks?project_id= for this person (a project outside their scope → 404, as the website)."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    return as_website(BlocksOutPage, await BL.list_blocks(list_params(page, page_size), project_id, wu))


@router.get("/towers/{block_id}/grid")
async def grid(block_id: str, bookable_for: str | None = None, with_unavailable: bool = False,
               floor_cursor: int = Query(0, ge=0), d=Depends(reader)):  # fmt: skip
    """GET /api/blocks/{id}/grid for this person. Its floors (top first) come in pages of ≤ 60 KB: next_floor_cursor
    is the index of the first floor not sent (null when done); every other key is the whole tower's, as the website."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    res = await BL.block_grid(block_id, bookable_for, with_unavailable, wu)
    return page_floors(res, floor_cursor)


def page_floors(res: dict, start: int) -> dict:
    floors = res["floors"]
    if start > len(floors):
        raise OR.bad("This floor cursor is not valid for this tower — start again")
    head = len(orjson.dumps({**res, "floors": []})) + 64
    sent, size = [], head
    for f in floors[start:]:
        n = len(orjson.dumps(f)) + 1
        if sent and size + n > MAX_BYTES:
            break
        sent.append(f)
        size += n
    end = start + len(sent)
    return {**res, "floors": sent, "next_floor_cursor": end if end < len(floors) else None}


@router.get("/flats/{flat_id}/card")
async def card(flat_id: str, d=Depends(reader)):
    """GET /api/inventory/flat-card/{id} for this person. One addition: a flat of a project outside the person's scope
    → 404 (REQ-1486; the website's card checks the company only)."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    out = await IV.flat_card(flat_id, wu)
    ensure_project_access(wu, out["project_id"])
    return out
