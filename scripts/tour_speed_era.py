#!/usr/bin/env python3
"""Derive DT-009: Tour winner speed against the published era plateaus.

Input  data/derived/tour-winners.csv (DT-001, our own recomputation)
Reference  El Helou N, Berthelot G, Thibault V, Tafflet M, Nassif H, Campion F,
           Hermine O, Toussaint J-F. "Tour de France, Giro, Vuelta, and classic
           European races show a unique progression of road cycling speed in the
           last 20 years." Journal of Sports Sciences 28(7):789-796, 2010.
           DOI 10.1080/02640411003739654  (SRC-011, usage_basis academic-citation)

Only two published numbers are used, and they are model estimates, not rows:
  period 3 (1960-1992) asymptotic mean speed 37.85 km/h
  period 4 (1993-2008) asymptotic mean speed 40.26 km/h
They describe the mean of eleven European races' top ten riders. They are NOT a
Tour-specific forecast, and the chart that consumes this table says so.

No table or figure from the article is reproduced: this file carries our own
recomputed Tour series plus the two cited asymptotes as reference columns.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/derived/tour-winners.csv"
OUT = ROOT / "data/derived/tour-speed-era.csv"
OUT_JSON = ROOT / "data/derived/tour-speed-era.json"
META = ROOT / "data/derived/tour-speed-era.meta.json"

# Published period boundaries and asymptotes (El Helou et al. 2010, Results).
PERIODS = [
    ("P3", 1960, 1992, 37.85),
    ("P4", 1993, 2008, 40.26),
]


def period_for(year: int):
    for name, start, end, asymptote in PERIODS:
        if start <= year <= end:
            return name, asymptote, "yes"
    return "", "", "no"


def main() -> int:
    with open(SRC, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    out = []
    for row in rows:
        year = int(row["year"])
        name, asymptote, inside = period_for(year)
        out.append(
            {
                "year": year,
                "rider": row["rider"],
                "speed_kmh": row["speed_kmh"],
                "published_period": name,
                "published_asymptote_kmh": asymptote,
                "in_published_window": inside,
            }
        )
    out.sort(key=lambda r: r["year"])

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        writer.writeheader()
        writer.writerows(out)

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-009",
        "path": "data/derived/tour-speed-era.csv",
        "recipe": "scripts/tour_speed_era.py",
        "inputs": [
            {"id": "DT-001", "path": "data/derived/tour-winners.csv"},
            {
                "id": "SRC-011",
                "doi": "10.1080/02640411003739654",
                "note": "two published asymptotes only; no table or figure reproduced",
            },
        ],
        "output_sha256": digest,
        "rows": len(out),
        "generated": "2026-12-08",
        "licence": "CC BY-SA 4.0 (series) + cited figures (SRC-011)",
        "rules": [
            "one row per Tour edition, 1903-2026, speed as recomputed in DT-001",
            "published_asymptote_kmh is populated only inside the article's period 3 and 4 windows",
            "the asymptotes are model estimates for eleven races' top ten, not Tour forecasts",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"DT-009 {len(out)} rows sha256 {digest[:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
