#!/usr/bin/env python3
"""Census of every route in the UGent GPX deposit — GR-013 R3, step one.

Input   data/raw/ugent/gpx_files.zip   (CC BY 4.0, 8,093 members, 8,092 GPX)
Output  data/derived/route-census.csv
        data/derived/route-centroids.json   (map payload: one point per route)
        data/derived/route-census.meta.json
        verification/route-census.txt

R2 and the parcours studies ran on a deterministic sample of 203 routes and said
so on every page. R3 needs the opposite: the whole deposit, because an atlas
drawn from a sample is a census claim it cannot support.

This script deliberately does **not** simplify or measure deviation. It produces
the facts an index needs — distance, ascent, bounding box, centroid, season — and
nothing that would imply a drawn line. The tolerance-tested polylines stay with
`geometry.py` and its sample; a census run of that is a separate, longer job
(8,092 × Douglas–Peucker) and is not claimed here.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import statistics
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
OUT = ROOT / "data/derived/route-census.csv"
CENTROIDS = ROOT / "data/derived/route-centroids.json"
META = ROOT / "data/derived/route-census.meta.json"
VERIFY = ROOT / "verification/route-census.txt"

EARTH_KM = 6371.0088
PROGRESS_EVERY = 500


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def read_points(data: bytes) -> list[tuple[float, float, float | None]]:
    pts: list[tuple[float, float, float | None]] = []
    for _, elem in ET.iterparse(io.BytesIO(data), events=("end",)):
        if local_name(elem.tag) != "trkpt":
            continue
        try:
            lat, lon = float(elem.get("lat")), float(elem.get("lon"))
        except (TypeError, ValueError):
            elem.clear()
            continue
        ele = None
        for child in elem:
            if local_name(child.tag) == "ele":
                try:
                    ele = float(child.text)
                except (TypeError, ValueError):
                    ele = None
        pts.append((lat, lon, ele))
        elem.clear()
    return pts


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_KM * math.asin(math.sqrt(h))


def season_of(route_id: str) -> str:
    head = route_id[:4]
    return head if head.isdigit() else ""


def main() -> int:
    started = time.time()
    zf = zipfile.ZipFile(ZIP)
    members = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))

    rows: list[dict] = []
    unreadable: list[str] = []
    for idx, name in enumerate(members, 1):
        try:
            points = read_points(zf.read(name))
        except Exception:
            unreadable.append(name)
            continue
        if len(points) < 2:
            unreadable.append(name)
            continue

        distance = sum(
            haversine_km((points[i - 1][0], points[i - 1][1]), (points[i][0], points[i][1]))
            for i in range(1, len(points))
        )
        elevations = [p[2] for p in points if p[2] is not None]
        ascent = sum(max(0.0, elevations[i] - elevations[i - 1]) for i in range(1, len(elevations)))
        route_id = Path(name).stem.strip()
        lats = [p[0] for p in points]
        lons = [p[1] for p in points]

        rows.append(
            {
                "route_id": route_id,
                "file": name,
                "season": season_of(route_id),
                "n_points": len(points),
                "distance_km": round(distance, 3),
                "ascent_m": round(ascent, 1),
                "centroid_lat": round(sum(lats) / len(lats), 5),
                "centroid_lon": round(sum(lons) / len(lons), 5),
                "min_lat": round(min(lats), 5),
                "max_lat": round(max(lats), 5),
                "min_lon": round(min(lons), 5),
                "max_lon": round(max(lons), 5),
                "geometry_source": "community",
            }
        )
        if idx % PROGRESS_EVERY == 0:
            print(f"  {idx}/{len(members)} members, {len(rows)} routes, {time.time() - started:.0f}s", flush=True)

    rows.sort(key=lambda r: (r["season"], r["route_id"]))
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)

    payload = [
        {
            "id": r["route_id"],
            "lat": r["centroid_lat"],
            "lon": r["centroid_lon"],
            "km": r["distance_km"],
            "m": r["ascent_m"],
            "s": r["season"],
        }
        for r in rows
    ]
    CENTROIDS.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    distances = [r["distance_km"] for r in rows]
    seasons = sorted({r["season"] for r in rows if r["season"]})
    META.write_text(
        json.dumps(
            {
                "id": "DT-016",
                "path": "data/derived/route-census.csv",
                "recipe": "pipeline/routes/census.py",
                "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
                "output_sha256": digest,
                "rows": len(rows),
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-005)",
                "chart_payload": {"path": "data/derived/route-centroids.json", "sha256": hashlib.sha256(CENTROIDS.read_bytes()).hexdigest()},
                "rules": [
                    "census, not a sample: every readable .gpx member of the deposit",
                    "distance is the haversine sum over the full trace; ascent is the raw sum of positive elevation deltas",
                    "centroid is the arithmetic mean of the trace's lat/lon points, which is a label position and not a route centre of mass",
                    "no simplification and no deviation measurement here: the tolerance-tested polylines remain geometry.py's sample job",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Route census — every GPX member in DS-005",
        "",
        f"members in zip      {len(members)}",
        f"routes written      {len(rows)}",
        f"unreadable          {len(unreadable)}",
        f"seasons             {seasons[0]}–{seasons[-1]} ({len(seasons)} seasons)",
        f"distance            median {statistics.median(distances):.1f} km, min {min(distances):.1f}, max {max(distances):.1f}",
        f"total distance      {sum(distances):,.0f} km",
        f"runtime             {time.time() - started:.0f} s",
        f"sha256 {digest}  (route-census.csv, the registered table)",
        "",
    ]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
