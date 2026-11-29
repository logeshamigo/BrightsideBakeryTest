"""BB-001: Brightside design imported into React."""
import html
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


def _rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    out = set()
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel = m.group(1).strip()
        decls = tuple(sorted(d.strip().replace(" ", "") for d in m.group(2).split(";") if d.strip()))
        for s in sel.split(","):
            out.add((s.strip(), decls))
    return out


def test_css_tokens_and_rules_match_design():
    """C1: built with the approved design's exact stylesheet rules and tokens."""
    ref = _rules((DESIGN / "css" / "site.css").read_text())
    cur = _rules((ROOT / "frontend" / "src" / "design.css").read_text())
    missing = sorted(f"{s} {{{';'.join(d)}}}" for s, d in ref - cur)
    assert not missing, "rules missing from src/design.css:\n" + "\n".join(missing[:40]) + f"\n(total {len(missing)})"


def _content():
    return json.loads((ROOT / "frontend" / "src" / "content.json").read_text(encoding="utf-8"))


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for n in node:
            yield from _strings(n)
    elif isinstance(node, dict):
        for n in node.values():
            yield from _strings(n)


def test_content_json_sections_and_menu_list():
    """C2: text, links and images read from src/content.json by section, cards as a list."""
    c = _content()
    for section in ("Nav", "Hero", "Menu", "Visit"):
        assert isinstance(c.get(section), dict), section
    cards = c["Menu"]["cardItems"]
    assert isinstance(cards, list) and len(cards) == 3
    assert [x["imgSrc"] for x in cards] == ["img/sourdough.png", "img/croissant.png", "img/bun.png"]
    assert c["Hero"]["ctaHref"] == "#menu"
    assert [a["aHref"] for a in c["Nav"]["aItems"]] == ["#menu", "#visit"]
    design_text = html.unescape((DESIGN / "index.html").read_text(encoding="utf-8"))
    missing = [s for s in _strings(c) if s.strip() and s.strip() not in design_text]
    assert not missing, f"content strings not in approved design: {missing}"


def test_components_read_content_json():
    """C2: components render from content.json, menu cards via a map over the list."""
    sec = ROOT / "frontend" / "src" / "sections"
    for name, key in (("Nav", "Nav"), ("Hero", "Hero"), ("Menu", "Menu"), ("Visit", "Visit")):
        src = (sec / f"{name}.tsx").read_text()
        assert "content.json" in src and f"content.{key}" in src, name
    assert ".cardItems.map(" in (sec / "Menu.tsx").read_text()
    hero = (sec / "Hero.tsx").read_text()
    assert "Bread worth" not in hero and "7:40" not in hero


def test_theme_script_sets_data_theme():
    """C3: Theme button script toggles the root data-theme between light and dark."""
    js = (ROOT / "public" / "design-scripts" / "01.js").read_text()
    assert "getElementById('theme')" in js and "dataset.theme" in js
    assert "'dark'" in js and "'light'" in js
    nav = (ROOT / "frontend" / "src" / "sections" / "Nav.tsx").read_text()
    assert 'id="theme"' in nav


# ---------------- real browser checks ----------------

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


@pytest.fixture(scope="module")
def browser_env():
    dist = _dist()
    if dist is None:
        _skip_or_fail("built app (dist) not found")
    try:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        browser = pw.chromium.launch(args=["--no-sandbox"])
    except Exception as e:  # no browser available
        _skip_or_fail(f"no browser: {str(e)[:80]}")
    app, ref = _serve(dist), _serve(DESIGN)
    yield browser, f"http://127.0.0.1:{app.server_port}/", f"http://127.0.0.1:{ref.server_port}/index.html"
    app.shutdown(); ref.shutdown(); browser.close(); pw.stop()


SELECTORS = [".nav", ".brand", ".brand .sub", ".nav nav", ".toggle", ".hero", ".eyebrow", "h1", ".lede",
             ".cta", ".batch", ".batch-label", ".batch-time", ".batch-note", ".menu", ".menu h2",
             ".cards", ".card", ".card img", ".card h3", ".card p", ".price", ".foot", ".foot p"]
PROPS = ["display", "color", "background-color", "font-size", "font-weight", "font-family", "margin-top",
         "margin-bottom", "margin-left", "padding-top", "padding-left", "border-top-color", "border-radius",
         "width", "height", "letter-spacing", "line-height", "text-transform"]
JS = """([sels, props]) => { const o = {}; for (const s of sels) { o[s] = [...document.querySelectorAll(s)].map(e => {
 const cs = getComputedStyle(e); const r = {}; for (const p of props) r[p] = cs.getPropertyValue(p); return r; }); }
 o.text = document.body.innerText.replace(/\\s+/g, ' ').trim(); return o; }"""


def _snap(browser, url, size, theme):
    page = browser.new_page(viewport=size, color_scheme="light")
    page.goto(url)
    page.wait_for_selector(".card img")
    page.evaluate("t => document.documentElement.dataset.theme = t", theme)
    page.wait_for_timeout(200)
    data = page.evaluate(JS, [SELECTORS, PROPS])
    page.close()
    return data


def test_matches_design_desktop_mobile_light_dark(browser_env):
    """C1: matches the design at desktop and mobile, in light and dark themes."""
    browser, app, ref = browser_env
    bad = []
    for size in ({"width": 1280, "height": 800}, {"width": 390, "height": 800}):
        for theme in ("light", "dark"):
            a, r = _snap(browser, app, size, theme), _snap(browser, ref, size, theme)
            tag = f"{size['width']}/{theme}"
            if a["text"] != r["text"]:
                bad.append(f"{tag} text: {a['text'][:60]!r} != {r['text'][:60]!r}")
            for s in SELECTORS:
                if len(a[s]) != len(r[s]):
                    bad.append(f"{tag} {s} count: {len(a[s])} != {len(r[s])}")
                    continue
                for i, (x, y) in enumerate(zip(a[s], r[s])):
                    for p in PROPS:
                        if x[p] != y[p]:
                            bad.append(f"{tag} {s}[{i}] {p}: {x[p]} != {y[p]}")
    assert not bad, "\n".join(bad[:40]) + f"\n(+{max(0, len(bad) - 40)} more)"


def test_theme_button_switches_theme(browser_env):
    """C3: Theme button switches between light and dark theme."""
    browser, app, _ = browser_env
    page = browser.new_page(viewport={"width": 1280, "height": 800}, color_scheme="light")
    page.goto(app)
    page.wait_for_selector("#theme")
    page.wait_for_timeout(300)
    light_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
    page.click("#theme")
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    dark_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
    page.click("#theme")
    assert page.evaluate("document.documentElement.dataset.theme") == "light"
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == light_bg
    assert light_bg == "rgb(255, 250, 243)" and dark_bg == "rgb(29, 23, 18)"
    page.close()
