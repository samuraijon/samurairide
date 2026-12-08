#!/usr/bin/env python3
"""Parse the Kit Index export (data/raw/kit-index/) into CSVs.

Raw stays raw: core.json and brands.txt are the evidence, this script is the
only thing that turns them into tables, so every derived row is reproducible.
"""
import csv, json, os

RAW = "data/raw/kit-index"
OUT = "data/derived"
os.makedirs(OUT, exist_ok=True)

d = json.load(open(f"{RAW}/core.json"))
brands = [l.rstrip("\n").split("|") for l in open(f"{RAW}/brands.txt", encoding="utf-8") if l.strip()]
counts = {}

def w(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f); cw.writerow(header); cw.writerows(rows)
    counts[name] = len(rows)

# K1 brands: name|country|tag|disciplines|founded
w("kit-brands.csv", ["brand", "country", "tag", "disciplines", "founded"],
  [[b[0], b[1] if len(b) > 1 else "", b[2] if len(b) > 2 else "",
    b[3] if len(b) > 3 else "", b[4] if len(b) > 4 else ""] for b in brands])

# K2 2026 suppliers
rows = [[t, s, "Men's WorldTeam"] for t, s in d["men"]]
rows += [[t, s, "Women's WorldTeam"] for t, s in d["women"]]
rows += [[t, s, tier] for t, s, tier in d["extra"]]
w("kit-team-suppliers.csv", ["team", "supplier", "tier"], rows)

# K3 deal timelines (flag 1 = uncertain start/end, 2 = announced future deal)
rows = []
for team, note, deals in d["hist"]:
    for dl in deals:
        brand, start, end, src = dl[0], dl[1], dl[2], dl[3]
        flag = dl[4] if len(dl) > 4 else ""
        rows.append([team, note, brand, start, end, src, flag])
w("kit-deals.csv", ["team", "lineage_note", "brand", "start_year", "end_year", "source_key", "flag"], rows)

# K4 dominant colour per team-season
rows = []
for team, spans in d["col"].items():
    for s in spans:
        rows.append([team, s[0], s[1], s[2], s[3] if len(s) > 3 else ""])
w("kit-team-colours.csv", ["team", "start_year", "end_year", "colour", "source_key"], rows)

# K7 ownership
w("kit-owners.csv", ["group", "note", "brands"], [[o[0], o[1], "; ".join(o[2])] for o in d["own"]])
w("kit-listed.csv", ["company", "ticker", "exchange", "quote", "brands"],
  [[l[0], l[1], l[2], l[3], "; ".join(l[4])] for l in d["listed"]])

# K5 prices and shop censuses
w("kit-prices.csv", ["brand", "product", "year", "price_gbp", "source_key"], d["prices"])
w("kit-shops.csv", ["brand", "url", "mode", "currency", "products",
                    "j_min", "j_q1", "j_med", "j_q3", "j_max",
                    "bb_min", "bb_q1", "bb_med", "bb_q3", "bb_max", "read_date"],
  [[s["b"], s["url"], s["mode"], s["cur"], s["n"], *s["j"], *s["bb"], s["d"]] for s in d["shop"]])

# K6 milestones
w("kit-milestones.csv", ["year", "kind", "event", "source_key"],
  [[y, "skinsuit", t, s] for y, t, s in d["skin"]] + [[y, "fabric-rule", t, s] for y, t, s in d["fab"]])

# 2026 supplier concentration: HHI over men+women WorldTeams only
from collections import Counter
wt = Counter(s for _, s in d["men"] + d["women"])
tot = sum(wt.values())
hhi = round(sum((n / tot * 100) ** 2 for n in wt.values()))
print("brands:", len(brands), "| 2026 suppliers:", len(wt), "over", tot, "WorldTeams | HHI:", hhi)
for f, n in counts.items():
    print(f"  {f:26s} {n:4d} rows")
