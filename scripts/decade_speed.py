#!/usr/bin/env python3
"""Decade distribution of grand-tour winning speed (study A4, CH-016).

Input   data/derived/tour-winners.csv      (DT-001, Tour de France)
        data/derived/grand-tours.csv       (DT-024, Giro and Vuelta)
Output  data/derived/decade-speed.csv      (DT-025)
        data/derived/decade-speed.json     (chart payload)
        data/derived/decade-speed.meta.json
        verification/decade-speed.txt

One row per race and decade: n, p10, p25, median, p75, p90 of winning speed.
The 1912 Giro stays in DT-024 with its team-classification note and is excluded
here for the same reason it is excluded from CH-015: no individual winner.
Decades a race did not run are absent, not zero.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOUR = ROOT / "data/derived/tour-winners.csv"
GT = ROOT / "data/derived/grand-tours.csv"
OUT = ROOT / "data/derived/decade-speed.csv"
PAYLOAD = ROOT / "data/derived/decade-speed.json"
META = ROOT / "data/derived/decade-speed.meta.json"
VERIFY = ROOT / "verification/decade-speed.txt"

TOURS = ["Tour de France", "Giro d'Italia", "Vuelta a España"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pct(values: list[float], q: float) -> float:
    """Linear-interpolated percentile that also works for a single edition."""
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def main() -> None:
    observations: list[dict] = []
    for r in csv.DictReader(TOUR.open(encoding="utf-8")):
        observations.append(
            {"tour": "Tour de France", "year": int(r["year"]), "speed_kmh": float(r["speed_kmh"])}
        )
    excluded = []
    for r in csv.DictReader(GT.open(encoding="utf-8")):
        year = int(r["year"])
        if year == 1912 and r["tour"] == "Giro d'Italia":
            excluded.append("1912 Giro d'Italia: team classification, no individual winner")
            continue
        observations.append({"tour": r["tour"], "year": year, "speed_kmh": float(r["speed_kmh"])})

    rows = []
    for tour in TOURS:
        decades = sorted({(o["year"] // 10) * 10 for o in observations if o["tour"] == tour})
        for decade in decades:
            speeds = [
                o["speed_kmh"]
                for o in observations
                if o["tour"] == tour and decade <= o["year"] < decade + 10
            ]
            if not speeds:
                continue
            rows.append(
                {
                    "tour": tour,
                    "decade": decade,
                    "decade_label": f"{decade}s",
                    "n": len(speeds),
                    "p10": round(pct(speeds, 0.10), 2),
                    "p25": round(pct(speeds, 0.25), 2),
                    "median": round(pct(speeds, 0.50), 2),
                    "p75": round(pct(speeds, 0.75), 2),
                    "p90": round(pct(speeds, 0.90), 2),
                }
            )

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["tour", "decade", "decade_label", "n", "p10", "p25", "median", "p75", "p90"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    decades = sorted({r["decade"] for r in rows})
    payload = {
        "tours": TOURS,
        "decades": [{"decade": d, "label": f"{d}s"} for d in decades],
        "rows": rows,
        "excluded": excluded,
        "n_editions": sum(r["n"] for r in rows),
    }
    PAYLOAD.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    meta = {
        "id": "DT-025",
        "path": "data/derived/decade-speed.csv",
        "recipe": "scripts/decade_speed.py",
        "inputs": [
            {"id": "DT-001", "path": "data/derived/tour-winners.csv"},
            {"id": "DT-024", "path": "data/derived/grand-tours.csv"},
        ],
        "output_sha256": sha(OUT),
        "rows": len(rows),
        "generated": "2026-12-08",
        "licence": "CC BY-SA 4.0 (inherited from DT-001/SRC-001 and DT-024/SRC-015)",
        "chart_payload": {"path": "data/derived/decade-speed.json", "sha256": sha(PAYLOAD)},
        "rules": [
            "one row per race and decade that was actually run",
            "percentiles are linear-interpolated order statistics, not a fitted distribution",
            "1912 Giro excluded: team classification, no individual winner",
            "editions not held are absent, not zero; n is printed on every row",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [f"rows: {len(rows)} race-decades, {payload['n_editions']} editions"]
    for tour in TOURS:
        held = [r for r in rows if r["tour"] == tour]
        early = held[0]
        late = held[-1]
        lines.append(
            f"{tour}: {len(held)} decades, {early['decade']}s median {early['median']} (n={early['n']}) "
            f"to {late['decade']}s median {late['median']} (n={late['n']})"
        )
    for e in excluded:
        lines.append(f"excluded: {e}")
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
