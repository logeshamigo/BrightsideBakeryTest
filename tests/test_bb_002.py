"""BB-002: menu items are editable through the content model."""
import http.server
import json
import os
import re
import threading
from functools import partial
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "design" / "brightside"
SRC = ROOT / "frontend" / "src"


def test_each_menu_field_is_read_from_content_json():
    """1) name, description, price or picture in content.json drive the card, nothing hardcoded."""
    cards = json.loads((SRC / "content.json").read_text(encoding="utf-8"))["Menu"]["cardItems"]
    assert len(cards) == 3
    for card in cards:
        for key in ("h3", "p", "price", "imgSrc", "imgAlt"):
            assert isinstance(card.get(key), str) and card[key], key
    src = (SRC / "sections" / "Menu.tsx").read_text(encoding="utf-8")
    assert ".cardItems.map(" in src
    for field, attr in (("h3", "item.h3"), ("p", "item.p"), ("price", "item.price"),
                        ("imgSrc", "item.imgSrc"), ("imgAlt", "item.imgAlt")):
        assert attr in src, field
    for card in cards:
        for key in ("h3", "p", "price", "imgSrc"):
            assert card[key] not in re.sub(r"\s+", " ", src), f"{key} hardcoded in Menu.tsx"


# ---------------- real browser check ----------------

def _dist():
    for p in (ROOT / "frontend" / "dist", ROOT / "dist"):
        if (p / "index.html").exists():
            return p
    return None


def _serve(directory):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Q, directory=str(directory)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _skip_or_fail(reason):
    if os.environ.get("CI"):
        pytest.fail(reason)
    pytest.skip(reason)


def test_original_content_matches_design_pictures():
    """3) page with original content still matches the design's golden pictures."""
    dist = _dist()
    if dist is None:
        _skip_or_fail("built app (dist) not found")
    try:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        browser = pw.chromium.launch(args=["--no-sandbox"])
    except Exception as e:
        _skip_or_fail(f"no browser: {str(e)[:80]}")
    app, ref = _serve(dist), _serve(DESIGN)
    urls = (f"http://127.0.0.1:{app.server_port}/", f"http://127.0.0.1:{ref.server_port}/index.html")
    bad = []
    try:
        for size in ({"width": 1280, "height": 800}, {"width": 390, "height": 800}):
            for theme in ("light", "dark"):
                shots = []
                for url in urls:
                    page = browser.new_page(viewport=size, color_scheme="light")
                    page.goto(url)
                    page.wait_for_selector(".card img")
                    page.evaluate("t => document.documentElement.dataset.theme = t", theme)
                    page.wait_for_function("[...document.images].every(i => i.complete)")
                    page.wait_for_timeout(200)
                    shots.append(page.locator(".menu").screenshot(animations="disabled"))
                    page.close()
                if shots[0] != shots[1]:
                    bad.append(f"menu {size['width']}/{theme}: screenshot differs from design")
    finally:
        app.shutdown(); ref.shutdown(); browser.close(); pw.stop()
    assert not bad, "\n".join(bad)
