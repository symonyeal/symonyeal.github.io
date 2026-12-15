"""Build the site from content/*.toml.

    python build.py            content → site/index.html, site/resume.html
    python build.py --render   also site/Saimon-Islam-Resume.pdf and site/og.png (needs Microsoft Edge)

The pages are a function of the content files alone, so `tests/` can rebuild and compare.
"""
import sys, tomllib
from html import escape as e
from pathlib import Path

R = Path(__file__).parent
SITE = R / "site"
SUBJECTS = ["Optimization", "Applied statistics", "Discrete mathematics", "Simulation and games"]
PDF = "Saimon-Islam-Resume.pdf"


def load(name):
    return tomllib.loads((R / "content" / f"{name}.toml").read_text(encoding="utf-8"))


P, CV, PR, FX = load("profile"), load("resume"), load("projects")["project"], load("factory")


def a(url, label, cls=""):
    ext = url.startswith("http")
    return (f'<a href="{e(url)}"' + (f' class="{cls}"' if cls else "")
            + (' rel="noopener"' if ext else "") + f">{e(label)}</a>")


def head(title, desc, path):
    url = P["site"] + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{P['site']}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/source-serif-4.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top wrap">
<a class="brand" href="./">{e(P['name'])}</a>
<nav aria-label="Main"><a href="./#factory">Optimization Factory</a> <a href="./#projects">Projects</a> <a href="./#experience">Experience</a> <a href="resume.html">Résumé</a></nav>
</header>
"""


def foot():
    return f"""<footer class="foot wrap">
<p>{a('mailto:' + P['email'], P['email'])} · {a(P['github'], 'GitHub')} · {a(P['linkedin'], 'LinkedIn')} · {a(P['github'] + '/symonyeal.github.io', 'Source')}</p>
</footer>
</body>
</html>
"""


WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def word(n):
    return WORDS[n] if n < len(WORDS) else str(n)


def slide(k, sid, tracker, title, body):
    """One section in deck form: tracker, action title, body."""
    return f"""<section id="{sid}" class="slide" aria-labelledby="{sid}-h">
<p class="tracker"><span>{k:02d}</span>{e(tracker)}</p>
<h2 id="{sid}-h">{e(title)}</h2>
{body}
</section>"""


def matrix(ps):
    """Projects as deck matrix rows: name, what it does, key result."""
    def row(p):
        links = "".join(a(u, l) for l, u in p["links"])
        return f"""<li class="mrow" id="{p['slug']}">
<div class="m-name"><h3>{a(p['links'][0][1], p['title'])}</h3><p class="meta">{e(p['subject'])} · {e(p['year'])}</p></div>
<div class="m-what"><p>{e(p['finding'])}</p><p class="links">{links}</p></div>
<div class="m-stat"><p class="fig">{e(p['stat'])}</p><p class="fig-l">{e(p['stat_label'])}</p></div>
</li>"""
    return ('<div class="matrix"><div class="mhead" aria-hidden="true"><span>Project</span><span>What it does</span>'
            f'<span>Key result</span></div><ul>{"".join(row(p) for p in ps)}</ul></div>')


def bars(x, k):
    """Exhibit k: grouped horizontal bars of a share of n; the first row of each group is the claim."""
    def group(g):
        rows = "".join(
            f'<div class="bar-row{" hi" if i == 0 else ""}"><span class="bar-k">{e(l)}</span>'
            f'<span class="bar-track"><span class="bar" style="width:{100 * v / g["n"]:.1f}%"></span></span>'
            f'<span class="bar-v">{v} of {g["n"]}</span></div>' for i, (l, v) in enumerate(g["values"]))
        return f'<div class="bar-g"><p class="bar-gl">{e(g["label"])} <span>n = {g["n"]}</span></p>{rows}</div>'
    return f"""<figure class="exhibit">
<p class="ex-n">Exhibit {k}</p>
<figcaption><p class="ex-t">{e(x['title'])}</p><p class="ex-s">{e(x['subtitle'])}</p></figcaption>
{''.join(group(g) for g in x['group'])}
<p class="src">{e(x['note'])} Source: {e(x['source'])}</p>
</figure>"""


def year(s, end):
    """'Sep 2021' as a fractional year; 'Present' as end."""
    if s.strip() == "Present":
        return end
    m, y = s.split()
    return int(y) + MONTHS.index(m) / 12


def timeline(k):
    """Exhibit k: roles and degrees as bars on one year axis; highlighted organisations in the accent."""
    rows = [(x, x["title"]) for x in CV["experience"]] + [(x, x["degree"]) for x in CV["education"] if "Exchange" not in x["degree"]]
    spans = [[year(t, None) for t in x["dates"].split(" – ")] for x, _ in rows]
    y0 = int(min(s for s, _ in spans))
    y1 = int(max(s for s, _ in spans)) + 1
    pos = lambda t: 100 * (t - y0) / (y1 - y0)
    hi = P["sections"]["highlight"]

    def row(x, what, s, t):
        t = y1 if t is None else t
        c = " hi" if any(h in x["org"] for h in hi) else ""
        return (f'<li class="tl-row{c}"><div class="tl-k"><b>{e(x["org"])}</b><span>{e(what)}</span>'
                f'<span class="when">{e(x["dates"])}</span></div><div class="tl-track"><span class="tl-bar" '
                f'style="left:{pos(s):.2f}%;width:{pos(t) - pos(s):.2f}%"></span></div></li>')
    ticks = "".join(f'<span style="left:{pos(y):.2f}%">{y}</span>' for y in range(y0, y1, 2))
    return f"""<figure class="exhibit">
<p class="ex-n">Exhibit {k}</p>
<figcaption><p class="ex-t">Roles and degrees, {y0}–{y1 - 1}</p><p class="ex-s">Government roles in the accent</p></figcaption>
<div class="tl-axis" aria-hidden="true"><div></div><div class="tl-ticks">{ticks}</div></div>
<ul class="tl">{''.join(row(x, w, s, t) for (x, w), (s, t) in zip(rows, spans))}</ul>
<p class="src">Source: {a('resume.html', 'résumé')}.</p>
</figure>"""


def index():
    assert all(p["subject"] in SUBJECTS for p in PR), "unknown subject"
    apps, others = [p for p in PR if "app" in p], [p for p in PR if "app" not in p]
    S = P["sections"]
    stats = "".join(f'<li><p class="fig">{e(s["value"].format(projects=len(PR)))}</p><p class="fig-l">{e(s["label"])}</p></li>'
                    for s in P["stat"])
    intro = "".join(f"<p class=\"lede\">{e(x)}</p>" for x in P["intro"])
    feats = "".join(f'<li><span class="k">{i:02d}</span><h3>{e(f["title"])}</h3><p>{e(f["text"])}</p></li>'
                    for i, f in enumerate(FX["feature"], 1))
    desc = f"{P['name']}: {P['role'].lower()}, {P['location']}. Projects, experience and résumé."
    factory = f"""<p class="deck">{e(FX['lead'])}</p>
<div class="split">
<ol class="points">{feats}</ol>
{bars(FX['exhibit'], 1)}
</div>
<p class="links">{a(FX['repo'], 'Repository', 'btn')}{a(FX['algorithms'], 'Algorithm list')}</p>
<h3 class="sub-h">Projects built on the factory</h3>
{matrix(apps)}"""
    exp = f"""{timeline(2)}
<p class="links">{a('resume.html', 'Full résumé', 'btn')}{a(PDF, 'PDF')}</p>"""
    return head(f"{P['name']}", desc, "") + f"""<main id="main" class="wrap">
<section class="hero" aria-labelledby="name">
{f'<img class="photo" src="{e(P["photo"])}" width="600" height="600" alt="Portrait of {e(P["name"])}">' if P['photo'] else ''}
<p class="tracker">{e(P['role'])} · {e(P['location'])}</p>
<h1 id="name">{e(P['name'])}</h1>
{f'<p class="status">{e(P["status"])}</p>' if P['status'] else ''}
{intro}
<p class="links">{a('resume.html', 'Résumé', 'btn')}{a('mailto:' + P['email'], 'Email')}{a(P['github'], 'GitHub')}{a(P['linkedin'], 'LinkedIn')}</p>
<ul class="stats">{stats}</ul>
</section>
{slide(1, 'factory', FX['title'], FX['action'].format(apps=word(len(apps))), factory)}
{slide(2, 'projects', 'Other projects', S['projects'].format(others=word(len(others)).capitalize()), matrix(others))}
{slide(3, 'experience', 'Experience', S['experience'], exp)}
</main>
""" + foot()


def resume():
    def job(x):
        note = f'<p class="note">{e(x["note"])}</p>' if "note" in x else ""
        pts = "".join(f"<li>{e(t)}</li>" for t in x["points"])
        return f"""<article class="job"><div class="row"><h3>{e(x['title'])}</h3><span class="when">{e(x['dates'])}</span></div>
<div class="row sub"><span>{e(x['org'])}</span><span>{e(x['place'])}</span></div>{note}<ul>{pts}</ul></article>"""

    def ed(x):
        rows = [f"GPA {e(x['gpa'])}"] if "gpa" in x else []
        if "thesis" in x:
            rows.append(f"Thesis: {a(x['thesis_url'], x['thesis'])} (senior supervisor: {e(x['supervisor'])})")
        if "courses" in x:
            rows.append(f"Courses: {e(x['courses'])}")
        if "awards" in x:
            rows.append(f"Awards: {e(x['awards'])}")
        return f"""<article class="job"><div class="row"><h3>{e(x['degree'])}</h3><span class="when">{e(x['dates'])}</span></div>
<div class="row sub"><span>{e(x['org'])}</span><span>{e(x['place'])}</span></div><ul class="plain">{''.join(f'<li>{r}</li>' for r in rows)}</ul></article>"""

    skills = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in CV["skills"].items())
    contact = " · ".join([a("mailto:" + P["email"], P["email"]), a(P["linkedin"], "linkedin.com/in/saimon-islam-b9291292"),
                          a(P["github"], "github.com/symonyeal"), a(P["site"], "symonyeal.github.io"),
                          e(P["location"]), e(CV["availability"])])
    return head(f"Résumé · {P['name']}", f"Résumé of {P['name']}: experience, education and skills.", "resume.html") + f"""<main id="main" class="cv wrap">
<div class="cv-head">
<h1>{e(P['name'])}</h1>
<p class="contactline">{contact}</p>
<p class="links noprint">{a(PDF, 'Download PDF', 'btn')}{a('./#projects', 'Projects')}</p>
</div>
<section aria-labelledby="sum-h"><h2 id="sum-h">Summary</h2><p>{e(CV['summary'])}</p></section>
<section aria-labelledby="xp-h"><h2 id="xp-h">Experience</h2>{''.join(job(x) for x in CV['experience'])}</section>
<section aria-labelledby="ed-h"><h2 id="ed-h">Education</h2>{''.join(ed(x) for x in CV['education'])}</section>
<section aria-labelledby="sk-h"><h2 id="sk-h">Technical skills</h2><dl class="skills">{skills}</dl></section>
<section class="noprint" aria-labelledby="pj-h"><h2 id="pj-h">Public projects</h2>
<p>{len(PR)} projects with code and data: {a('./#projects', 'see the list')}.</p></section>
</main>
""" + foot()


def og():
    """The 1200×627 link-preview card, rendered by Edge."""
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="assets/style.css">
<style>body{{margin:0;width:1200px;height:627px;display:flex;flex-direction:column;justify-content:center;padding:0 96px;box-sizing:border-box}}
h1{{font-size:96px;margin:0 0 28px}}.tracker{{font-size:22px;margin:0 0 24px}}p{{font-size:32px;margin:0;max-width:30ch}}
.u{{position:absolute;left:96px;right:96px;bottom:64px;border-top:3px solid var(--title);padding-top:16px;font-size:22px;color:var(--muted)}}</style></head>
<body><p class="tracker">{e(P['role'])} · {e(P['location'])}</p><h1>{e(P['name'])}</h1><p>{e(P['intro'][0])}</p>
<p class="u">symonyeal.github.io</p></body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    (SITE / "_og.html").write_text(og(), encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1200, "height": 627}, color_scheme="light", reduced_motion="reduce")
        pg.goto((SITE / "_og.html").as_uri()); pg.wait_for_timeout(300)
        pg.screenshot(path=SITE / "og.png")
        pg.goto((SITE / "resume.html").as_uri()); pg.emulate_media(media="print"); pg.wait_for_timeout(300)
        pg.pdf(path=SITE / PDF, format="Letter", print_background=False,
               margin={"top": "0.55in", "bottom": "0.55in", "left": "0.6in", "right": "0.6in"})
        b.close()
    (SITE / "_og.html").unlink()


def pages():
    return {"index.html": index(), "resume.html": resume()}


if __name__ == "__main__":
    for k, v in pages().items():
        (SITE / k).write_text(v, encoding="utf-8", newline="\n")
    if "--render" in sys.argv:
        render()
