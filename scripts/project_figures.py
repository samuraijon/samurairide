#!/usr/bin/env python3
"""Compute every figure quoted in PLAN §27, from files, and rewrite the blocks.

The status section exists to stop the plan overstating what exists. A hand-typed
table in that section failed exactly that test (it claimed 2,355 kit rows; the
manifests say 860). So the numbers are now generated and qms-check compares the
plan against this file.

Two blocks are generated:
  FIGURES   one row per measured quantity, straight from the files
  BRANCHES  charts published per §3 branch, joined from src/lib/branches.ts and
            data/charts.csv; the join fails loudly if a registered chart appears
            in no branch or a branch names a chart that is not registered.
"""
import csv, json, re, sys, zipfile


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
# The 107 MB GPX deposit is not committed (data/raw is ignored), so a fresh clone
# has no zip. The member counts are recorded in a small committed file: written
# from the zip when it is present, read from the file when it is not. Without
# this, qms-check failed in a clean clone and an auditor could not reproduce the
# gate at all.
import os

DEPOSIT = "data/derived/gpx-deposit.json"
ZIP = "data/raw/ugent/gpx_files.zip"
if os.path.exists(ZIP):
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    deposit = {
        "members": len(names),
        "gpx": sum(1 for n in names if n.lower().endswith(".gpx")),
        "source": ZIP,
        "note": "Counted from the deposit zip; the zip itself is not committed (data/raw is ignored).",
    }
    with open(DEPOSIT, "w", encoding="utf-8") as fh:
        json.dump(deposit, fh, indent=1, sort_keys=True)
        fh.write("\n")
else:
    with open(DEPOSIT, encoding="utf-8") as fh:
        deposit = json.load(fh)
f["deposit_members"] = deposit["members"]
f["deposit_gpx"] = deposit["gpx"]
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
   "deposit_members": ("Files inside the GPX deposit zip", "`data/derived/gpx-deposit.json`"),
  "deposit_gpx": ("…of which are GPX", "`data/derived/gpx-deposit.json`"),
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

# ---------------------------------------------------------------------------
# Charts by branch. The authority for which chart belongs to which branch is
# src/lib/branches.ts, because that is what the branch pages render. Joining it
# to data/charts.csv means a chart cannot be published yet sit on no branch, and
# a branch cannot name a chart that has no registry row.
# ---------------------------------------------------------------------------
chart_ids = [r["id"] for r in csv.DictReader(open("data/charts.csv", encoding="utf-8"))]
ts = open("src/lib/branches.ts", encoding="utf-8").read()
branch_blocks = re.findall(r"^  \{\n(.*?)^  \},$", ts, flags=re.S | re.M)
by_branch = []
for b in branch_blocks:
    name = re.search(r"name: '([^']+)'", b)
    ids = re.findall(r"id: '(CH-\d+)'", b)
    if name and ids is not None:
        by_branch.append((name.group(1), ids))
listed = [cid for _, ids in by_branch for cid in ids]
if sorted(listed) != sorted(chart_ids):
    missing = sorted(set(chart_ids) - set(listed))
    ghost = sorted(set(listed) - set(chart_ids))
    print(f"branch join failed: {len(listed)} listed vs {len(chart_ids)} registered")
    if missing:
        print("  registered but on no branch: " + ", ".join(missing))
    if ghost:
        print("  named on a branch but not registered: " + ", ".join(ghost))
    sys.exit(1)

blines = ["<!-- BRANCHES:BEGIN -->",
          "| Branch | Charts | Chart IDs |", "|---|---|---|"]
for name, ids in by_branch:
    blines.append(f"| {name} | {len(ids)} | {' · '.join(ids) if ids else '—'} |")
blines.append(f"| **Total** | **{len(listed)}** | |")
blines.append("<!-- BRANCHES:END -->")
bblock = "\n".join(blines)

plan = open("PLAN-V4.md", encoding="utf-8").read()
m = re.search(r"<!-- FIGURES:BEGIN -->.*?<!-- FIGURES:END -->", plan, flags=re.S)
bm = re.search(r"<!-- BRANCHES:BEGIN -->.*?<!-- BRANCHES:END -->", plan, flags=re.S)

if "--check" in sys.argv:
    if not m:
        print("PLAN has no figures block")
        sys.exit(1)
    if not bm:
        print("PLAN has no branches block")
        sys.exit(1)
    if m.group(0) != block:
        print("PLAN §27 figures are stale; run: python3 scripts/project_figures.py")
        sys.exit(1)
    if bm.group(0) != bblock:
        print("PLAN §27 branch table is stale; run: python3 scripts/project_figures.py")
        sys.exit(1)
    print("PLAN §27 figures (%d measures) and branch table (%d charts) match the files" % (len(f), len(listed)))
    sys.exit(0)

if m:
    plan = plan[:m.start()] + block + plan[m.end():]
if bm:
    bm = re.search(r"<!-- BRANCHES:BEGIN -->.*?<!-- BRANCHES:END -->", plan, flags=re.S)
    plan = plan[:bm.start()] + bblock + plan[bm.end():]
else:
    m = re.search(r"<!-- FIGURES:END -->", plan)
    plan = plan[:m.end()] + "\n\n" + bblock + plan[m.end():]
open("PLAN-V4.md", "w", encoding="utf-8").write(plan)
print("figures block refreshed" if m else "no figures block in the plan yet")
print("branch table refreshed: " + ", ".join(f"{n} {len(i)}" for n, i in by_branch))
