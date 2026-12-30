"""Import named claims from committed project releases. Run with --check before publishing."""

import argparse
import json
import re
import subprocess
from datetime import date
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "content" / "facts.json"


def revision(repo):
    return subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()


def read(repo, rev, path):
    return subprocess.check_output(["git", "-C", repo, "show", f"{rev}:{path}"]).decode("utf-8")


def row(text, label):
    rows = [[v.strip() for v in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    matches = [r[1:] for r in rows if r[0] == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one row for {label}, found {len(matches)}")
    return matches[0]


def mma(table, run):
    coverage = run["career_coverage"]
    n, total = coverage["whole_career_merged"], coverage["eligible"]
    bouts, fighters = run["rated_bouts"], run["current_fighters"]
    if not 0 <= n <= total or min(total, bouts, fighters) <= 0:
        raise ValueError("Invalid rating population")
    for key, value in [
        ("Rated fights", f"{bouts:,}"),
        ("Rated fighters", f"{fighters:,}"),
        ("Whole-career coverage", f"{n:,} of {total:,} eligible fighters ({n / total:.1%})"),
    ]:
        if row(table, key) != [value]:
            raise ValueError(f"Release disagrees with rating_run.json for {key}")
    return {
        "snapshot": date.fromisoformat(row(table, "Dataset")[0]).isoformat(),
        "through": date.fromisoformat(row(table, "Data through")[0]).isoformat(),
        "fights": bouts,
        "fighters": fighters,
        "covered": n,
        "eligible": total,
    }


def exhibit(text):
    groups = [{"label": f"{kind} graphs", "values": []} for kind in ("Sparse", "Dense")]
    for name, pattern in [
        ("Factory", r"\| qof \| frozen \(binary 679a8863\) \|"),
        ("SCIP 10", r"\| SCIP 10 \|"),
        ("HiGHS 1.15.1", r"\| HiGHS 1\.15\.1 \|"),
    ]:
        matches = re.findall("^" + pattern + r" (\d+)/64 \| [^|\n]+ \| (\d+)/194 \|", text, re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous held-out results for {name}")
        for group, n, count in zip(groups, (64, 194), matches[0], strict=True):
            if int(count) > n:
                raise ValueError("Certified count exceeds population")
            group["n"] = n
            group["values"].append([name, int(count)])
    return groups


def later(text):
    """The qof-auto run, tested after the pre-registered comparison, and the largest overrun of each run."""
    found = re.findall(r"^\| qof-auto \| f187700 \(binary 150f3730\) \| (\d+)/64 \| [^|\n]+ \| (\d+)/194 \|", text, re.MULTILINE)
    over = re.findall(
        r"^One-core overruns: .*?the largest (\d+(?:\.\d+)?) s \(\w+\); the frozen held-out run of `qof` had \d+ and \d+, "
        r"the largest (\d+(?:\.\d+)?) s",
        text,
        re.MULTILINE,
    )
    if len(found) != 1 or len(over) != 1:
        raise ValueError("Missing or ambiguous qof-auto results")
    return {"sparse": int(found[0][0]), "dense": int(found[0][1]), "over": over[0][0], "frozen_over": over[0][1]}


def migration(text):
    """Moves from Ontario to Alberta per year, from the migration app's published data."""
    head = "const atlas="
    if not text.startswith(head):
        raise ValueError("Unexpected flows.js layout")
    atlas = json.loads(text[len(head) :].strip().rstrip(";"))
    names, years = atlas["names"], sorted(atlas["years"], key=int)
    origin, destination = names.index("Ontario"), names.index("Alberta")
    if [int(y) for y in years] != list(range(int(years[0]), int(years[-1]) + 1)):
        raise ValueError("Missing migration years")
    moves = [atlas["years"][y][origin][destination] for y in years]
    if not all(isinstance(v, int) and v > 0 for v in moves):
        raise ValueError("Invalid migration counts")
    return {"first": int(years[0]), "moves": moves}


def snapshot(rankings, factory, canada):
    r, f, c = revision(rankings), revision(factory), revision(canada)
    table = read(rankings, r, "README.md")
    day = date.fromisoformat(row(table, "Dataset")[0]).isoformat()
    run = json.loads(read(rankings, r, f"data/snapshots/{day}/rating_run.json"))
    evidence = read(factory, f, "apps/metabolic/EVIDENCE.md")
    nodes, dead, *_ = row(evidence, "A combined-growth")
    if not re.fullmatch(r"\d+(?:\.\d+)?%", dead) or not 0 <= float(dead[:-1]) <= 100:
        raise ValueError("Invalid dead subtree percentage")
    return {
        "version": 1,
        "mma": dict(revision=r, **mma(table, run)),
        "factory": {
            "revision": f,
            "combined_growth": {"nodes": int(nodes.replace(",", "")), "dead": dead},
            "biqmac": exhibit(read(factory, f, "docs/BIQMAC.md")),
            "biqmac_later": later(read(factory, f, "docs/BIQMAC.md")),
        },
        "canada": dict(revision=c, **migration(read(canada, c, "apps/migration/site/flows.js"))),
    }


def measures(data):
    """Keep provenance in the snapshot but compare only published inputs across releases."""
    return (
        data["version"],
        *({k: v for k, v in data[project].items() if k != "revision"} for project in ("mma", "factory", "canada")),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rankings", type=Path)
    parser.add_argument("factory", type=Path)
    parser.add_argument("canada", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    facts = snapshot(args.rankings, args.factory, args.canada)
    if args.check:
        if measures(facts) != measures(json.loads(FILE.read_text(encoding="utf-8"))):
            raise SystemExit("Published inputs differ from the pinned facts. Review the release before refreshing.")
    else:
        FILE.write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8", newline="\n")
