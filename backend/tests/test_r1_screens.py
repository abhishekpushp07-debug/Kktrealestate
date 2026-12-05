"""R1 screen-level checks in a real browser on the served bundle (preview URL): the journeys JRN-278…287 that API
tests cannot see — hub tiles, ageing heat, Flat type filter, KPI drill, signed download, code + section order.
Reads only (one finance PDF build). Skips if the preview URL or Chromium is not available."""

import os
import pathlib
import re
import time

import pytest
import requests

URL = next(
    (
        l.split("=", 1)[1].strip()
        for l in pathlib.Path("/app/frontend/.env").read_text().splitlines()
        if l.startswith("REACT_APP_BACKEND_URL=")
    ),
    "",
)
pw = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def page():
    try:
        requests.get(f"{URL}/api/health", timeout=10)
    except Exception:  # noqa: BLE001
        pytest.skip("preview URL not reachable")
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1600, "height": 900}, accept_downloads=True)
        pg = ctx.new_page()
        pg.goto(f"{URL}/login")
        pg.fill("input[type=email]", "admin@kkt.in")
        pg.fill("input[type=password]", os.environ["TEST_PASSWORD"])
        pg.keyboard.press("Enter")
        pg.wait_for_url("**/dashboard", timeout=30000)
        yield pg
        b.close()


def _builder(page, q=""):
    page.goto(f"{URL}/reports/universal{q}")
    page.wait_for_selector("[data-testid=u-section-exec]", timeout=30000)
    page.evaluate("() => window.dispatchEvent(new Event('kkt:mount-all'))")  # 5S: as if the whole page was scrolled
    page.wait_for_function("() => !document.querySelector('[data-testid^=u-lazy-]')", timeout=30000)


def test_hub_universal_has_ten_tiles_and_presets_open(page):
    page.goto(f"{URL}/reports")
    hub = page.wait_for_selector("[data-testid=hub-universal]", timeout=30000)
    assert len(hub.query_selector_all("a")) == 10
    page.click("[data-testid=hub-universal-preset-finance]")
    page.wait_for_selector("[data-testid=u-code]", timeout=30000)
    assert "R1-FINA" in page.inner_text("[data-testid=u-scope]")
    assert page.get_attribute("[data-testid=u-preset-finance]", "data-on") == "true"


def test_heat_map_shows_overdue_bands(page):
    _builder(page)
    cells = page.locator("[data-testid=u-heat] tbody td").all_inner_texts()
    assert any(re.search(r"₹", c) for c in cells), cells[:12]


def test_sections_in_meta_order_and_controls(page):
    _builder(page)
    ids = page.eval_on_selector_all(
        "[data-testid=u-results] [data-testid^=u-section-]", "els => els.map(e => e.dataset.testid)"
    )
    assert ids.index("u-section-checks") < ids.index("u-section-definitions")
    for t in ("u-select-all", "u-select-none", "u-open-on-screen", "u-f-flattype"):
        assert page.is_visible(f"[data-testid={t}]"), t


def test_flat_type_filter_narrows_scope(page):
    _builder(page)
    page.click("[data-testid=u-f-flattype-trigger]")
    page.click("[data-testid=u-f-flattype-opt-2BHK]")
    page.wait_for_function(
        "document.querySelector('[data-testid=u-scope]').innerText.includes('2BHK flats')", timeout=30000
    )


def test_balance_due_card_drills_to_rows_that_add_up(page):
    _builder(page)
    page.click("[data-testid=u-kpi-total_due]")
    page.wait_for_selector("[data-testid=u-drill-sum]", timeout=30000)
    assert "= card ✓" in page.inner_text("[data-testid=u-drill]")
    first = page.locator("[data-testid^=u-drill-row-]").first
    first.click()
    page.wait_for_url("**/bookings/**", timeout=30000)


def test_pdf_book_downloads_in_the_browser(page):
    _builder(page, "?preset=finance")
    page.click("[data-testid=u-book-pdf]")
    page.wait_for_selector("[data-testid=u-book-download]", timeout=120000)
    with page.expect_download(timeout=60000) as d:
        page.click("[data-testid=u-book-download]")
    path = d.value.path()
    assert d.value.suggested_filename.endswith(".pdf") and pathlib.Path(path).read_bytes()[:5] == b"%PDF-"


def test_compare_chips_and_money_scale_on_screen(page):
    _builder(page)
    page.click("[data-testid=u-compare-last_month]")
    page.wait_for_selector("[data-testid=u-kpi-chg-received]", timeout=30000)
    assert "vs last month" in page.inner_text("[data-testid=u-kpi-chg-received]")
    assert page.inner_text("[data-testid=u-insights-exec] li").startswith("Since last month")
    page.click("[data-testid=u-scale-l]")
    page.wait_for_function(
        "document.querySelector('[data-testid=u-scope]').innerText.includes('amounts in ₹ L')", timeout=30000
    )
    assert re.search(r"₹[\d,]+\.\d\d L", page.inner_text("[data-testid=u-kpi-received]"))
    page.click("[data-testid=u-scale-exact]")
    page.wait_for_function(
        "!document.querySelector('[data-testid=u-kpi-received]').innerText.match(/ (Cr|L)\\b/)", timeout=30000
    )


def test_saved_project_view_restores_r1_proj(page):
    _builder(page, "?preset=project")
    name = f"proj-{int(time.time())}"
    page.fill("[data-testid=u-view-name]", name)
    page.click("[data-testid=u-view-save]")
    page.click("[data-testid=u-preset-finance]")
    page.wait_for_function(
        "document.querySelector('[data-testid=u-code]').innerText.includes('R1-FINA')", timeout=30000
    )
    try:
        page.get_by_role("button", name=name, exact=True).click()
        page.wait_for_function(
            "document.querySelector('[data-testid=u-code]').innerText.includes('R1-PROJ')", timeout=30000
        )
    finally:  # 5S: this runs against the preview DB, so remove the view it saved
        _delete_preview_views(name)


def _delete_preview_views(name):
    tok = requests.post(
        f"{URL}/api/auth/login",
        json={"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]},
        timeout=20,
    ).json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    for v in requests.get(f"{URL}/api/universal/views", headers=h, timeout=20).json()["items"]:
        if re.fullmatch(r"proj-\d+", v["name"]) and v["name"] <= name:
            requests.delete(f"{URL}/api/universal/views/{v['id']}", headers=h, timeout=20)


def _report(page, key):
    page.goto(f"{URL}/reports/universal?report={key}")
    page.wait_for_selector(f"[data-testid=u-report-{key}]", timeout=30000)


def test_company_summary_and_dues_list_show_the_new_columns(page):
    _report(page, "company-summary")
    head = page.inner_text("[data-testid=u-table-cs-towers] thead").lower()
    for c in ("Area sold", "Progress %", "Received P5", "Received Account", "Received Home loan", "Refunds owed"):
        assert c.lower() in head, c
    assert "money from all sources" in page.inner_text("[data-testid=u-table-cs-sources]").lower()
    # iteration_29: the Total row sums every column (Sold / Left filled, Progress is a figure, not "—")
    cells = page.eval_on_selector_all(
        "[data-testid=u-table-cs-towers] tbody tr", "rs => rs.map(r => [...r.cells].map(c => c.innerText.trim()))"
    )
    body, tot = cells[:-1], cells[-1]
    num = lambda s: int(s.replace(",", "") or 0)  # noqa: E731
    assert tot[0] == "Total" and tot[6] != "—"
    for col in (2, 3, 4):
        assert num(tot[col]) == sum(num(r[col]) for r in body), col
    assert (
        page.eval_on_selector("[data-testid=u-table-cs-towers] tbody td", "e => getComputedStyle(e).position")
        == "sticky"
    )
    _report(page, "dues-list")
    head = page.inner_text("[data-testid=u-report-dues-list] table thead").lower()
    for c in ("Phone", "Band", "Last payment", "Next due", "Due P5", "Due Account"):
        assert c.lower() in head, c


def test_method_analysis_tree_cheques_and_receipt_numbers(page):
    _report(page, "method-analysis")
    assert re.search(r"\d{4}-04-01 to \d{4}-\d\d-\d\d", page.inner_text("[data-testid=u-pm-period]"))
    assert "home loan" in page.inner_text("[data-testid=u-table-pm-tree] thead").lower()
    assert "receipt no." in page.inner_text("[data-testid=u-table-pm-receipts] thead").lower()
    page.wait_for_selector("[data-testid=u-table-pm-cheques]")
