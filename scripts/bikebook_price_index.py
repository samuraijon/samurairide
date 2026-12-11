#!/usr/bin/env python3
"""Same-model, chained price index from the Bike Book catalogue.

Bike Book (bikeindex/bikebook, CC BY-SA 4.0) publishes one JSON file per
model under vehicle_models/<make>/<year>/<model>.json. The checkout is not
committed; this recipe reads a local copy and writes one small table.

Why chain the index: a median of each group's index to its own first year
is pulled down by every group that is in its first year, so it sits at 100
for as long as new groups keep arriving. A chain avoids that. For each pair
of consecutive years, take the median price change among the groups priced
in both years, then carry the index forward:

    index[y] = index[y-1] * (1 + median_change[y] / 100)

A group only enters a link when it has a price in both years, so a new or
missing group cannot move that link.

Rules:
  * type=bike, propulsion exactly ['foot-pedal'], complete bikes only;
  * a group is model_group, or model when model_group is empty;
  * USD list price only, 2010-2026, 100-30000 after cents / 100;
  * a group-year price is the median across that group's models in the year;
  * a group stays only with a priced year in 4 or more distinct years;
  * 2010 is the base, set to 100.

Output: data/derived/bike-price-index.csv
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "bike-price-index.csv"
RAW = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ROOT / "data/raw/bikebook/vehicle_models")
)
LICENCE = "CC BY-SA 4.0 (Bike Book)"
FIRST_YEAR, LAST_YEAR = 2010, 2026
MIN_YEARS = 4


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    group_year_prices: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    models_read = 0
    model_years_with_price = 0

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if (bike.get("propulsion") or []) != ["foot-pedal"]:
            continue
        if bike.get("model_configuration") != "complete":
            continue
        group = (bike.get("model_group") or bike.get("model") or "").strip()
        if not group:
            continue
        models_read += 1
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        for year_key, payload in years.items():
            if not str(year_key).isdigit() or not isinstance(payload, dict):
                continue
            year = int(year_key)
            if not FIRST_YEAR <= year <= LAST_YEAR:
                continue
            if (payload.get("original_msrp_currency") or "").strip() != "USD":
                continue
            value = payload.get("original_msrp")
            # Bike Book stores the amount in cents.
            if not isinstance(value, (int, float)) or value <= 0:
                continue
            price = float(value) / 100
            if not 100 <= price <= 30000:
                continue
            group_year_prices[group][year].append(price)
            model_years_with_price += 1

    # One price per group and year: the median of that group's models.
    group_year: dict[str, dict[int, float]] = {}
    dropped_groups = 0
    for group, years in group_year_prices.items():
        if len(years) < MIN_YEARS:
            dropped_groups += 1
            continue
        group_year[group] = {y: statistics.median(v) for y, v in years.items()}

    # Chain the index through consecutive years, matched groups only.
    index = 100.0
    rows = []
    links = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        if year == FIRST_YEAR:
            rows.append(
                {
                    "year": year,
                    "matched_groups": sum(1 for ys in group_year.values() if year in ys),
                    "median_change_pct": "",
                    "index": round(index, 1),
                }
            )
            continue
        changes = []
        for ys in group_year.values():
            if year in ys and (year - 1) in ys:
                changes.append((ys[year] / ys[year - 1] - 1) * 100)
        if changes:
            change = statistics.median(changes)
            index = index * (1 + change / 100)
            links.append(change)
            rows.append(
                {
                    "year": year,
                    "matched_groups": len(changes),
                    "median_change_pct": round(change, 2),
                    "index": round(index, 1),
                }
            )
        else:
            rows.append(
                {
                    "year": year,
                    "matched_groups": 0,
                    "median_change_pct": "",
                    "index": round(index, 1),
                }
            )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    group_years_used = sum(len(ys) for ys in group_year.values())
    links_with_data = [r for r in rows if r["matched_groups"] > 0]

    meta = {
        "id": "DT-054",
        "path": "data/derived/bike-price-index.csv",
        "recipe": "scripts/bikebook_price_index.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "type=bike, propulsion exactly ['foot-pedal'], model_configuration='complete'",
            "a group is model_group, or model when model_group is empty",
            "USD list price only, 2010-2026, 100-30000 after cents / 100",
            "a group-year price is the median across that group's models in the year",
            "a group stays only with a priced year in 4 or more distinct years",
            "the index is chained: each year's median change is taken only across groups priced in that year and the year before",
            "2010 is the base, set to 100",
        ],
        "coverage": {
            "files": len(files),
            "complete_pedal_models": models_read,
            "model_years_with_usd_price": model_years_with_price,
            "groups_kept": len(group_year),
            "groups_dropped_under_4_years": dropped_groups,
            "group_years_used": group_years_used,
            "links_with_data": len(links_with_data),
            "years": len(rows),
            "median_link_change_pct": round(statistics.median(links), 2) if links else None,
            "share_of_groups_rising_pct": round(
                sum(1 for ys in group_year.values() if ys[max(ys)] > ys[min(ys)])
                / len(group_year)
                * 100,
                1,
            )
            if group_year
            else 0,
        },
    }
    (ROOT / "data" / "derived" / "bike-price-index.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "DT-054 same-model chained bike price index - verification",
        "generated 2026-12-11",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"groups {len(group_year)}; group-years {group_years_used}",
        f"models {models_read}; model-years with a USD price {model_years_with_price}",
        f"groups dropped under {MIN_YEARS} priced years {dropped_groups}",
        f"links with data {len(links_with_data)}",
        f"median link change {meta['coverage']['median_link_change_pct']}%; groups rising {meta['coverage']['share_of_groups_rising_pct']}%",
    ]
    for row in rows:
        lines.append(
            f"{row['year']} matched={row['matched_groups']:>3} change={row['median_change_pct']} "
            f"index={row['index']}"
        )
    ok = (
        len(rows) == LAST_YEAR - FIRST_YEAR + 1
        and rows[0]["index"] == 100.0
        and rows[-1]["index"] > 0
        and len(links_with_data) >= 10
    )
    lines.append("RESULT: PASS" if ok else "RESULT: FAIL")
    (ROOT / "verification" / "bike-price-index.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"rows {len(rows)}; groups {len(group_year)}; group-years {group_years_used}")
    print(f"sha256 {digest}")
    print(f"median link change {meta['coverage']['median_link_change_pct']}%; groups rising {meta['coverage']['share_of_groups_rising_pct']}%")
    for row in rows:
        print(row)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
