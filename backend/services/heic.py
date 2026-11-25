"""3V-D REQ-730: HEIC photos keep their original and get a JPEG display version (pillow-heif, imported lazily)."""

import io
import logging

log = logging.getLogger("kkt.heic")
HEIC = "image/heic"
DISPLAY_PX = 1600
ORIGINAL_ONLY = "Original only — this HEIC photo has no JPEG display version"
_state: dict = {"ok": None}


def ready() -> bool:
    """pillow-heif registered with Pillow; missing → False, logged once (the app and HEIC uploads still work)."""
    if _state["ok"] is None:
        try:
            from pillow_heif import register_heif_opener

            register_heif_opener()
            _state["ok"] = True
        except Exception:  # noqa: BLE001
            log.warning("pillow-heif is not installed: HEIC photos are kept as uploaded, no JPEG display version")
            _state["ok"] = False
    return _state["ok"]


BRANDS = (b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"mif1", b"msf1")


def is_heic(data: bytes) -> bool:
    """HEIC / HEIF by magic (phones and desktop browsers often send no or a generic content type)."""
    return len(data) >= 12 and data[4:8] == b"ftyp" and data[8:12] in BRANDS


async def store_display(key: str, data: bytes, side: int = DISPLAY_PX) -> dict | None:
    """The JPEG display version of a HEIC photo, stored beside the original ({key}.display.jpg). None without the library."""
    import asyncio

    from storage import put_object

    if not ready():
        return None
    from services.image_guard import DECODE

    async with DECODE:
        jpg = await asyncio.to_thread(to_jpeg, data, side)
    return await put_object(f"{key.rsplit('.', 1)[0]}.display.jpg", jpg, "image/jpeg")


def to_jpeg(data: bytes, side: int = DISPLAY_PX) -> bytes:
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")  # orientation applied, EXIF dropped
        im.thumbnail((side, side))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85, optimize=True, progressive=True)
        return buf.getvalue()
