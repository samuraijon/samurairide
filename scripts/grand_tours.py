#!/usr/bin/env python3
"""Build the three-grand-tour payload from the Wikipedia harvest.

Input   data/derived/grand-tours.csv   (DT-024, scripts/wiki_grand_tours.py)
Output  data/derived/grand-tours.json  (chart payload)
        data/derived/grand-tours.meta.json
        verification/grand-tours.txt

The 1912 Giro was decided by team classification and has no individual
winner; it stays in the CSV with a note and is excluded from the chart.
"""

from __future__ import annotations

import csv
import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/derived/grand-tours.csv"
PAYLOAD = ROOT / "data/derived/grand-tours.json"
META = ROOT / "data/derived/grand-tours.meta.json"
VERIFY = ROOT / "verification/grand-tours.txt"

ERAS = [(1900, 1949), (1950, 1979), (1980, 1999), (2000, 2026)]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
    editions = []
    excluded = []
    for r in rows:
        year = int(r["year"])
        if year == 1912 and r["tour"] == "Giro d'Italia":
            excluded.append("1912 Giro d'Italia: team classification, no individual winner")
            continue
        editions.append(
            {
                "tour": r["tour"],
                "year": year,
                "winner": r["winner"],
                "nationality": r["nationality"],
                "distance_km": float(r["distance_km"]),
                "speed_kmh": float(r["speed_kmh"]),
                "article_url": r["article_url"],
            }
        )

    tours = []
    for name in ["Tour de France", "Giro d'Italia", "Vuelta a España"]:
        held = [e for e in editions if e["tour"] == name]
        if not held:
            continue
        fastest = max(held, key=lambda e: e["speed_kmh"])
        tours.append(
            {
                "name": name,
                "n": len(held),
                "first": min(e["year"] for e in held),
                "last": max(e["year"] for e in held),
                "median_speed": round(statistics.median(e["speed_kmh"] for e in held), 2),
                "fastest": {
                    "year": fastest["year"],
                    "winner": fastest["winner"],
                    "speed_kmh": fastest["speed_kmh"],
                },
            }
        )

    eras = []
    for lo, hi in ERAS:
        for name in ["Tour de France", "Giro d'Italia", "Vuelta a España"]:
            held = [e["speed_kmh"] for e in editions if e["tour"] == name and lo <= e["year"] <= hi]
            if held:
                eras.append(
                    {
                        "era": f"{lo}–{hi}",
                        "tour": name,
                        "n": len(held),
                        "median_speed": round(statistics.median(held), 2),
                    }
                )

    payload = {
        "editions": sorted(editions, key=lambda e: (e["tour"], e["year"])),
        "tours": tours,
        "eras": eras,
        "excluded": excluded,
    }
    PAYLOAD.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    meta = {
        "id": "DT-024",
        "path": "data/derived/grand-tours.csv",
        "recipe": "scripts/wiki_grand_tours.py",
        "inputs": [{"id": "SRC-015", "path": "https://en.wikipedia.org/wiki/Giro_d%27Italia"}],
        "output_sha256": sha(SRC),
        "rows": len(rows),
        "generated": "2026-12-08",
        "licence": "CC BY-SA 4.0 (inherited from SRC-015)",
        "chart_payload": {"path": "data/derived/grand-tours.json", "sha256": sha(PAYLOAD)},
        "rules": [
            "one row per edition article parsed from {{Infobox cycling race report}}",
            "speed = distance / finishing time, computed from the source values",
            "1912 Giro is a team classification and is excluded from the chart",
            "editions not held (wars and the Vuelta's early gaps) are absent, not zero",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [f"rows: {len(rows)}", f"chart editions: {len(editions)}"]
    for t in tours:
        lines.append(
            f"{t['name']}: {t['n']} editions {t['first']}–{t['last']}, median {t['median_speed']} km/h, "
            f"fastest {t['fastest']['speed_kmh']} ({t['fastest']['year']} {t['fastest']['winner']})"
        )
    for e in eras:
        lines.append(f"{e['era']} {e['tour']}: {e['n']} editions, median {e['median_speed']} km/h")
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
