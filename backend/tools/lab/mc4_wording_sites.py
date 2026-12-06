"""MC4 prep (read-only): every P5 / Cash / Counter / KKT wording site, grouped by screen, for the MC4 spec.
Starts from the MC0 map (memory/qa/phaseMC0/data_map.json "wording"), re-locates each site in today's code, adds sites
new since MC0 (same scan + \\bCash\\b), and classifies each hit: shown (a string / JSX text the user can see),
value (a string that is exactly the term — a stored code such as payment_category "Cash"; check where it is shown),
identifier (code name), comment (comment / docstring — never shown).
python tools/lab/mc4_wording_sites.py --out ../memory/qa/phaseMC4prep/wording_sites"""

import argparse
import io
import json
import re
import tokenize
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TERM = re.compile(r"\bP5\b|\bCash\b|\bCounter\b|\bKKT\b")
SKIP = ("tests/", "tools/", "node_modules", "/build/", "e1_tests", "memory/", "locustfile")


def py_kinds(path: Path) -> dict[int, list[tuple[str, str]]]:
    out = defaultdict(list)
    prev = tokenize.NEWLINE
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(path.read_text()).readline))
    except (tokenize.TokenError, SyntaxError):
        return out
    for t in toks:
        for m in TERM.finditer(t.string):
            if t.type == tokenize.COMMENT:
                k = "comment"
            elif t.type == tokenize.STRING or t.type == getattr(tokenize, "FSTRING_MIDDLE", -1):
                doc = prev in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.NL) and t.string.lstrip(
                    "rbuRBUfF"
                ).startswith(('"""', "'''"))
                bare = t.string.strip("\"'rbf") == m.group(0)
                k = "comment" if doc else "value" if bare else "shown"
            else:
                k = "identifier"
            out[t.start[0] + t.string[: m.start()].count("\n")].append((m.group(0), k))
        if t.type not in (tokenize.COMMENT, tokenize.NL):
            prev = t.type
    return out


STR = re.compile(r"(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)")


def js_kinds(path: Path) -> dict[int, list[tuple[str, str]]]:
    out = defaultdict(list)
    block = False
    for n, line in enumerate(path.read_text().splitlines(), 1):
        code = line
        if block:
            if "*/" not in code:
                out[n] += [(m.group(0), "comment") for m in TERM.finditer(code)]
                continue
            code, block = code.split("*/", 1)[1], False
        op = next((m.start() for m in re.finditer(r"/\*", code) if not _in_str(code, m.start())), None)
        if op is not None and "*/" not in code[op:]:
            code, rest = code[:op], code[op + 2 :]
            out[n] += [(m.group(0), "comment") for m in TERM.finditer(rest)]
            block = True
        code = re.sub(r"\{?/\*.*?\*/\}?", lambda m: " " * len(m.group(0)), code)
        cpos = next((m.start() for m in re.finditer(r"(?<![:\"'`])//", code) if not _in_str(code, m.start())), None)
        if cpos is not None:
            out[n] += [(m.group(0), "comment") for m in TERM.finditer(code[cpos:])]
            code = code[:cpos]
        spans = [(m.start(), m.end(), m.group(0)) for m in STR.finditer(code)]
        for m in TERM.finditer(code):
            s = next((x for x in spans if x[0] < m.start() < x[1]), None)
            if s:
                out[n].append((m.group(0), "value" if s[2][1:-1] == m.group(0) else "shown"))
            elif (
                re.search(r">[^<>{}]*$", code[: m.start()]) or re.match(r"^\s*[^<>{}=;()]*$", code) and "<" not in code
            ):
                out[n].append((m.group(0), "shown"))  # JSX text
            else:
                out[n].append((m.group(0), "identifier"))
    return out


def _in_str(code, pos):
    return any(m.start() < pos < m.end() for m in STR.finditer(code))


SCREENS = [
    ("frontend/src/pages/", lambda p: "Screen · " + p.split("/")[-1].removesuffix(".jsx").removesuffix(".js")),
    ("frontend/src/components/", lambda p: "Component · " + "/".join(p.split("/")[3:-1] or ["common"])),
    ("frontend/src/", lambda p: "Frontend shared · " + p.split("/")[-1]),
    ("backend/reports_powerful/", lambda p: "Reports · powerful (FIN / CUS / …) + their exports"),
    ("backend/reports_universal/", lambda p: "Reports · universal books (PDF / Excel)"),
    ("backend/reports_v3/", lambda p: "Reports · classic (v3)"),
    ("backend/services/agreement", lambda p: "PDF · agreement"),
    ("backend/services/elite/", lambda p: "PDF · receipts / letters (elite)"),
    ("backend/services/pdf", lambda p: "PDF · builders"),
    ("backend/services/notif", lambda p: "Messages · notifications / email"),
    ("backend/services/messag", lambda p: "Messages · notifications / email"),
    ("backend/seed", lambda p: "Demo data (seed)"),
    ("backend/routers/", lambda p: "API · " + p.split("/")[-1].removesuffix(".py")),
    ("backend/services/", lambda p: "Service · " + p.split("/")[-1].removesuffix(".py")),
    ("backend/", lambda p: "Backend · " + p.split("/")[-1]),
]


def screen(f):
    return next(fn(f) for pre, fn in SCREENS if f.startswith(pre))


def scan():
    hits = []
    for base, exts in (("backend", (".py",)), ("frontend/src", (".js", ".jsx"))):
        for p in sorted((ROOT / base).rglob("*")):
            rel = str(p.relative_to(ROOT))
            if p.suffix not in exts or any(s in rel for s in SKIP):
                continue
            kinds = py_kinds(p) if p.suffix == ".py" else js_kinds(p)
            lines = p.read_text().splitlines()
            for n, ks in sorted(kinds.items()):
                for term, k in ks:
                    hits.append({"file": rel, "line": n, "term": term, "kind": k, "text": lines[n - 1].strip()[:200]})
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    mc0 = json.load(open(ROOT / "memory/qa/phaseMC0/data_map.json"))["wording"]
    mc0_keys = {(w["file"], w["text"].strip()[:120]) for w in mc0}
    hits = scan()
    for h in hits:
        h["since"] = "MC0 map" if (h["file"], h["text"][:120]) in mc0_keys else "new since MC0 / Cash (not in MC0 scan)"
    found = {(h["file"], h["text"][:120]) for h in hits}
    gone = [w for w in mc0 if (w["file"], w["text"].strip()[:120]) not in found]
    by = defaultdict(list)
    for h in hits:
        by[screen(h["file"])].append(h)
    shown = [h for h in hits if h["kind"] in ("shown", "value")]
    L = ["# MC4 prep: P5 / Cash / Counter / KKT wording sites, by screen (read-only)", "",
         f"Scan of today's code (`\\bP5\\b|\\bCash\\b|\\bCounter\\b|\\bKKT\\b`, tests/tools excluded): **{len(hits)} hits** in "
         f"{len({h['file'] for h in hits})} files; **{len(shown)} the user can see or that are stored codes** "
         f"(shown {sum(h['kind'] == 'shown' for h in hits)}, value {sum(h['kind'] == 'value' for h in hits)}); "
         f"identifier {sum(h['kind'] == 'identifier' for h in hits)}; comment {sum(h['kind'] == 'comment' for h in hits)}.",
         f"MC0 map had {len(mc0)} sites (P5 / Counter / KKT only); {len(mc0) - len(gone)} re-found, {len(gone)} moved or gone "
         "(listed at the end). Terms: " + ", ".join(f"{t} {n}" for t, n in Counter(h['term'] for h in hits).most_common()) + ".",
         "", "Kinds: **shown** = a string or JSX text a person sees (MC4 maps it); **value** = a string that is exactly the "
         "term, usually a stored code (`payment_category: \"Cash\"`) — the code stays, its *display* is mapped; "
         "**identifier** / **comment** = never shown (listed in the JSON only).", ""]  # fmt: skip
    order = sorted(by, key=lambda s: (-sum(h["kind"] in ("shown", "value") for h in by[s]), s))
    L += [
        "## Summary by screen (shown + value / all)",
        "",
        "| Screen | Shown | Value | All | Terms |",
        "|---|---|---|---|---|",
    ]
    for s in order:
        hs = by[s]
        L.append(f"| {s} | {sum(h['kind'] == 'shown' for h in hs)} | {sum(h['kind'] == 'value' for h in hs)} | {len(hs)} | "
                 + ", ".join(f"{t} {n}" for t, n in Counter(h['term'] for h in hs).most_common()) + " |")  # fmt: skip
    L += ["", "## Sites the user sees (shown / value), by screen", ""]
    for s in order:
        vis = [h for h in by[s] if h["kind"] in ("shown", "value")]
        if not vis:
            continue
        L.append(f"### {s}")
        for h in vis:
            t = h["text"].replace("|", "\\|")
            L.append(
                f"- `{h['file']}:{h['line']}` **{h['term']}** ({h['kind']}{'' if h['since'] == 'MC0 map' else ', new'}): `{t}`"
            )
        L.append("")
    L += ["## MC0 sites moved or gone since the map", ""] + [
        f"- `{w['file']}:{w['line']}` `{w['text'][:160]}`" for w in gone
    ]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out + ".md").write_text("\n".join(L) + "\n")
    json.dump({"hits": hits, "mc0_gone": gone}, open(a.out + ".json", "w"), indent=1)
    print("\n".join(L[:8]))


if __name__ == "__main__":
    main()
