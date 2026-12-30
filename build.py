"""Build the site from content/*.toml.

    python build.py            content → site/index.html
    python build.py --render   also site/og.png (needs Microsoft Edge)

The page is a function of the content files alone, so `tests/` can rebuild and compare.
content/resume.toml is read only for the experience timeline; no résumé is published.
"""

import json
import sys
import tomllib
from html import escape as e
from pathlib import Path

R = Path(__file__).parent
SITE = R / "site"
SUBJECTS = ["Optimization", "Applied statistics", "Discrete mathematics", "Simulation and games"]


def load(name):
    return tomllib.loads((R / "content" / f"{name}.toml").read_text(encoding="utf-8"))


def projects(facts):
    if facts["version"] != 1:
        raise ValueError("Unsupported facts version")
    mma, factory = facts["mma"], facts["factory"]
    cards = load("projects")["project"]
    by_slug = {p["slug"]: p for p in cards}
    n, total = mma["covered"], mma["eligible"]
    fields = {
        "mma-rankings": {**mma, "coverage": f"{n / total:.1%}"},
        "metabolic-cut-sets": {**factory["combined_growth"], "revision": factory["revision"]},
    }
    for slug, values in fields.items():
        card = by_slug[slug]
        for key in ("finding", "stat", "source"):
            card[key] = card[key].format_map(values)
        card["results"] = [line.format_map(values) for line in card["results"]]
    fx = load("factory")
    fx["exhibit"]["group"] = factory["biqmac"]
    fx["exhibit"]["subtitle"] = fx["exhibit"]["subtitle"].format_map(factory["biqmac_later"])
    fx["canada"].update(first=facts["canada"]["first"], moves=facts["canada"]["moves"])
    return cards, fx


P, CV = load("profile"), load("resume")
PR, FX = projects(json.loads((R / "content/facts.json").read_text(encoding="utf-8")))


def a(url, label, cls=""):
    ext = url.startswith("http")
    return f'<a href="{e(url)}"' + (f' class="{cls}"' if cls else "") + (' rel="noopener"' if ext else "") + f">{e(label)}</a>"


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
<link rel="stylesheet" href="assets/style.css?v=2">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top wrap">
<div class="who"><h1>{e(P["name"])}</h1>{"".join(f"<p>{e(x)}</p>" for x in P["intro"])}</div>
<nav aria-label="Main"><a href="#projects">Projects</a> <a href="#experience">Experience</a> {contacts()}</nav>
</header>
"""


def foot():
    return f"""<footer class="foot wrap">
<p>{a("mailto:" + P["email"], P["email"])} · {a(P["github"], "GitHub")} · {a(P["linkedin"], "LinkedIn")} · {a(P["github"] + "/symonyeal.github.io", "Site source")}</p>
</footer>
<script src="assets/tree.js?v=2"></script>
</body>
</html>
"""


def is_site(label):
    return any(w in label for w in ("site", "Dashboard"))


def node(p):
    links = p["links"]
    main = next((x for x in links if is_site(x[0])), links[0])
    rest = "".join(a(u, label) for label, u in links if [label, u] != main)
    crates = f' data-crates="{" ".join(p["crates"])}"' if "app" in p else ""
    title = f'<span class="n-title">{a(main[1], p["title"])}</span>'
    finding = f'<span class="n-what">{e(p["finding"])}</span>'
    opening = f'<li class="node" id="{p["slug"]}"{crates}>'
    if "results" not in p:
        return f"{opening}{title}{finding}{rest}</li>"
    methods = "".join(f"<li>{e(m)}</li>" for m in p["methods"])
    results = "".join(f"<li>{e(r)}</li>" for r in p["results"])
    return f"""{opening}<details>
<summary>{title}{finding}</summary>
<div class="n-body">
<dl>
<div><dt>Question</dt><dd>{e(p["problem"])}</dd></div>
<div><dt>Methods</dt><dd><ul>{methods}</ul></dd></div>
<div><dt>Approach</dt><dd>{e(p["approach"])}</dd></div>
<div><dt>Results</dt><dd><ul>{results}</ul></dd></div>
<div><dt>Key result</dt><dd><b>{e(p["stat"])}</b> {e(p["stat_label"])}</dd></div>
<div><dt>Limits</dt><dd>{e(p["limits"])}</dd></div>
<div><dt>My part</dt><dd>{e(p["contribution"])}</dd></div>
</dl>
{f'<p class="links">{rest}</p>' if rest else ""}
</div></details></li>"""


def bars(x):
    sparse, dense = x["group"]

    def bar(v, n):
        return f'<td><div><span style="width:{100 * v / n:.2f}%"></span></div>{v}</td>'

    rows = "".join(
        f'<tr><th scope="row">{e(label)}</th>{bar(s, sparse["n"])}{bar(d, dense["n"])}</tr>'
        for (label, s), (_, d) in zip(sparse["values"], dense["values"], strict=True)
    )
    return f"""<figure>
<figcaption>{a(x["source"], x["title"])}</figcaption>
<table><thead><tr><th>Solver</th><th>Sparse ({sparse["n"]})</th><th>Dense ({dense["n"]})</th></tr></thead>
<tbody>{rows}</tbody></table>
<p>{e(x["subtitle"])}</p></figure>"""


def migration(x):
    values, first = x["moves"], x["first"]
    last = first + len(values) - 1
    peak = max(values)
    peak_year = first + values.index(peak)
    label = f"Moves peaked at {peak:,} in {peak_year}/{(peak_year + 1) % 100:02}"
    columns = "".join(
        f'<li class="{"peak" if v == peak else "flow"}" style="height:{100 * v / peak:.2f}%" title="{y}/{(y + 1) % 100:02}: {v:,} people"></li>'
        for y, v in enumerate(values, first)
    )
    url = next(p["links"][0][1] for p in PR if p.get("canada") == "migration")
    return f"""<figure>
<figcaption>{a(url, "Moves from Ontario to Alberta")}</figcaption>
<ol class="plot" aria-label="{label}">{columns}</ol>
<div class="axis"><span>{first}/{(first + 1) % 100:02}</span><span>{last}/{(last + 1) % 100:02}</span></div>
<p>{label}. Statistics Canada estimates {values[-1]:,} for {last}/{(last + 1) % 100:02} (preliminary).</p></figure>"""


def feature(x, group, chart):
    apps = [p for p in PR if group in p]
    tools = ""
    if group == "app":
        crates = "".join(
            f'<button type="button" class="crate" data-crate="{c["name"]}" aria-pressed="false" title="{e(c["text"])}">{c["name"]}</button>'
            for c in x["crate"]
            if any(c["name"] in p["crates"] for p in apps)
        )
        code = a(x["repo"], "Code") if "site" in x else ""
        tools = f'<p>Highlight applications by Rust crate</p><div class="crates">{crates}{a(x["algorithms"], "Algorithms")}{code}</div>'
    return f"""<section class="feature {group}">
<h3>{a(x.get("site", x["repo"]), x["title"])}</h3>
<p class="lead">{e(x["lead"])}</p>
{chart}
<details class="browse"><summary>{"All applications" if group == "app" else "Dashboards"} ({len(apps)})</summary>
{tools}<ul class="tree">{"".join(node(p) for p in apps)}</ul></details>
</section>"""


def timeline():
    employers = {}
    for job in CV["experience"]:
        start, end = (part.split()[-1] for part in job["dates"].split(" – "))
        years = start if start == end else f"{start}–{end if end == 'Present' else end[-2:]}"
        employers.setdefault(job.get("employer", job["org"]), []).append(years)
    rows = "".join(f"<li><span>{', '.join(periods)}</span>{e(name)}</li>" for name, periods in employers.items())
    return f'<ol class="timeline">{rows}</ol>'


def index():
    assert all(p["subject"] in SUBJECTS for p in PR if "subject" in p)
    assert all(c in {x["name"] for x in FX["crate"]} for p in PR for c in p["crates"]), "unknown crate"
    others = [p for p in PR if "app" not in p and "canada" not in p]
    return (
        head(P["name"], P["intro"][0])
        + f"""<main id="main" class="wrap">
<section id="projects" aria-labelledby="projects-h">
<h2 id="projects-h">Projects</h2>
<div class="features">
{feature(FX, "app", bars(FX["exhibit"]))}
{feature(FX["canada"], "canada", migration(FX["canada"]))}
</div>
<h3 class="group">Other projects</h3>
<ul class="nodes">{"".join(node(p) for p in others)}</ul>
</section>
<section id="experience" aria-labelledby="exp-h">
<h2 id="exp-h">Experience</h2>
{timeline()}
</section>
</main>
"""
        + foot()
    )


def og():
    """The 1200×627 link-preview card, rendered by Edge."""
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="assets/style.css?v=2">
<style>body{{margin:0;width:1200px;height:627px;display:flex;flex-direction:column;justify-content:center;padding:0 96px;box-sizing:border-box}}
h1{{font-size:80px;margin:0 0 24px;letter-spacing:-.03em}}p{{font-size:32px;margin:0;max-width:34ch;color:var(--muted)}}</style></head>
<body><h1>{e(P["name"])}</h1><p>{e(P["intro"][0])}</p></body></html>"""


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
