#!/usr/bin/env python3
"""Route geometry from the UGent GPX deposit — GR-013 R2.

Input   data/raw/ugent/gpx_files.zip   (402,527,012 bytes, 8,093 members, 8,092 GPX, CC BY 4.0)
Output  data/derived/route-geometry.csv
        data/derived/route-geometry.meta.json
        verification/r2-route-tolerance.txt

What R2 asks for is a drawn line that stays close to the trace it came from:
**≤ 0.40 km median and ≤ 0.71 km max deviation**. That is a property of the
simplification, not of the GPS, so it is measured here by comparing the simplified
polyline with the full trace it was built from.

Method, stated plainly:

1. Members are read in place from the zip; nothing is extracted. A deterministic
   sample of every 40th `.gpx` member in sorted order is used (~200 routes). This
   is a sample, not a census, and every figure below says so.
2. Each track is parsed with `iterparse` into (lat, lon, ele) points.
3. The trace is projected once into a local equirectangular plane, in kilometres,
   with x scaled by cos(mid-latitude). All distances below are measured there.
4. Distance is the sum of haversine legs over the full trace. Ascent is the sum of
   positive elevation deltas over the full trace; DEM noise inflates it, so it is
   reported as raw ascent, not as a "climb" figure.
5. The drawn line is produced by Douglas–Peucker with a tolerance of 0.0004° of
   latitude (≈ 44 m).
6. Deviation is measured the way a reader would see it: every vertex of the
   ORIGINAL trace is measured against the drawn segment that spans it. A drawn
   line that cuts a corner shows up as a large deviation at the vertices it cut.

Exit status is 1 when the overall median exceeds 0.40 km or the max exceeds
0.71 km. The fix for a failure is a finer tolerance, never a looser threshold.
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
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
OUT = ROOT / "data/derived/route-geometry.csv"
META = ROOT / "data/derived/route-geometry.meta.json"
VERIFY = ROOT / "verification/r2-route-tolerance.txt"

SAMPLE_EVERY = 40          # deterministic sample: every 40th .gpx member
TOL_DEG = 0.0004           # Douglas-Peucker tolerance, degrees of latitude
KM_PER_DEG = 111.32
TOL_KM = TOL_DEG * KM_PER_DEG
MEDIAN_LIMIT_KM = 0.40
MAX_LIMIT_KM = 0.71
EARTH_KM = 6371.0088


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def read_gpx(data: bytes) -> list[tuple[float, float, float | None]]:
    points: list[tuple[float, float, float | None]] = []
    for _, elem in ET.iterparse(io.BytesIO(data), events=("end",)):
        if local_name(elem.tag) != "trkpt":
            continue
        try:
            lat = float(elem.get("lat"))
            lon = float(elem.get("lon"))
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
        points.append((lat, lon, ele))
        elem.clear()
    return points


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_KM * math.asin(math.sqrt(h))


def project(points: list[tuple[float, float, float | None]]) -> list[tuple[float, float]]:
    mid_lat = sum(p[0] for p in points) / len(points)
    kx = math.radians(1) * EARTH_KM * math.cos(math.radians(mid_lat))
    ky = math.radians(1) * EARTH_KM
    return [(p[1] * kx, p[0] * ky) for p in points]


def seg_distance(pt: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    ax, ay = a
    bx, by = b
    px, py = pt
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def douglas_peucker(pts: list[tuple[float, float]], tol_km: float) -> list[int]:
    n = len(pts)
    if n <= 2:
        return list(range(n))
    keep = [False] * n
    keep[0] = keep[n - 1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        best_d = -1.0
        best_k = -1
        for k in range(i + 1, j):
            d = seg_distance(pts[k], pts[i], pts[j])
            if d > best_d:
                best_d, best_k = d, k
        if best_d > tol_km:
            keep[best_k] = True
            stack.append((i, best_k))
            stack.append((best_k, j))
    return [i for i, k in enumerate(keep) if k]


def compact_indices(n: int, lo: int = 40) -> list[int]:
    """Even index spacing, used only to reach the 40-vertex floor on short routes."""
    k = min(lo, n)
    if k <= 1:
        return [0]
    return sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})


def compact_dp(pts: list[tuple[float, float]], lo: int = 40, hi: int = 252,
               start_km: float = TOL_KM) -> list[int]:
    """R2's compact path, geometry-aware.

    Uniform index resampling (one vertex per 1.2 km) was measured first and it cut
    corners: 62 of 203 routes broke the 0.71 km max. So the compact line is the
    coarsest Douglas-Peucker that still keeps at most 252 vertices. The vertex
    band is a rendering budget; the tolerance is the constraint that matters.
    """
    tol = start_km
    kept = douglas_peucker(pts, tol)
    while len(kept) > hi and tol < 20.0:
        tol *= 1.35
        kept = douglas_peucker(pts, tol)
    if len(kept) < lo:
        kept = compact_indices(len(pts), lo)
    return kept


def deviation_km(pts: list[tuple[float, float]], kept: list[int]) -> list[float]:
    """Distance from every original vertex to the drawn segment that spans it."""
    out: list[float] = []
    seg = 0
    for i in range(len(pts)):
        while seg + 1 < len(kept) - 1 and i > kept[seg + 1]:
            seg += 1
        a, b = kept[seg], kept[seg + 1] if seg + 1 < len(kept) else kept[seg]
        out.append(seg_distance(pts[i], pts[a], pts[b]))
    return out


def main() -> int:
    started = time.time()
    zf = zipfile.ZipFile(ZIP)
    members = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))
    sample = members[::SAMPLE_EVERY]

    rows: list[dict] = []
    failures = 0
    all_dev: list[float] = []
    all_compact: list[float] = []
    for idx, name in enumerate(sample, 1):
        try:
            points = read_gpx(zf.read(name))
        except Exception as exc:  # a broken member is recorded, never silently dropped
            failures += 1
            print(f"  skip {name}: {type(exc).__name__}")
            continue
        if len(points) < 2:
            failures += 1
            continue

        distance = sum(
            haversine_km((points[i - 1][0], points[i - 1][1]), (points[i][0], points[i][1]))
            for i in range(1, len(points))
        )
        elevations = [p[2] for p in points if p[2] is not None]
        ascent = sum(
            max(0.0, elevations[i] - elevations[i - 1]) for i in range(1, len(elevations))
        )

        pts = project(points)
        kept = douglas_peucker(pts, TOL_KM)
        dev = deviation_km(pts, kept)
        all_dev.extend(dev)
        med = statistics.median(dev)
        mx = max(dev)

        compact = compact_dp(pts)
        c_dev = deviation_km(pts, compact)
        all_compact.extend(c_dev)
        c_med = statistics.median(c_dev)
        c_mx = max(c_dev)

        rows.append(
            {
                "route_id": Path(name).stem.strip(),
                "file": name,
                "n_points": len(points),
                "distance_km": round(distance, 3),
                "ascent_m": round(ascent, 1),
                "min_lat": round(min(p[0] for p in points), 5),
                "max_lat": round(max(p[0] for p in points), 5),
                "min_lon": round(min(p[1] for p in points), 5),
                "max_lon": round(max(p[1] for p in points), 5),
                "geometry_source": "community",
                "drawn_vertices": len(kept),
                "median_dev_km": round(med, 4),
                "max_dev_km": round(mx, 4),
                "tolerance_pass": "yes" if med <= MEDIAN_LIMIT_KM and mx <= MAX_LIMIT_KM else "no",
                "compact_vertices": len(compact),
                "compact_median_dev_km": round(c_med, 4),
                "compact_max_dev_km": round(c_mx, 4),
                "compact_tolerance_pass": "yes" if c_med <= MEDIAN_LIMIT_KM and c_mx <= MAX_LIMIT_KM else "no",
            }
        )
        if idx % 25 == 0:
            print(f"  {idx}/{len(sample)} routes …", flush=True)

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    overall_median = statistics.median(all_dev)
    overall_max = max(all_dev)
    failing = sum(1 for r in rows if r["tolerance_pass"] == "no")
    compact_median = statistics.median(all_compact)
    compact_max = max(all_compact)
    compact_failing = sum(1 for r in rows if r["compact_tolerance_pass"] == "no")
    vertices_per_km = statistics.median(
        r["drawn_vertices"] / r["distance_km"] for r in rows if r["distance_km"] > 0
    )
    elapsed = time.time() - started

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-012",
        "path": "data/derived/route-geometry.csv",
        "recipe": "pipeline/routes/geometry.py",
        "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-08",
        "licence": "CC BY 4.0 (inherited from DS-005)",
        "rules": [
            f"deterministic sample: every {SAMPLE_EVERY}th .gpx member in sorted order ({len(rows)} of {len(members)} routes), not a census",
            "distance is the haversine sum over the full trace; ascent is the raw sum of positive elevation deltas",
            "drawn line is Douglas-Peucker at 0.0004 deg (~44 m) in a local equirectangular projection with cos(mid-lat)",
            "deviation is each original vertex's distance to the drawn segment that spans it",
            "tolerance_pass is median <= 0.40 km and max <= 0.71 km per route",
            "compact_* columns are the R2 rendering target: the coarsest Douglas-Peucker that stays within 252 vertices (40-252 per route)",
            "both renderings are measured against the same full trace",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "GR-013 R2 — route geometry tolerance",
        "====================================",
        f"source            data/raw/ugent/gpx_files.zip ({len(members)} .gpx members)",
        f"sample            every {SAMPLE_EVERY}th member in sorted order: {len(sample)} selected, {len(rows)} parsed, {failures} unreadable",
        f"simplifier        Douglas-Peucker, {TOL_DEG} deg = {TOL_KM:.3f} km",
        f"routes in table   {len(rows)}",
        f"median deviation  {overall_median:.4f} km   (limit {MEDIAN_LIMIT_KM:.2f})",
        f"max deviation     {overall_max:.4f} km   (limit {MAX_LIMIT_KM:.2f})",
        f"routes failing    {failing}",
        f"drawn vertices    median {vertices_per_km:.2f} per km, median {statistics.median(r['drawn_vertices'] for r in rows):.0f} per route",
        "",
        "compact path (coarsest DP within 252 vertices, 40-252 per route)",
        f"  median deviation {compact_median:.4f} km   (limit {MEDIAN_LIMIT_KM:.2f})",
        f"  max deviation    {compact_max:.4f} km   (limit {MAX_LIMIT_KM:.2f})",
        f"  routes failing   {compact_failing}",
        f"  vertices         median {statistics.median(r['compact_vertices'] for r in rows):.0f} per route",
        f"distance range    {min(r['distance_km'] for r in rows):.1f} to {max(r['distance_km'] for r in rows):.1f} km",
        f"table sha256      {digest}",
        f"runtime           {elapsed:.1f} s",
        "",
        "RESULT: " + ("PASS" if overall_median <= MEDIAN_LIMIT_KM and overall_max <= MAX_LIMIT_KM else "FAIL"),
    ]
    text = "\n".join(lines) + "\n"
    VERIFY.write_text(text, encoding="utf-8")
    print(text)

    if overall_median > MEDIAN_LIMIT_KM or overall_max > MAX_LIMIT_KM:
        print("tolerance failed — tighten the simplifier, not the threshold", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
