#!/usr/bin/env python3
"""Compute every figure quoted in PLAN §27, from files, and rewrite the block.

The status section exists to stop the plan overstating what exists. A hand-typed
table in that section failed exactly that test (it claimed 2,355 kit rows; the
manifests say 860). So the numbers are now generated and qms-check compares the
plan against this file.
"""
import csv, glob, json, re, sys, zipfile

def rows(p):
    try:
        return sum(1 for _ in open(p, encoding="utf-8")) - 1
    except FileNotFoundError:
        return None

f = {}
f["tour_editions"] = rows("data/derived/tour-winners.csv")
f["corpus_editions"] = rows("data/derived/corpus.csv")
with open("data/derived/corpus.csv", encoding="utf-8") as fh:
    f["corpus_with_results"] = sum(1 for r in csv.DictReader(fh) if (r.get("starters") or "").strip())
f["kit_tables"] = 0
f["kit_rows"] = 0
for m in ("data/derived/kit-index-manifest.csv", "data/derived/kit-index-manifest-2.csv"):
    with open(m, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            f["kit_tables"] += 1
            f["kit_rows"] += int(r["rows"])
f["kit_colour_rows"] = rows("data/derived/kit-colours.csv")
f["kit_images"] = rows("data/derived/kit-images.csv")
f["kit_palette_rows"] = rows("data/derived/kit-palettes.csv")
f["charts"] = rows("data/charts.csv")
f["sources"] = sum(1 for r in csv.DictReader(open("data/register.csv")) if r["kind"] == "source")
f["filings"] = sum(1 for r in csv.DictReader(open("data/register.csv")) if "Companies House" in r["name"] or "NBB" in r["name"])
with zipfile.ZipFile("data/raw/ugent/gpx_files.zip") as z:
    names = z.namelist()
f["deposit_members"] = len(names)
f["deposit_gpx"] = sum(1 for n in names if n.lower().endswith(".gpx"))
f["road_race_years"] = rows("data/derived/uci-road-race-years.csv")
with open("data/derived/uci-road-coverage.csv", encoding="utf-8") as fh:
    cover = list(csv.DictReader(fh))
f["road_placements"] = sum(int(r["ranked_rows"]) for r in cover)
f["road_placement_years"] = len(cover)

json.dump(f, open("data/derived/project-figures.json", "w"), indent=1, sort_keys=True)

LABELS = {
 "tour_editions": ("Tour de France editions held", "`data/derived/tour-winners.csv`"),
 "corpus_editions": ("Pro race editions 2017–2023", "`data/derived/corpus.csv`"),
 "corpus_with_results": ("…of which have results", "`data/derived/corpus.csv`"),
 "kit_tables": ("Kit Index tables held", "the two manifests"),
 "kit_rows": ("Kit Index rows held", "the two manifests"),
 "kit_colour_rows": ("Measured jersey palettes (one hex each)", "`data/derived/kit-colours.csv`"),
 "kit_images": ("Kit images archived and measured", "`data/derived/kit-images.csv`"),
 "kit_palette_rows": ("Palette measurements (8 per image)", "`data/derived/kit-palettes.csv`"),
 "charts": ("Charts published", "`data/charts.csv`"),
 "sources": ("Sources registered", "`data/register.csv`"),
 "filings": ("Statutory filings registered", "`data/register.csv`"),
 "deposit_members": ("Files inside the GPX deposit zip", "`data/raw/ugent/gpx_files.zip`"),
 "deposit_gpx": ("…of which are GPX", "`data/raw/ugent/gpx_files.zip`"),
 "road_race_years": ("Road race-years 2010–2020 (UCI deposit)", "`data/derived/uci-road-race-years.csv`"),
 "road_placements": ("Ranked road placements 2010–2020", "`data/derived/uci-road-coverage.csv`"),
 "road_placement_years": ("…years those placements cover", "`data/derived/uci-road-coverage.csv`"),
}
lines = ["<!-- FIGURES:BEGIN -->",
         "| Measure | Value | Read from |", "|---|---|---|"]
for k in LABELS:
    lines.append(f"| {LABELS[k][0]} | **{f[k]:,}** | {LABELS[k][1]} |")
lines.append("<!-- FIGURES:JSON " + json.dumps(f, sort_keys=True) + " -->")
lines.append("<!-- FIGURES:END -->")
block = "\n".join(lines)

plan = open("PLAN-V4.md", encoding="utf-8").read()
m = re.search(r"<!-- FIGURES:BEGIN -->.*?<!-- FIGURES:END -->", plan, flags=re.S)

if "--check" in sys.argv:
    if not m:
        print("PLAN has no figures block")
        sys.exit(1)
    if m.group(0) != block:
        print("PLAN §27 figures are stale; run: python3 scripts/project_figures.py")
        sys.exit(1)
    print("PLAN §27 figures match the files (%d measures)" % len(f))
    sys.exit(0)

if m:
    open("PLAN-V4.md", "w", encoding="utf-8").write(plan[:m.start()] + block + plan[m.end():])
    print("figures block refreshed")
else:
    print("no figures block in the plan yet")
print(json.dumps(f, indent=0))
