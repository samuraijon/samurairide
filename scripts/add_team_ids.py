#!/usr/bin/env python3
"""Give every team-bearing table a canonical team_id (GR-011).

Joins by display name break the moment a team is renamed, and "Lidl-Trek",
"Lidl-Trek women" and "Lidl-Trek Future Racing" were three unrelated strings.
A slug is not a full entity model, but it is stable, greppable and unique.
"""
import csv, hashlib, re

def slug(name):
    s = name.lower().replace("//", " ").replace("&", " and ").replace("–", " ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "unknown"

TABLES = ["kit-teams", "kit-deals", "kit-women-deals", "kit-team-colours", "kit-women-colours"]
registry = {}

for t in TABLES:
    path = f"data/derived/{t}.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    fields = [k for k in rows[0].keys() if k not in ("team_id", "supplier_status")]
    header = ["team_id"] + fields + (["supplier_status"] if t == "kit-teams" else [])
    out = []
    for r in rows:
        tid = slug(r["team"])
        registry[tid] = r["team"]
        rec = {"team_id": tid}
        for k in fields:
            rec[k] = r.get(k, "")
        if t == "kit-teams":
            rec["supplier_status"] = "sourced" if (r.get("supplier") or "").strip() else "no supplier found 2026-12-07"
        out.append(rec)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader(); w.writerows(out)

with open("data/derived/team-registry.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["team_id", "display_name"])
    for tid, name in sorted(registry.items()):
        w.writerow([tid, name])

print(f"team-registry: {len(registry)} teams")

# manifests cover the tables, so their hashes must follow the new columns
for manifest, names in [
    ("data/derived/kit-index-manifest.csv",
     ["kit-brands","kit-team-suppliers","kit-deals","kit-team-colours","kit-owners",
      "kit-listed","kit-prices","kit-shops","kit-milestones"]),
    ("data/derived/kit-index-manifest-2.csv",
     ["kit-teams","kit-women-colours","kit-women-deals","kit-verify","kit-colour-families",
      "kit-tag-legend","kit-discipline-legend","kit-regions","kit-price-pairs",
      "kit-santic-prices","kit-national-deals","kit-brand-sets","kit-profile-facets"]),
]:
    total = 0
    with open(manifest, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["file", "sha256", "rows"])
        for n in names:
            p = f"data/derived/{n}.csv"
            rows = sum(1 for _ in open(p, encoding="utf-8")) - 1
            total += rows
            w.writerow([p, hashlib.sha256(open(p, "rb").read()).hexdigest(), rows])
    print(f"{manifest}: {total} rows")

# register hashes follow the manifests
p = "data/register.csv"; rows = list(csv.reader(open(p))); h = rows[0]
for r in rows:
    if r and r[0] in ("DT-004", "DT-006"):
        m = "data/derived/kit-index-manifest.csv" if r[0] == "DT-004" else "data/derived/kit-index-manifest-2.csv"
        r[h.index("sha256")] = hashlib.sha256(open(m, "rb").read()).hexdigest()
with open(p, "w", newline="") as f: csv.writer(f).writerows(rows)

# new coverage figure
print("teams without a supplier:", sum(1 for r in csv.DictReader(open("data/derived/kit-teams.csv")) if r["supplier_status"].startswith("no supplier")))
