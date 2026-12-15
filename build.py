"""Build the site from content/*.toml.

    python build.py            content → site/index.html
    python build.py --render   also site/og.png (needs Microsoft Edge)

The page is a function of the content files alone, so `tests/` can rebuild and compare.
content/resume.toml is read only for the experience timeline; no résumé is published.
"""
import sys
import tomllib
from html import escape as e
from pathlib import Path

R = Path(__file__).parent
SITE = R / "site"
SUBJECTS = ["Optimization", "Applied statistics", "Discrete mathematics", "Simulation and games"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load(name):
    return tomllib.loads((R / "content" / f"{name}.toml").read_text(encoding="utf-8"))


P, CV, PR, FX = load("profile"), load("resume"), load("projects")["project"], load("factory")


def a(url, label, cls=""):
    ext = url.startswith("http")
    return (f'<a href="{e(url)}"' + (f' class="{cls}"' if cls else "")
            + (' rel="noopener"' if ext else "") + f">{e(label)}</a>")


def contacts():
    return " ".join([a("mailto:" + P["email"], "Email"), a(P["github"], "GitHub"), a(P["linkedin"], "LinkedIn")])


def head(title, desc):
    url = P["site"]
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
<meta property="og:image" content="{url}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top wrap">
<div class="who"><a class="brand" href="./">{e(P['name'])}</a>{''.join(f'<p>{e(x)}</p>' for x in P['intro'])}</div>
<nav aria-label="Main"><a href="#projects">Projects</a> <a href="#experience">Experience</a> {contacts()}</nav>
</header>
"""


def foot():
    return f"""<footer class="foot wrap">
<p>{a('mailto:' + P['email'], P['email'])} · {a(P['github'], 'GitHub')} · {a(P['linkedin'], 'LinkedIn')} · {a(P['github'] + '/symonyeal.github.io', 'Site source')}</p>
</footer>
<script src="assets/tree.js"></script>
</body>
</html>
"""


def is_site(label):
    return any(w in label for w in ("site", "Dashboard"))


def node(p):
    """A project: title (linked to its site, else its code), one line, method bullets; opens to the write-up."""
    L = p["links"]
    main = next((x for x in L if is_site(x[0])), L[0])
    rest = "".join(a(u, "Source code" if l == "Repository" else l) for l, u in L if [l, u] != main)
    crates = (f'<p class="n-crates">Crates: {", ".join(f"<code>{e(c)}</code>" for c in p["crates"])}</p>'
              if p["crates"] else "")
    results = "".join(f"<li>{e(r)}</li>" for r in p["results"])
    return f"""<li class="node" id="{p['slug']}" data-crates="{' '.join(p['crates'])}">
<details>
<summary>
<span class="n-head"><span class="n-title">{a(main[1], p['title'])}</span><span class="meta">{e(p['subject'])} · {e(p['year'])}</span></span>
<span class="n-what">{e(p['finding'])}</span>
<span class="n-methods">{''.join(f'<span>{e(m)}</span>' for m in p['methods'])}</span>
{crates}
<span class="more" aria-hidden="true"></span>
</summary>
<div class="n-body">
<dl>
<div><dt>Question</dt><dd>{e(p['problem'])}</dd></div>
<div><dt>Approach</dt><dd>{e(p['approach'])}</dd></div>
<div><dt>Results</dt><dd><ul>{results}</ul></dd></div>
<div><dt>Key result</dt><dd><b>{e(p['stat'])}</b> {e(p['stat_label'])}</dd></div>
<div><dt>Limits</dt><dd>{e(p['limits'])}</dd></div>
<div><dt>My part</dt><dd>{e(p['contribution'])}</dd></div>
</dl>
{f'<p class="links">{rest}</p>' if rest else ''}
</div>
</details>
</li>"""


def bars(x):
    """Grouped horizontal bars of a share of n; the first row of each group is the factory."""
    def group(g):
        rows = "".join(
            f'<div class="bar-row{" hi" if i == 0 else ""}"><span class="bar-k">{e(l)}</span>'
            f'<span class="bar-track"><span class="bar" style="width:{100 * v / g["n"]:.1f}%"></span></span>'
            f'<span class="bar-v">{v} of {g["n"]}</span></div>' for i, (l, v) in enumerate(g["values"]))
        return f'<div class="bar-g"><p class="bar-gl">{e(g["label"])} <span>n = {g["n"]}</span></p>{rows}</div>'
    return f"""<figure class="exhibit">
<figcaption><p class="ex-t">{e(x['title'])}</p><p class="ex-s">{e(x['subtitle'])}</p></figcaption>
{''.join(group(g) for g in x['group'])}
<p class="src">{e(x['note'])} Source: {e(x['source'])}</p>
</figure>"""


def factory(apps):
    crates = "".join(
        f'<li><button type="button" class="crate" data-crate="{e(c["name"])}" aria-pressed="false">'
        f'<code>{e(c["name"])}</code><span>{e(c["text"])}</span></button></li>' for c in FX["crate"])
    return f"""<div class="root">
<div class="root-node">
<h3>{a(FX['repo'], FX['title'])}</h3>
<p>{e(FX['lead'])}</p>
{''.join(f'<p class="note">{e(x)}</p>' for x in FX['notes'])}
<p class="links">{a(FX['repo'], 'Source code')}{a(FX['algorithms'], 'Algorithm table')}</p>
</div>
<div class="root-grid">
<div><p class="lab">Crates. Select one to mark the projects that use it.</p><ul class="crates">{crates}</ul></div>
{bars(FX['exhibit'])}
</div>
<ul class="tree">{''.join(node(p) for p in apps)}</ul>
</div>"""


def year(s, end):
    """'Sep 2021' as a fractional year; 'Present' as end."""
    if s.strip() == "Present":
        return end
    m, y = s.split()
    return int(y) + MONTHS.index(m) / 12


def country(place):
    return next(c for c, v in P["countries"].items() if any(place.endswith(k) for k in v["codes"]))


def timeline():
    """Work, then education, as bars on one year axis, coloured by country."""
    rows = ([("Work", x["title"], x) for x in CV["experience"]]
            + [("Education", x["degree"], x) for x in CV["education"]])
    spans = [(year(d.split(" – ")[0], 0), d.split(" – ")[1]) for d in (x["dates"] for _, _, x in rows)]
    y0 = int(min(s for s, _ in spans))
    y1 = max(int(year(t, 0)) for _, t in spans if t != "Present") + 1
    y1 = max(y1, 2027) if any(t == "Present" for _, t in spans) else y1
    pos = lambda t: 100 * (t - y0) / (y1 - y0)

    def row(what, x, s, t):
        t = year(t, y1)
        c = country(x["place"])
        return (f'<li class="tl-row"><div class="tl-k"><b>{e(what)}</b><span>{e(x["org"])}</span></div>'
                f'<div class="tl-track"><span class="tl-bar" title="{e(x["dates"])}, {e(c)}" '
                f'style="left:{pos(s):.2f}%;width:{pos(t) - pos(s):.2f}%;background:{P["countries"][c]["colour"]}"></span></div></li>')
    out, last = [], None
    for (g, what, x), (s, t) in zip(rows, spans):
        if g != last:
            out.append(f'<li class="tl-g">{e(g)}</li>')
            last = g
        out.append(row(what, x, s, t))
    ticks = "".join(f'<span style="left:{pos(y):.2f}%">{y}</span>' for y in range(y0, y1, 2))
    legend = "".join(f'<li><i style="background:{v["colour"]}"></i>{e(c)}</li>' for c, v in P["countries"].items())
    return f"""<figure class="timeline" style="--step:{pos(y0 + 2):.4f}%">
<ul class="legend">{legend}</ul>
<div class="tl-axis" aria-hidden="true"><div></div><div class="tl-ticks">{ticks}</div></div>
<ul class="tl">{''.join(out)}</ul>
</figure>"""


def index():
    assert all(p["subject"] in SUBJECTS for p in PR), "unknown subject"
    assert all(c in {x["name"] for x in FX["crate"]} for p in PR for c in p["crates"]), "unknown crate"
    apps, others = [p for p in PR if "app" in p], [p for p in PR if "app" not in p]
    desc = f"{P['name']}: {P['role'].lower()}, {P['location']}. Projects and experience."
    return head(P["name"], desc) + f"""<main id="main" class="wrap">
<section id="projects" aria-labelledby="projects-h">
<h2 id="projects-h">Projects</h2>
{factory(apps)}
<h3 class="group">Other projects</h3>
<ul class="nodes">{''.join(node(p) for p in others)}</ul>
</section>
<section id="experience" aria-labelledby="exp-h">
<h2 id="exp-h">Experience</h2>
{timeline()}
</section>
</main>
""" + foot()


def og():
    """The 1200×627 link-preview card, rendered by Edge."""
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="assets/style.css">
<style>body{{margin:0;width:1200px;height:627px;display:flex;flex-direction:column;justify-content:center;padding:0 96px;box-sizing:border-box}}
h1{{font-size:80px;margin:0 0 24px;letter-spacing:-.03em}}p{{font-size:32px;margin:0;max-width:34ch;color:var(--muted)}}</style></head>
<body><h1>{e(P['name'])}</h1><p>{e(P['intro'][0])}</p></body></html>"""


def render():
    from playwright.sync_api import sync_playwright
    (SITE / "_og.html").write_text(og(), encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1200, "height": 627}, color_scheme="light", reduced_motion="reduce")
        pg.goto((SITE / "_og.html").as_uri())
        pg.wait_for_timeout(300)
        pg.screenshot(path=SITE / "og.png")
        b.close()
    (SITE / "_og.html").unlink()


def pages():
    return {"index.html": index()}


if __name__ == "__main__":
    for k, v in pages().items():
        (SITE / k).write_text(v, encoding="utf-8", newline="\n")
    if "--render" in sys.argv:
        render()
