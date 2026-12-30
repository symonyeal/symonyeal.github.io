"""Check both sides of the release import without requiring GitHub access."""

import json

import pytest

import build
from qa import facts

TABLE = """| Dataset | 2026-12-21 |
| Data through | 2026-12-12 |
| Rated fights | 81,720 |
| Rated fighters | 34,160 |
| Whole-career coverage | 1,830 of 1,850 eligible fighters (98.9%) |"""
RUN = {"rated_bouts": 81720, "current_fighters": 34160, "career_coverage": {"eligible": 1850, "whole_career_merged": 1830}}


@pytest.mark.parametrize("old,new", [("81,720", "81,643"), ("1,850", "1,840"), ("98.9%", "99.3%"), ("34,160", "81,720")])
def test_stale(old, new):
    assert facts.mma(TABLE, RUN)["eligible"] == 1850
    with pytest.raises(ValueError, match="Release disagrees"):
        facts.mma(TABLE.replace(old, new), RUN)


def test_unrelated_revision():
    data = json.loads(facts.FILE.read_text(encoding="utf-8"))
    expected = facts.measures(data)
    data["factory"]["revision"] = "f" * 40
    assert facts.measures(data) == expected
    data["mma"]["eligible"] += 1
    assert facts.measures(data) != expected


def test_card_inputs():
    data = json.loads(facts.FILE.read_text(encoding="utf-8"))
    data["mma"].update(fights=90001, fighters=40002, covered=11, eligible=20)
    data["factory"]["combined_growth"].update(nodes=12345, dead="44.1%")
    cards, fx = build.projects(data)
    by_slug = {p["slug"]: p for p in cards}
    mma = by_slug["mma-rankings"]
    assert mma["stat"] == "90,001" and "40,002" in mma["finding"]
    assert all(x in mma["results"][0] for x in ("90,001", "40,002", "11 of 20", "55.0%"))
    metabolic = by_slug["metabolic-cut-sets"]
    assert metabolic["stat"] == "44.1%"
    assert any("44.1% on the 12,345-node" in line for line in metabolic["results"])
    assert fx["exhibit"]["group"] == data["factory"]["biqmac"]


FLOWS = 'const atlas={"names":["Alberta","Ontario"],"years":{"2001":[[null,5],[7,null]],"2000":[[null,4],[6,null]]}};'


def test_migration():
    assert facts.migration(FLOWS) == {"first": 2000, "moves": [6, 7]}
    with pytest.raises(ValueError, match="Missing migration years"):
        facts.migration(FLOWS.replace('"2001"', '"2002"'))
    with pytest.raises(ValueError, match="Invalid migration counts"):
        facts.migration(FLOWS.replace("[7,null]", "[0,null]"))


def test_migration_chart():
    data = json.loads(facts.FILE.read_text(encoding="utf-8"))
    data["canada"].update(first=1990, moves=[3, 9, 5])
    _, fx = build.projects(data)
    html = build.migration(fx["canada"])
    assert "peaked at 9 in 1991/92" in html and "5 for 1992/93" in html
