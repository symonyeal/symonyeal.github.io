"""Certificates for the built site: it is the image of content/ under build.py, its local links
resolve, it carries no private contact detail, and no résumé is published."""

import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

import build

SITE = build.SITE
PHONE = re.compile(r"\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b")  # North American number
norm = lambda s: re.sub(r"\s+", " ", s).replace("’", "'")


class Refs(HTMLParser):
    def __init__(s):
        super().__init__()
        s.refs, s.ids = [], set()

    def handle_starttag(s, tag, at):
        at = dict(at)
        if "id" in at:
            s.ids.add(at["id"])
        s.refs += [at[k] for k in ("href", "src") if k in at]
        s.refs += [u.split()[0] for u in at.get("srcset", "").split(",") if u.strip()]


def parse(f):
    r = Refs()
    r.feed(f.read_text(encoding="utf-8"))
    return r


# Pages are built from content.
def test_page_content():
    for k, v in build.pages().items():
        assert (SITE / k).read_text(encoding="utf-8") == v, f"{k} is stale: run python build.py"


# Local links resolve.
def test_local_links():
    pages = {f.name: parse(f) for f in SITE.glob("*.html")}
    for name, r in pages.items():
        for u in r.refs:
            x = urlsplit(u)
            if x.scheme or u.startswith("//"):
                continue
            path = unquote(x.path) or name
            target = SITE / (path if not path.endswith("/") else path + "index.html")
            if path in ("./", "."):
                target = SITE / "index.html"
            assert target.exists(), f"{name}: {u}"
            if x.fragment:
                assert x.fragment in pages[target.name].ids, f"{name}: #{x.fragment}"


# Every project is complete.
def test_project_completeness():
    for p in build.PR:
        assert p["title"] and p["finding"]
        assert p["links"] and all(u.startswith("https://") for _, u in p["links"])
        assert any("github.com/symonyeal/" in u for _, u in p["links"])


# No private contact detail.
def test_contact_privacy():
    for f in SITE.glob("*.html"):
        assert not PHONE.search(re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8"))), f


# No resume published.
def test_resume_unpublished():
    assert not list(SITE.glob("*.pdf")) and not (SITE / "resume.html").exists()


# Stale card number is listed.
def test_stale_card_number():
    from qa import sources

    assert sources.missing("81,616 fights; 99.4% of 1,837", "81,643 fights; 99.3% of 1,840") == ["1837", "81616", "99.4"]
    assert sources.missing("2026: 30 of 40 baskets, 2 µs", "30 of 40 baskets; median 2 µs") == []
    assert sources.missing("1.5 hours", "11.5 hours or 1.55") == ["1.5"]


def test_homepage():
    html = build.index()
    assert html.index("Optimization Factory") < html.index("Canada Data Factory") < html.index("Other projects")
    assert "HR systems" not in html
    assert html.count("Government of British Columbia") == 1
    assert "2023–24" in html and "2024–25" in html
    assert all(x["title"] not in html for x in build.CV["experience"])
    for p in build.PR:
        assert html.count(f'id="{p["slug"]}"') == 1
    assert html.count("data-crates=") == 11
    assert len(build.FX["canada"]["moves"]) == 26
