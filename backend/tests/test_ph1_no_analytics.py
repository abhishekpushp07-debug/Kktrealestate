"""PH1: the hosting platform's analytics (PostHog via ap.emergent.sh, with session recording) never start on a sign-in,
ERP, portal or legal page. index.html's analytics script is run under node with a stub page for each path: no PostHog
object, no script element, no timer. emergent-main.js (the platform's own head script) is left exactly as it was."""

import json
import re
import subprocess
from pathlib import Path

HTML = (Path(__file__).resolve().parents[2] / "frontend" / "public" / "index.html").read_text()
SCRIPT = next(s for s in re.findall(r"<script>([\s\S]*?)</script>", HTML) if "posthog" in s)
PATHS = ["/", "/login", "/signup", "/home", "/erp/home", "/reports/powerful/fin/FIN-1", "/settings/users",
         "/privacy", "/account-deletion", "/privacy/", "/portal", "/portal/login", "/owner-reset", "/anything"]  # fmt: skip

RUN = """
const path = process.argv[1]; const made = []; let timers = 0, listeners = 0;
global.window = { addEventListener: () => { listeners++; } };
global.location = { pathname: path };
global.document = { createElement: (t) => { made.push(t); return {}; }, getElementsByTagName: () => [{ parentNode: { insertBefore() {} } }] };
global.setTimeout = () => { timers++; };
eval(process.argv[2]);
console.log(JSON.stringify({ posthog: typeof window.posthog, made, timers, listeners }));
"""


def _run(path):
    r = subprocess.run(["node", "-e", RUN, path, SCRIPT], capture_output=True, text=True, timeout=30, check=True)
    return json.loads(r.stdout)


def test_no_page_of_the_app_starts_analytics():
    for p in PATHS:
        assert _run(p) == {"posthog": "undefined", "made": [], "timers": 0, "listeners": 0}, p


def test_the_public_list_is_empty_and_fail_closed():
    assert re.search(r"var PH_PUBLIC = \[\];", SCRIPT)
    guard, init = SCRIPT.index("if (PH_PUBLIC.indexOf(path) < 0) return;"), SCRIPT.index("posthog.init(")
    assert guard < SCRIPT.index("!(function (t, e)") < init  # the guard comes before the loader and the start


def test_the_platform_head_script_is_untouched():
    assert '<script src="https://assets.emergent.sh/scripts/emergent-main.js"></script>' in HTML
