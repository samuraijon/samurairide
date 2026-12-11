#!/usr/bin/env python3
"""bikebook_price_gap.py - DT-056: like-for-like price gap for five features.

Bike Book (bikeindex/bikebook, CC BY-SA 4.0) publishes one JSON file per model.
This recipe compares list prices inside a category and a model year, so the
category and the year cannot drive the gap. It is a matched comparison of
medians, not a regression and not a causal estimate.

A cell is one category and one year. A feature is counted only when each side
of the cell holds at least five models:

  carbon frame     composite against aluminium
  hydraulic disc   hydraulic disc against rim brakes
  twelve speeds    12 or more rear speeds against 11 or fewer
  700c wheels      bsd 622 against bsd 584 (650b)
  electronic       an electronic groupset against a mechanical one

For each cell the ratio is median(has) / median(base) * 100. The feature row
takes the median ratio across its cells, with p25 and p75.

Writes data/derived/bike-price-gap.csv. The raw checkout is not committed; pass
a local vehicle_models path as argv[1].
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import statistics
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = pathlib.Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ROOT / "data/raw/bikebook/vehicle_models")
)
OUT = ROOT / "data" / "derived" / "bike-price-gap.csv"

CATEGORY = {
    "road-biking": "road",
    "road-endurance-sportive": "road",
    "road-aero": "road",
    "road-climbing": "road",
    "road-all-road": "road",
    "road-triathlon": "road",
    "road-time-trial": "road",
    "atb-gravel": "gravel",
    "atb-cyclocross": "gravel",
    "road-bike-touring": "gravel",
    "road-randonneuring": "gravel",
    "atb-bike-touring": "gravel",
    "atb": "gravel",
    "mtb": "mountain",
    "mtb-cross-country": "mountain",
    "mtb-trail-all-mountain": "mountain",
    "mtb-enduro": "mountain",
    "mtb-downhill": "mountain",
    "mtb-freeride": "mountain",
    "mtb-bikepacking": "mountain",
    "commuting": "city",
    "cargo": "city",
    "bmx": "bmx",
    "bmx-race": "bmx",
    "bmx-freestyle": "bmx",
    "bmx-cruiser": "bmx",
    "dj": "bmx",
    "dirt-travel": "bmx",
    "track-racing": "track",
}
RIM = {"caliper", "linear-pull", "u-brake", "roller-brake", "coaster-brake"}
LICENCE = "CC BY-SA 4.0 (Bike Book)"

FEATURES = [
    ("carbon frame", "carbon", "aluminium"),
    ("hydraulic disc", "hydraulic disc", "rim brakes"),
    ("twelve speeds", "12 speeds", "11 or fewer"),
    ("700c wheels", "700c", "650b"),
    ("electronic groupset", "electronic", "mechanical"),
]


def side(bike: dict, feature: str) -> str | None:
    if feature == "carbon frame":
        material = (bike.get("frame") or {}).get("material")
        return {"composite": "has", "aluminum": "base"}.get(material)
    if feature == "hydraulic disc":
        types = {(b.get("type") or "") for b in bike.get("brakes") or [] if isinstance(b, dict)}
        if "disc-hydraulic" in types:
            return "has"
        if types & RIM and not any(t.startswith("disc") for t in types):
            return "base"
        return None
    if feature == "twelve speeds":
        speeds = []
        for d in bike.get("drivetrain") or []:
            text = str(d)
            if text.endswith("-rear"):
                part = text[: -len("-rear")]
                if part.isdigit():
                    speeds.append(int(part))
        if not speeds:
            return None
        best = max(speeds)
        return "has" if best >= 12 else "base"
    if feature == "700c wheels":
        bsds = {(w.get("bsd")) for w in bike.get("wheels") or [] if isinstance(w, dict)}
        if 622 in bsds and 584 not in bsds:
            return "has"
        if 584 in bsds and 622 not in bsds:
            return "base"
        return None
    if feature == "electronic groupset":
        electronic = (bike.get("groupset") or {}).get("electronic")
        if electronic is True:
            return "has"
        if electronic is False:
            return "base"
        return None
    return None


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    cells: dict[tuple[str, str, int], dict[str, list[float]]] = defaultdict(lambda: {"has": [], "base": []})
    used: set[str] = set()
    priced = 0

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
        category = CATEGORY.get(bike.get("primary_activity") or "")
        if not category:
            continue
        bike_id = bike.get("id") or path.stem
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        for year_key, payload in years.items():
            if not str(year_key).isdigit() or not isinstance(payload, dict):
                continue
            year = int(year_key)
            if not 2010 <= year <= 2026:
                continue
            if (payload.get("original_msrp_currency") or "") != "USD":
                continue
            value = payload.get("original_msrp")
            if not isinstance(value, (int, float)):
                continue
            price = float(value) / 100
            if not 100 <= price <= 30000:
                continue
            priced += 1
            for feature, _has, _base in FEATURES:
                group = side(bike, feature)
                if group:
                    cells[(feature, category, year)][group].append(price)
                    used.add(f"{bike_id}|{year}")

    rows = []
    for feature, has_label, base_label in FEATURES:
        ratios = []
        has_models = base_models = 0
        for (name, _category, _year), groups in cells.items():
            if name != feature:
                continue
            has, base = groups["has"], groups["base"]
            if len(has) < 5 or len(base) < 5:
                continue
            ratios.append(statistics.median(has) / statistics.median(base) * 100)
            has_models += len(has)
            base_models += len(base)
        if not ratios:
            continue
        ratios.sort()
        rows.append({
            "feature": feature,
            "has_label": has_label,
            "base_label": base_label,
            "cells": len(ratios),
            "has_models": has_models,
            "base_models": base_models,
            "median_ratio_pct": round(statistics.median(ratios), 1),
            "p25_ratio_pct": round(ratios[len(ratios) // 4], 1),
            "p75_ratio_pct": round(ratios[(3 * len(ratios)) // 4], 1),
        })

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-056",
        "path": "data/derived/bike-price-gap.csv",
        "recipe": "scripts/bikebook_price_gap.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "type=bike, propulsion exactly ['foot-pedal'], model_configuration='complete'",
            "USD list price only, 2010-2026, 100-30000 after cents / 100",
            "a cell is one category and one model year; each side needs 5 or more models",
            "ratio = median(has) / median(base) * 100 inside the cell",
            "the feature row is the median ratio across its cells, with p25 and p75",
            "a model with both 622 and 584 wheels is left out of the wheel pair",
            "e-bikes, framesets and non-USD prices are excluded",
        ],
        "coverage": {
            "files": len(files),
            "priced_model_years": priced,
            "model_years_in_a_cell": len(used),
            "features": len(rows),
            "cells": sum(r["cells"] for r in rows),
        },
    }
    (ROOT / "data" / "derived" / "bike-price-gap.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "DT-056 like-for-like price gap - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"priced model-years {priced}; model-years in a cell {len(used)}",
    ]
    for r in rows:
        lines.append(
            f"{r['feature']:<22} cells={r['cells']:>3} has={r['has_models']:>5} base={r['base_models']:>5} "
            f"median={r['median_ratio_pct']}% p25={r['p25_ratio_pct']}% p75={r['p75_ratio_pct']}%"
        )
    lines.append("RESULT: PASS" if rows else "RESULT: FAIL")
    (ROOT / "verification" / "bike-price-gap.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} features, {len(used)} model-years in a cell, sha256 {digest[:16]}...")
    for r in rows:
        print(
            f"  {r['feature']:<22} cells={r['cells']:>3} median={r['median_ratio_pct']}% "
            f"({r['p25_ratio_pct']}-{r['p75_ratio_pct']}%)"
        )
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
