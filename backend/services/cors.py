"""CORS allow-list parsing: explicit origins plus single-level wildcard hosts (https://*.example.com). Never '*'. Deny by default."""

import re

from starlette.datastructures import Headers
from starlette.middleware.cors import CORSMiddleware
from starlette.types import Receive, Scope, Send

_HOST_WILDCARD = re.compile(r"^(https?)://\*\.((?:[a-z0-9-]+\.)+[a-z]{2,})$", re.IGNORECASE)


def parse_cors_origins(raw: str | None) -> tuple[list[str], str | None]:
    """Returns (explicit_origins, origin_regex). A bare '*' is ignored; '<scheme>://*.<domain>' becomes a strict one-label regex;
    any other wildcard form is ignored (fail closed)."""
    explicit, patterns = [], []
    for part in (raw or "").split(","):
        o = part.strip().rstrip("/")
        if not o or o == "*":
            continue
        if "*" in o:
            m = _HOST_WILDCARD.match(o)
            if m:
                patterns.append(rf"{m.group(1).lower()}://[a-z0-9-]+\.{re.escape(m.group(2).lower())}")
            continue
        explicit.append(o)
    regex = "^(?:" + "|".join(patterns) + ")$" if patterns else None
    return explicit, regex


def origin_allowed(origin: str, explicit: list[str], regex: str | None) -> bool:
    return origin in explicit or bool(regex and re.fullmatch(regex, origin))


class DenyByDefaultCORS(CORSMiddleware):
    """Starlette adds Allow-Credentials / Expose-Headers to every response with an Origin header, allowed or not.
    3I: a foreign origin gets no CORS header at all (only allowed origins are answered)."""

    async def simple_response(self, scope: Scope, receive: Receive, send: Send, request_headers: Headers) -> None:
        if self.is_allowed_origin(origin=request_headers["Origin"]):
            await super().simple_response(scope, receive, send, request_headers)
        else:
            await self.app(scope, receive, send)

    def preflight_response(self, request_headers: Headers):
        """3IR REQ-425: a preflight from a foreign origin is refused with no Access-Control-* header at all."""
        if self.is_allowed_origin(origin=request_headers["Origin"]):
            return super().preflight_response(request_headers)
        from starlette.responses import PlainTextResponse

        return PlainTextResponse("Disallowed CORS origin", status_code=400)
