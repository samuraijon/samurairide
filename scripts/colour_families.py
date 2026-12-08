#!/usr/bin/env python3
"""CH-005 input: one row per team-season, with a colour family and a sourced flag.

The Kit Index records a dominant colour per team-season span (72 men's spans,
49 women's). `colour-share.csv` expanded them per raw colour, which gave CH-005
thirteen names to choose six from. This table keeps every team-season as a row
and adds a family, so the chart can draw the whole field and distinguish a span
that carries a source key from one the Kit Index marks as editorial.

Mapping (13 names -> the Kit Index's 12 families). The two blues and silver are
the only judgement calls, and they are recorded here so the merge is a rule and
not a chart-time accident:
  light blue -> blue, turquoise -> blue, silver -> grey.
"""
import csv
from collections import OrderedDict

FAMILY_OF = {
    "black": "black",
    "navy": "navy",
    "blue": "blue",
    "light blue": "blue",
    "turquoise": "blue",
    "green": "green",
    "white": "white",
    "grey": "grey",
    "silver": "grey",
    "red": "red",
    "pink": "pink",
    "purple": "purple",
    "yellow": "yellow",
    "orange": "orange",
    "brown": "brown",
}

# The 12 families and their display hex, read from the registered palette file so
# the page and this script cannot drift apart.
families = OrderedDict()
with open("data/derived/kit-colour-families.csv", encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        families[row["family"]] = row["hex"]

rows = []
unmapped = set()
for path, sex in (
    ("data/derived/kit-team-colours.csv", "men"),
    ("data/derived/kit-women-colours.csv", "women"),
):
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            colour = r["colour"].strip()
            key = colour.lower()
            family = FAMILY_OF.get(key)
            if family is None:
                unmapped.add(colour)
                continue
            start, end = int(float(r["start_year"])), int(float(r["end_year"]))
            for season in range(start, end + 1):
                rows.append(
                    [
                        sex,
                        season,
                        r["team_id"],
                        r["team"],
                        colour,
                        family,
                        "yes" if (r.get("source_key") or "").strip() else "no",
                    ]
                )

rows.sort(key=lambda r: (r[0], r[1], r[5], r[3]))
with open("data/derived/colour-teams.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["sex", "season", "team_id", "team", "colour", "family", "sourced"])
    w.writerows(rows)

if unmapped:
    raise SystemExit("unmapped colour names: %s" % sorted(unmapped))

print(f"colour-teams.csv: {len(rows)} team-seasons, {len(families)} families")
for sex in ("men", "women"):
    sub = [r for r in rows if r[0] == sex]
    seasons = sorted({r[1] for r in sub})
    print(
        f"  {sex}: {len(sub)} team-seasons, {len(seasons)} seasons "
        f"{seasons[0]}-{seasons[-1]}, {len({r[2] for r in sub})} teams, "
        f"{sum(1 for r in sub if r[6] == 'yes')} sourced rows"
    )

# Sanity: each season's families must sum to its team count exactly once.
for sex in ("men", "women"):
    for season in sorted({r[1] for r in rows if r[0] == sex}):
        teams = {r[2] for r in rows if r[0] == sex and r[1] == season}
        fams = {r[5] for r in rows if r[0] == sex and r[1] == season}
        assert len(teams) == len([r for r in rows if r[0] == sex and r[1] == season]), (
            f"{sex} {season}: a team-season is split across families"
        )
        assert fams <= set(families), f"{sex} {season}: unknown family"
print("sanity: one row per team-season, all families known")
