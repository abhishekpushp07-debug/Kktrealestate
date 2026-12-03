"""REQ-441: the visible word for the off-book share / payment method is "P5 mode" (labels only — stored values unchanged)."""

import re

_RULES = [
    (r"\bcash[ -]+vs\.?[ -]+account\b", "P5 mode vs Account"),
    (r"\bcash[ -]in[ -]hand\b", "P5 in hand"),
    (r"\bopening cash\b", "Opening P5"),
    (r"\bclosing cash\b", "Closing P5"),
    (r"\bcash (?:day ?book|book)\b", "P5 day book"),
    (r"\bcash[ -]flows?\b", "Money flow"),
    (r"\bcash[ -]out\b", "money out"),
    (r"\bnon-cash\b", "non-P5 mode"),
    (r"\bcash mode\b", "P5 mode"),
    (r"\bP5 mode mode\b", "P5 mode"),
    (r"\bcash\b", "P5 mode"),
]
_COMPILED = [(re.compile(p, re.IGNORECASE), r) for p, r in _RULES]
_ANY = re.compile(r"\bcash\b|\bcash-|-cash\b", re.IGNORECASE)


def _case(rep: str):
    def f(m):
        if rep[0].isalpha() and rep[0].isupper() != m.group(0)[0].isupper() and not rep.startswith("P5"):
            return (rep[0].upper() if m.group(0)[0].isupper() else rep[0].lower()) + rep[1:]
        return rep

    return f


def p5(text):
    """Visible text with every "cash" word replaced; non-strings pass through untouched. MC4: a Standard English
    company keeps "cash" and gets its own words instead (services.wording)."""
    from services import wording

    if isinstance(text, str) and wording.is_standard():
        return wording.std(text)
    if not isinstance(text, str) or not _ANY.search(text):
        return text
    for rx, rep in _COMPILED:
        text = rx.sub(_case(rep), text)
    return text.replace("P5 mode mode", "P5 mode")


def p5_deep(obj, keys=("name", "label", "title", "purpose", "description", "message", "subtitle", "help", "note")):
    """p5() over display fields of a JSON-like tree (only the listed keys; ids / stored values are left alone)."""
    if isinstance(obj, list):
        return [p5_deep(x, keys) for x in obj]
    if isinstance(obj, dict):
        return {k: (p5(v) if k in keys and isinstance(v, str) else p5_deep(v, keys)) for k, v in obj.items()}
    return obj


_DISPLAY = (
    rb"name|label|title|purpose|message|detail|caption|headline|formula|tieout|text|subtitle|description|help|hint|note|"
    rb"reason|subject|body|sentence|header|heading|tooltip|line|why|explain|meaning|summary_text|bank|book|group|"
    rb"what|definition|rule|scope|warning|info|lede|blurb|status_label|kind_label|mode_label|mode_name|"
    rb"payment_mode|payment_mode_name|filters_sentence|header_line|banner|preview|template|sms|whatsapp|email_body|"
    rb"tag|from|to|against|against_label|share_label|bucket_label|category_label|chip|badge|legend|series|axis"
)
_KV = re.compile(rb'"(' + _DISPLAY + rb')"(\s*:\s*)"((?:[^"\\]|\\.)*)"')
_PAIR = re.compile(rb'\[\s*"([a-z_]+)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\]')  # [value, label] option pairs
_HAS = re.compile(rb"(?i)\bcash\b|\bcash-[a-z]|non-cash")


def p5_json_bytes(raw: bytes) -> bytes:
    """REQ-441 at the JSON boundary: rewrite display-key string values only (ids / stored values untouched)."""
    from services import wording

    if wording.is_standard():
        return wording.json_bytes(raw)
    if not _HAS.search(raw):
        return raw

    def sub(m):
        v = m.group(3).decode()
        n = p5(v)
        return m.group(0) if n == v else b'"' + m.group(1) + b'"' + m.group(2) + b'"' + n.encode() + b'"'

    def pair(m):
        v = m.group(2).decode()
        n = p5(v)
        return m.group(0) if n == v else b'["' + m.group(1) + b'", "' + n.encode() + b'"]'

    return _PAIR.sub(pair, _KV.sub(sub, raw))


def _response_class():
    from fastapi.responses import ORJSONResponse

    class P5JSONResponse(ORJSONResponse):
        def render(self, content) -> bytes:
            return p5_json_bytes(super().render(content))

    return P5JSONResponse


P5JSONResponse = _response_class()
