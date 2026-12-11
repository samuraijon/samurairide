#!/usr/bin/env python3
"""
bikebook_groupset_price.py - DT-051: the price ladder of groupset series.

Source: Bike Book (bikeindex/bikebook), CC BY-SA 4.0, SRC-023.
One JSON file per model under vehicle_models/<make>/<year>/<model>.json.

Rule:
  * pedal bikes only (propulsion == ["foot-pedal"]), complete bikes only;
  * original list price in USD, model years 2015-2026, 100-30,000 USD
    (Bike Book stores cents, so the value is divided by 100);
  * groupset label = manufacturer + " " + series, trimmed;
  * a series stays only with at least 100 priced model-years.

Writes data/derived/bike-groupset-price.csv, its manifest and
verification/bike-groupset-price.txt.

This is a description of list prices, not of what buyers paid. The series mix is
not controlled for frame material, year or category.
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
OUT = ROOT / "data" / "derived" / "bike-groupset-price.csv"
RAW = pathlib.Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ROOT / "data/raw/bikebook/vehicle_models")
)
LICENCE = "CC BY-SA 4.0 (Bike Book)"
MIN_N = 100


def pct(values: list[float], q: float) -> float:
    """Linear-interpolated order statistic, the rule used elsewhere on the site."""
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    prices: dict[str, list[float]] = defaultdict(list)
    years: dict[str, set[int]] = defaultdict(set)
    models: dict[str, set[str]] = defaultdict(set)
    used = 0
    missing_label = 0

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
        gs = bike.get("groupset") or {}
        label = f"{gs.get('manufacturer') or ''} {gs.get('series') or ''}".strip()
        if not label:
            missing_label += 1
            continue
        bike_id = bike.get("id") or path.stem
        for year, payload in (bike.get("years") or {}).items():
            if not str(year).isdigit() or not isinstance(payload, dict):
                continue
            year = int(year)
            if not (2015 <= year <= 2026):
                continue
            if (payload.get("original_msrp_currency") or "") != "USD":
                continue
            value = payload.get("original_msrp")
            if not isinstance(value, (int, float)) or value <= 0:
                continue
            usd = float(value) / 100
            if not (100 <= usd <= 30000):
                continue
            prices[label].append(usd)
            years[label].add(year)
            models[label].add(bike_id)
            used += 1

    rows = []
    for label, values in prices.items():
        if len(values) < MIN_N:
            continue
        brand = label.split(" ")[0]
        series = label[len(brand):].strip()
        rows.append({
            "brand": brand,
            "series": series,
            "label": label,
            "models": len(models[label]),
            "model_years": len(values),
            "median_usd": round(statistics.median(values)),
            "p25_usd": round(pct(values, 0.25)),
            "p75_usd": round(pct(values, 0.75)),
            "min_usd": round(min(values)),
            "max_usd": round(max(values)),
            "first_year": min(years[label]),
            "last_year": max(years[label]),
            "licence": LICENCE,
        })
    rows.sort(key=lambda r: r["median_usd"])

    if not rows:
        raise SystemExit("no groupset series reached the minimum sample")

    fields = ["brand", "series", "label", "models", "model_years", "median_usd",
              "p25_usd", "p75_usd", "min_usd", "max_usd", "first_year", "last_year",
              "licence"]
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    kept_years = sum(r["model_years"] for r in rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-051",
        "path": "data/derived/bike-groupset-price.csv",
        "recipe": "scripts/bikebook_groupset_price.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "pedal bikes only, propulsion exactly foot-pedal; complete bikes only",
            "original_msrp in USD, model years 2015-2026, 100-30000 USD; cents divided by 100",
            "groupset label is manufacturer plus series, trimmed",
            "a series is kept at 100 or more priced model-years",
            "p25 and p75 are linear-interpolated order statistics",
            "list prices, not transaction prices; no control for frame material, year or category",
        ],
        "coverage": {
            "priced_model_years_used": kept_years,
            "series_kept": len(rows),
            "models_without_a_groupset_label": missing_label,
            "min_sample_per_series": MIN_N,
        },
    }
    (ROOT / "data" / "derived" / "bike-groupset-price.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "DT-051 groupset price ladder - verification",
        "generated 2026-12-11",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"priced model-years used {kept_years}",
        f"models without a groupset label {missing_label}",
    ]
    for r in sorted(rows, key=lambda x: x["median_usd"]):
        lines.append(
            f"{r['label'][:24]:<24} n={r['model_years']:>5} median=${r['median_usd']:>6,} "
            f"p25=${r['p25_usd']:>6,} p75=${r['p75_usd']:>6,}")
    lines.append("RESULT: PASS" if len(rows) > 0 else "RESULT: FAIL")
    (ROOT / "verification" / "bike-groupset-price.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} series, {kept_years} priced model-years, sha256 {digest[:16]}...")
    for r in rows:
        print(f"  {r['label'][:22]:<22} n={r['model_years']:>5} median=${r['median_usd']:>6,} p25=${r['p25_usd']:>6,} p75=${r['p75_usd']:>6,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
