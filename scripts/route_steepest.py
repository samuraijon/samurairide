#!/usr/bin/env python3
"""Steepest kilometre on each sampled race route — catalogue study C5.

Input   data/raw/ugent/gpx_files.zip   (CC BY 4.0, same deterministic sample as R2/C1)
Output  data/derived/route-steepest.csv
        data/derived/route-steepest.json
        data/derived/route-steepest.meta.json
        verification/route-steepest.txt

C1 reported how much each route climbs in total. C5 asks a sharper question: what
is the hardest single kilometre on the route, and does that match what the race
is remembered for?

Method, stated plainly:

1. Same sample as R2 and C1: every 40th `.gpx` member in sorted order (203 routes).
2. Points are parsed to (lat, lon, ele); a route is kept when at least half its
   points carry an elevation.
3. Elevation is smoothed over 5 points before differencing. Without it, GPS
   noise manufactures a 12% "climb" on a flat road; with it, the figure is still
   a DEM estimate, not a survey.
4. Every 1 km window along the route is measured: start at each point, walk
   forward to the first point at least 1.0 km further on, and take the elevation
   difference. The steepest window is the maximum, expressed as a percentage
   grade (gain / 1000 m).
5. Descents are ignored: this is the steepest climb, not the steepest gradient
   in absolute value.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
OUT = ROOT / "data/derived/route-steepest.csv"
PAYLOAD = ROOT / "data/derived/route-steepest.json"
META = ROOT / "data/derived/route-steepest.meta.json"
VERIFY = ROOT / "verification/route-steepest.txt"

SAMPLE_EVERY = 40
SMOOTH = 5
WINDOW_KM = 1.0
EARTH_KM = 6371.0088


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


def smooth(values: list[float], window: int) -> list[float]:
    if window <= 1 or len(values) <= window:
        return values
    half = window // 2
    return [sum(values[max(0, i - half) : min(len(values), i + half + 1)]) / (min(len(values), i + half + 1) - max(0, i - half)) for i in range(len(values))]


def steepest_km(dists: list[float], eles: list[float]) -> tuple[float, float] | None:
    best_gain, best_at = -1e9, 0.0
    j = 0
    for i in range(len(dists)):
        if j < i:
            j = i
        while j + 1 < len(dists) and dists[j] - dists[i] < WINDOW_KM:
            j += 1
        if dists[j] - dists[i] < WINDOW_KM * 0.95:
            break
        gain = eles[j] - eles[i]
        if gain > best_gain:
            best_gain, best_at = gain, dists[i]
    return None if best_gain < -1e8 else (best_gain, best_at)


def main() -> int:
    zf = zipfile.ZipFile(ZIP)
    members = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))
    sample = members[::SAMPLE_EVERY]

    rows: list[dict] = []
    skipped = 0
    for name in sample:
        pts = read_points(zf.read(name))
        typed = [(p[0], p[1], p[2]) for p in pts if p[2] is not None]
        if len(typed) < 2 or len(typed) < 0.5 * len(pts):
            skipped += 1
            continue
        dists = [0.0]
        for i in range(1, len(typed)):
            dists.append(dists[-1] + haversine_km(typed[i - 1][:2], typed[i][:2]))
        if dists[-1] <= WINDOW_KM * 2:
            skipped += 1
            continue
        eles = smooth([p[2] for p in typed], SMOOTH)
        found = steepest_km(dists, eles)
        if not found:
            skipped += 1
            continue
        gain, at = found
        rows.append(
            {
                "route_id": Path(name).stem.strip(),
                "file": name,
                "distance_km": round(dists[-1], 2),
                "steepest_km_gain_m": round(gain),
                "steepest_km_grade_pct": round(gain / (WINDOW_KM * 1000) * 100, 2),
                "steepest_km_at_km": round(at, 1),
            }
        )

    rows.sort(key=lambda r: r["steepest_km_grade_pct"])
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\r\n")
        writer.writerow(["route_id", "file", "distance_km", "steepest_km_gain_m", "steepest_km_grade_pct", "steepest_km_at_km"])
        for r in rows:
            writer.writerow([r["route_id"], r["file"], r["distance_km"], r["steepest_km_gain_m"], r["steepest_km_grade_pct"], r["steepest_km_at_km"]])

    grades = [r["steepest_km_grade_pct"] for r in rows]

    def quantile(q: float) -> float:
        ordered = sorted(grades)
        pos = (len(ordered) - 1) * q
        lo, hi = math.floor(pos), math.ceil(pos)
        return round(ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo), 2)

    payload = {
        "n": len(rows),
        "skipped": skipped,
        "sample": f"every {SAMPLE_EVERY}th .gpx member of {len(members)}",
        "stats": {
            "median_grade": round(statistics.median(grades), 2),
            "p10": quantile(0.10),
            "p90": quantile(0.90),
            "max_grade": round(max(grades), 2),
            "share_over_8": round(sum(1 for g in grades if g > 8) / len(grades), 3),
        },
        "routes": rows,
    }
    PAYLOAD.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    META.write_text(
        json.dumps(
            {
                "id": "DT-015",
                "path": "data/derived/route-steepest.csv",
                "recipe": "scripts/route_steepest.py",
                "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
                "output_sha256": digest,
                "rows": len(rows),
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-005)",
                "chart_payload": {"path": "data/derived/route-steepest.json", "sha256": hashlib.sha256(PAYLOAD.read_bytes()).hexdigest()},
                "rules": [
                    payload["sample"] + ", the same sample as DT-012 and DT-013",
                    f"elevation smoothed over {SMOOTH} points before differencing",
                    f"steepest {WINDOW_KM:g} km window: walk forward from each point to the first point at least {WINDOW_KM:g} km on, take the maximum positive elevation difference",
                    "descents are ignored; this is the steepest climb, not the steepest absolute gradient",
                    "GPS/DEM elevation, not a survey; an organiser's gradient signs will differ",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    with_out = [r for r in rows if r["steepest_km_grade_pct"] == payload["stats"]["max_grade"]][0]
    lines = [
        "# C5 steepest kilometre",
        "",
        f"routes measured   {len(rows)} (skipped {skipped})",
        f"sample            {payload['sample']}",
        f"median steepest   {payload['stats']['median_grade']}% over 1 km",
        f"p10 / p90         {payload['stats']['p10']}% / {payload['stats']['p90']}%",
        f"share over 8%     {payload['stats']['share_over_8'] * 100:.1f}%",
        f"steepest          {with_out['route_id']}: {with_out['steepest_km_grade_pct']}% starting at km {with_out['steepest_km_at_km']}",
        "",
        f"sha256 {digest}  (route-steepest.csv, the registered table)",
        "",
    ]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
