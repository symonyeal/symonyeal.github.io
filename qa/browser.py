"""Browser checks against a running server (default http://127.0.0.1:8765/), in Microsoft Edge.

    python -m http.server 8765 --bind 127.0.0.1 --directory site
    python qa/browser.py [base-url] [--external]

Checks, at widths 360, 390, 768 and 1440: no horizontal scroll; every
nav target exists; a project opens and a crate marks its projects. --external
also requests every outbound link. Screenshots go to qa/out/.
"""

import sys, urllib.error, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

base = next((x for x in sys.argv[1:] if x.startswith(("http", "file:"))), "http://127.0.0.1:8765/")
out = Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
fail = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fail.append(msg)


with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge")
    for W, H in [(360, 780), (390, 844), (768, 1024), (1440, 900)]:
        for scheme in ["light"]:
            pg = b.new_page(viewport={"width": W, "height": H}, color_scheme=scheme)
            for page in [""]:
                pg.goto(base + page, wait_until="networkidle")
                over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                check(over <= 0, f"{W}px {scheme} /{page}: horizontal overflow {over}px")
                if scheme == "light" or W in (390, 1440):
                    pg.screenshot(path=out / f"{(page or 'index').split('.')[0]}-{W}-{scheme}.png", full_page=True)
            pg.close()

    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(base, wait_until="networkidle")
    for h in pg.eval_on_selector_all(".top nav a", "as => as.map(a => a.getAttribute('href'))"):
        if "#" in h:
            check(pg.locator(h[h.index("#") :]).count() == 1, f"nav target {h}")
    pg.click(".app .browse > summary")
    pg.click("#electric-fleet summary .n-what")
    check(pg.eval_on_selector("#electric-fleet details", "d => d.open"), "project opens on click")
    pg.click('.crate[data-crate="transversal"]')
    on = pg.eval_on_selector_all(".tree .node.on", "ns => ns.map(n => n.id)")
    check(set(on) == {"supplier-panels", "hypergraph-dualization", "metabolic-cut-sets"}, f"crate marks its projects: {on}")
    hrefs = sorted(set(pg.eval_on_selector_all("a[href^=http]", "as => as.map(a => a.href)")))
    b.close()

if "--external" in sys.argv:
    for u in hrefs:
        if "linkedin.com" in u:  # LinkedIn answers 999 to non-browser clients; checked by hand
            print("skip " + u)
            continue
        try:
            q = urllib.request.Request(u, method="GET", headers={"User-Agent": "Mozilla/5.0 link-check"})
            code = urllib.request.urlopen(q, timeout=30).status
        except (urllib.error.URLError, TimeoutError) as x:
            code = getattr(x, "code", repr(x))
        check(code == 200, f"{code} {u}")

print(f"\n{len(fail)} failure(s)")
sys.exit(1 if fail else 0)
