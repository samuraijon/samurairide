#!/usr/bin/env python3
"""Second pass over Kit Index: teams, women's timelines, verification, legends."""
import csv, json, os
from collections import Counter

RAW, OUT = "data/raw/kit-index", "data/derived"
d = json.load(open(f"{RAW}/core2.json"))
counts = {}

def w(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f); cw.writerow(header); cw.writerows(rows)
    counts[name] = len(rows)

w("kit-teams.csv", ["team", "supplier", "tier", "years_text", "source_key"], d["teams"])

rows = []
for team, spans in d["wcol"].items():
    for s in spans:
        rows.append([team, s[0], s[1], s[2], s[3] if len(s) > 3 else ""])
w("kit-women-colours.csv", ["team", "start_year", "end_year", "colour", "source_key"], rows)

rows = []
for team, note, deals in d["whist"]:
    for dl in deals:
        rows.append([team, note, dl[0], dl[1], dl[2], dl[3], dl[4] if len(dl) > 4 else ""])
w("kit-women-deals.csv", ["team", "lineage_note", "brand", "start_year", "end_year", "source_key", "flag"], rows)

w("kit-verify.csv", ["brand", "status", "own_url", "independent_url", "note"],
  [[b, v[0], v[1], v[2], v[3]] for b, v in d["verify"].items()])

w("kit-colour-families.csv", ["family", "hex"], [[k, v] for k, v in d["famc"].items()])
w("kit-tag-legend.csv", ["code", "label"], [[k, v] for k, v in d["tag"].items()])
w("kit-discipline-legend.csv", ["code", "label"], [[k, v] for k, v in d["disc"].items()])
w("kit-regions.csv", ["region", "country"], [[r, c] for r, cs in d["reg"].items() for c in cs])

w("kit-price-pairs.csv", ["category", "premium_brand", "premium_price", "value_brand", "value_price", "multiple"],
  [[a, b, c, e, f, round(c / f, 2)] for a, b, c, e, f in d["alt"]])

w("kit-santic-prices.csv", ["product", "full_price", "sale_price", "discount_pct"],
  [[p, f, s, round((1 - s / f) * 100, 1)] for p, f, s in d["santic"]])

rows = []
for country, note, deals in d["nath"]:
    for dl in deals:
        rows.append([country, dl[0], dl[1], dl[2], dl[3], dl[4] if len(dl) > 4 else ""])
w("kit-national-deals.csv", ["country", "brand", "start_year", "end_year", "source_key", "flag"], rows)

w("kit-brand-sets.csv", ["set", "brand"], [[k, b] for k, bs in d["sets"].items() for b in bs])
w("kit-profile-facets.csv", ["key", "label"], d["fac"])

for f, n in counts.items():
    print(f"  {f:28s} {n:4d} rows")

# what the legends unlock
brands = [l.rstrip("\n").split("|") for l in open(f"{RAW}/brands.txt", encoding="utf-8") if l.strip()]
tagc, discc = Counter(), Counter()
for b in brands:
    for ch in (b[2] if len(b) > 2 else ""):
        tagc[ch] += 1
    for ch in (b[3] if len(b) > 3 else ""):
        discc[ch] += 1
print("\nbrands by tag:", [(d['tag'].get(k, k), v) for k, v in tagc.most_common(6)])
print("brands by discipline:", [(d['disc'].get(k, k), v) for k, v in discc.most_common(4)])
teams = d["teams"]
print("team tiers:", Counter(t[2] for t in teams).most_common())
