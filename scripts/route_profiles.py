#!/usr/bin/env python3
"""Elevation profiles for the sampled race routes — catalogue study C1.

Input   data/raw/ugent/gpx_files.zip          (CC BY 4.0, 8,092 GPX files)
        data/derived/route-geometry.csv      (DT-012, same sample)
Output  data/derived/route-profiles.json
        data/derived/route-profiles.meta.json
        verification/route-profiles.txt

Method, stated plainly:

1. The sample is the same deterministic one as R2 — every 40th `.gpx` member in
   sorted order — so a profile here and a tolerance there describe the same 203
   routes. This is a sample, not a census.
2. Each track is parsed into (lat, lon, ele). Points without an elevation are
   dropped, and a route is kept only when at least half its points carry one.
3. Cumulative distance is haversine over the kept points.
4. The profile is resampled to 101 equally spaced fractions of total distance by
   linear interpolation, then smoothed with a 5-point moving average. The
   smoothing is there because GPS barometric elevation is noisy; without it a
   "climb" of 4 m per point appears on a flat road.
5. Ascent is the sum of positive elevation deltas over the smoothed full trace,
   reported per 100 km so a 9 km prologue and a 260 km classic can sit on one
   axis. It is raw ascent from GPS, not an organiser's climb figure.
6. The cross-check compares this ascent with DT-012's ascent for the same file
   (different pipeline, same points) and records the disagreement.

Exit status is 1 if the cross-check median disagreement exceeds 5%.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
GEOM = ROOT / "data/derived/route-geometry.csv"
OUT = ROOT / "data/derived/route-profiles.json"
CSV_OUT = ROOT / "data/derived/route-profiles.csv"
META = ROOT / "data/derived/route-profiles.meta.json"
VERIFY = ROOT / "verification/route-profiles.txt"

SAMPLE_EVERY = 40
POINTS = 100          # fractions 0..100 inclusive
SMOOTH = 5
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
    out = []
    for i in range(len(values)):
        lo, hi = max(0, i - half), min(len(values), i + half + 1)
        out.append(sum(values[lo:hi]) / (hi - lo))
    return out


def resample(dists: list[float], eles: list[float], n: int) -> list[float]:
    total = dists[-1]
    out = []
    j = 0
    for k in range(n + 1):
        target = total * k / n
        while j + 1 < len(dists) and dists[j + 1] < target:
            j += 1
        if j + 1 >= len(dists):
            out.append(eles[-1])
            continue
        span = dists[j + 1] - dists[j]
        frac = 0.0 if span <= 0 else (target - dists[j]) / span
        out.append(eles[j] + (eles[j + 1] - eles[j]) * frac)
    return out


def main() -> int:
    geom: dict[str, float] = {}
    with GEOM.open(encoding="utf-8") as fh:
        head = fh.readline()
        for line in fh:
            parts = line.rstrip("\n").split(",")
            if len(parts) > 4:
                geom[parts[1]] = float(parts[4])

    zf = zipfile.ZipFile(ZIP)
    members = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))
    sample = members[::SAMPLE_EVERY]

    profiles: list[dict] = []
    skipped: list[str] = []
    disagree: list[float] = []
    for name in sample:
        pts = read_points(zf.read(name))
        typed = [(p[0], p[1], p[2]) for p in pts if p[2] is not None]
        if len(typed) < 2 or len(typed) < 0.5 * len(pts):
            skipped.append(name)
            continue

        dists = [0.0]
        for i in range(1, len(typed)):
            dists.append(dists[-1] + haversine_km(typed[i - 1][:2], typed[i][:2]))
        if dists[-1] <= 0.5:
            skipped.append(name)
            continue

        eles = smooth([p[2] for p in typed], SMOOTH)
        ascent = sum(max(0.0, eles[i] - eles[i - 1]) for i in range(1, len(eles)))
        series = [round(v, 1) for v in resample(dists, eles, POINTS)]

        route_id = Path(name).stem.strip()
        prior = geom.get(name)
        if prior and prior > 0:
            disagree.append(abs(ascent - prior) / prior)

        profiles.append(
            {
                "id": route_id,
                "file": name,
                "km": round(dists[-1], 1),
                "ascent_m": round(ascent),
                "m_per_100km": round(ascent / (dists[-1] / 100)),
                "max_m": round(max(series)),
                "series": series,
            }
        )

    agreement = statistics.median(disagree) if disagree else 0.0
    profiles.sort(key=lambda p: p["m_per_100km"])
    n = len(profiles)
    per100 = [p["m_per_100km"] for p in profiles]

    def quantile(values: list[float], q: float) -> float:
        ordered = sorted(values)
        pos = (len(ordered) - 1) * q
        lo, hi = math.floor(pos), math.ceil(pos)
        return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)

    median_series = [
        round(statistics.median(p["series"][i] for p in profiles), 1) for i in range(POINTS + 1)
    ]
    p10_series = [round(quantile([p["series"][i] for p in profiles], 0.10), 1) for i in range(POINTS + 1)]
    p90_series = [round(quantile([p["series"][i] for p in profiles], 0.90), 1) for i in range(POINTS + 1)]

    payload = {
        "n": n,
        "skipped": len(skipped),
        "sample": f"every {SAMPLE_EVERY}th .gpx member of {len(members)}",
        "fractions": POINTS,
        "stats": {
            "median_m_per_100km": round(statistics.median(per100)),
            "p10_m_per_100km": round(quantile(per100, 0.10)),
            "p90_m_per_100km": round(quantile(per100, 0.90)),
            "max_m_per_100km": max(per100),
            "share_over_1500": round(sum(1 for v in per100 if v > 1500) / n, 3),
            "median_route_km": round(statistics.median([p["km"] for p in profiles]), 1),
        },
        "median_series": median_series,
        "p10_series": p10_series,
        "p90_series": p90_series,
        "profiles": profiles,
    }
    OUT.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    # The registered table is the CSV: R3 checks a manifest's row count against a line
    # count, and the JSON payload (101 points per route) is a chart input, not a table.
    with CSV_OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\r\n")
        writer.writerow(["route_id", "file", "distance_km", "ascent_m", "m_per_100km", "max_ele_m"])
        for p in profiles:
            writer.writerow([p["id"], p["file"], p["km"], p["ascent_m"], p["m_per_100km"], p["max_m"]])

    digest = hashlib.sha256(CSV_OUT.read_bytes()).hexdigest()
    payload_digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(
        json.dumps(
            {
                "id": "DT-013",
                "path": "data/derived/route-profiles.csv",
                "recipe": "scripts/route_profiles.py",
                "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
                "output_sha256": digest,
                "rows": n,
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-005)",
                "chart_payload": {"path": "data/derived/route-profiles.json", "sha256": payload_digest},
                "rules": [
                    payload["sample"] + ", the same sample as DT-012",
                    f"each track is resampled to {POINTS + 1} equally spaced fractions of route length and smoothed over {SMOOTH} points",
                    "ascent is the sum of positive elevation deltas over the smoothed trace, reported per 100 km",
                    "GPS/DEM elevation, not an organiser's published climb total",
                    f"cross-check against DT-012 ascent: median disagreement {agreement * 100:.2f}% over {len(disagree)} routes",
                    f"skipped {len(skipped)} routes with no usable elevation",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    lines = [
        "# C1 elevation profiles — route-profiles.json",
        "",
        f"routes profiled      {n} (skipped {len(skipped)}: no usable elevation)",
        f"sample               {payload['sample']}",
        f"median ascent         {payload['stats']['median_m_per_100km']} m per 100 km",
        f"p10 / p90             {payload['stats']['p10_m_per_100km']} / {payload['stats']['p90_m_per_100km']} m per 100 km",
        f"share over 1,500      {payload['stats']['share_over_1500'] * 100:.1f}%",
        f"median route length   {payload['stats']['median_route_km']} km",
        "",
        f"cross-check vs DT-012 ascent: median disagreement {agreement * 100:.2f}% over {len(disagree)} routes",
        f"sha256 {digest}  (route-profiles.csv, the registered table)",
        "",
    ]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 1 if agreement > 0.05 else 0


if __name__ == "__main__":
    sys.exit(main())
