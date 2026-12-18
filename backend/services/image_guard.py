"""SEC-003: decompression-bomb guard shared by the server upload path and the Supabase direct-upload path."""

import asyncio
import io

from utils import ApiError

MAX_PIXELS = 52_000_000  # SEC-003: a 50 MP camera frame (8,160 × 6,120 = 49.9 MP) passes; a decompression bomb does not
DECODE = asyncio.Semaphore(2)  # SEC-003: at most 2 image decodes (fit / variants) at a time per worker


def _pil_strict() -> None:
    import warnings

    from PIL import Image

    Image.MAX_IMAGE_PIXELS = MAX_PIXELS
    warnings.simplefilter("error", Image.DecompressionBombWarning)  # over the limit = refuse, not warn


_pil_strict()


def check_pixels(head: bytes) -> None:
    """SEC-003: the dimensions come from the header only (no decode); an oversize image is refused."""
    from PIL import Image

    try:
        with Image.open(io.BytesIO(head)) as im:
            w, h = im.size
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        w, h = MAX_PIXELS, 2
    except Exception:  # header not within the bytes read: the decode guard above still applies
        return
    if w * h > MAX_PIXELS:
        raise ApiError(
            422,
            f"Image is too large ({w * h / 1e6:.0f} MP); the limit is {MAX_PIXELS // 1_000_000} MP",
            "IMAGE_TOO_LARGE",
        )
