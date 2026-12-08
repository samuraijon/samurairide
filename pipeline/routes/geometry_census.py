#!/usr/bin/env python3
"""Douglas–Peucker census: one drawn line per route, measured as drawn — the geometry R3 needs.

Input   data/raw/ugent/gpx_files.zip        (CC BY 4.0, 8,092 GPX)
        pipeline/routes/geometry.py         (the R2 algorithms, imported, not copied)
Output  data/derived/route-geometry-census.csv
        data/derived/route-polylines.json   (the drawn lines, base64 varint, see below)
        data/derived/route-geometry-census.meta.json
        verification/route-geometry-census.txt

The two near-neighbours, and why this is neither:

* `DT-012` is a **203-route sample** proving the R2 design.
* `DT-016` is a **full census with no simplification**: distance, ascent, bbox, centroid.
* `DT-017` is the **full census with simplification**: every route has exactly one drawn
  line, the deviation of that line is measured, and the line published for the pages
  is *the same line that was measured*. Version 1 of this script failed that last
  point — it measured a 252-vertex line and published a 48-point subsample, which is a
  tolerance claim about a drawing nobody sees. That is fixed here.

Simplification rule: start at 0.002 degrees of latitude (~222 m) and halve the tolerance
until the measured line satisfies the R2 limits (median <= 0.40 km, max <= 0.71 km).
A coarser line is a smaller page; the tolerance is the constraint, not a vertex budget.
A route that still fails at the finest tolerance is recorded with `tolerance_pass=no`
and is never drawn.

Payload encoding: coordinates are microdegrees, delta-encoded, zigzag-varint, base64.
That keeps an 8,092-route payload near a few megabytes instead of twenty, and the
decoder is twenty lines in `src/lib/polyline.ts`. The payload is not the registered
table — the CSV is — and the manifest carries both hashes.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import importlib.util
import json
import statistics
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
GEOM = ROOT / "pipeline/routes/geometry.py"
OUT = ROOT / "data/derived/route-geometry-census.csv"
POLY = ROOT / "data/derived/route-polylines.json"
META = ROOT / "data/derived/route-geometry-census.meta.json"
VERIFY = ROOT / "verification/route-geometry-census.txt"

START_TOL_DEG = 0.002        # ~222 m; coarse first, tightened only when needed
MIN_TOL_DEG = 0.0001         # ~11 m; below this we call it a failure and publish nothing
PROGRESS_EVERY = 250


def load_geometry():
    spec = importlib.util.spec_from_file_location("geom", GEOM)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def varint(value: int) -> bytes:
    out = bytearray()
    more = True
    while more:
        byte = value & 0x7F
        value >>= 7
        more = value > 0
        out.append(byte | (0x80 if more else 0))
    return bytes(out)


def encode_line(points: list[tuple[float, float]]) -> str:
    """lat/lon pairs -> base64(varint(zigzag(delta lat)) interleaved with lon)."""
    raw = bytearray()
    prev_lat = prev_lon = 0
    for lon, lat in points:
        lat_i = round(lat * 1_000_000)
        lon_i = round(lon * 1_000_000)
        for delta in (lat_i - prev_lat, lon_i - prev_lon):
            zig = (delta << 1) ^ (delta >> 63) if delta < 0 else (delta << 1)
            raw.extend(varint(zig))
        prev_lat, prev_lon = lat_i, lon_i
    return base64.b64encode(bytes(raw)).decode("ascii")


def main() -> int:
    geom = load_geometry()
    started = time.time()
    zf = zipfile.ZipFile(ZIP)
    members = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))

    rows: list[dict] = []
    polylines: dict[str, str] = {}
    unreadable = 0
    for idx, name in enumerate(members, 1):
        try:
            points = geom.read_gpx(zf.read(name))
        except Exception:
            unreadable += 1
            continue
        if len(points) < 2:
            unreadable += 1
            continue

        distance = sum(
            geom.haversine_km((points[i - 1][0], points[i - 1][1]), (points[i][0], points[i][1]))
            for i in range(1, len(points))
        )
        elevations = [p[2] for p in points if p[2] is not None]
        ascent = sum(max(0.0, elevations[i] - elevations[i - 1]) for i in range(1, len(elevations)))

        plane = geom.project(points)
        tol = START_TOL_DEG
        kept = geom.douglas_peucker(plane, tol * geom.KM_PER_DEG)
        dev = geom.deviation_km(plane, kept)
        med, mx = statistics.median(dev), max(dev)
        while (med > geom.MEDIAN_LIMIT_KM or mx > geom.MAX_LIMIT_KM) and tol > MIN_TOL_DEG:
            tol /= 2
            kept = geom.douglas_peucker(plane, tol * geom.KM_PER_DEG)
            dev = geom.deviation_km(plane, kept)
            med, mx = statistics.median(dev), max(dev)

        passed = med <= geom.MEDIAN_LIMIT_KM and mx <= geom.MAX_LIMIT_KM
        route_id = Path(name).stem.strip()

        rows.append(
            {
                "route_id": route_id,
                "file": name,
                "n_points": len(points),
                "distance_km": round(distance, 3),
                "ascent_m": round(ascent, 1),
                "drawn_vertices": len(kept),
                "tolerance_deg": round(tol, 6),
                "median_dev_km": round(med, 4),
                "max_dev_km": round(mx, 4),
                "tolerance_pass": "yes" if passed else "no",
            }
        )

        if passed and len(kept) >= 2:
            line = [(points[i][1], points[i][0]) for i in kept]
            polylines[route_id] = encode_line(line)

        if idx % PROGRESS_EVERY == 0:
            print(f"  {idx}/{len(members)} routes, {time.time() - started:.0f}s", flush=True)

    rows.sort(key=lambda r: r["route_id"])
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)

    POLY.write_text(json.dumps(polylines, separators=(",", ":")), encoding="utf-8")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    poly_digest = hashlib.sha256(POLY.read_bytes()).hexdigest()

    failures = [r for r in rows if r["tolerance_pass"] == "no"]
    overall_median = statistics.median(r["median_dev_km"] for r in rows)
    overall_max = max(r["max_dev_km"] for r in rows)
    vertices = [r["drawn_vertices"] for r in rows]

    META.write_text(
        json.dumps(
            {
                "id": "DT-017",
                "path": "data/derived/route-geometry-census.csv",
                "recipe": "pipeline/routes/geometry_census.py",
                "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
                "output_sha256": digest,
                "rows": len(rows),
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-005)",
                "chart_payload": {
                    "path": "data/derived/route-polylines.json",
                    "sha256": poly_digest,
                    "encoding": "base64(varint(zigzag(microdegree deltas))) per line: lat,lon interleaved",
                },
                "rules": [
                    "census, not a sample: every readable .gpx member of the deposit (8,092)",
                    "exactly one drawn line per route, and the measured line is the published line",
                    "the R2 limits are earned per route: median <= 0.40 km and max <= 0.71 km",
                    "simplification starts at 0.002 deg and halves until the measured line passes; a vertex budget is not used",
                    "a failing route is recorded as tolerance_pass=no and is never drawn on a page",
                    f"drawn vertices: median {int(statistics.median(vertices))}, max {max(vertices)}",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Douglas-Peucker census — every route, the drawn line measured as drawn",
        "",
        f"routes                 {len(rows)} ({unreadable} unreadable)",
        f"tolerance failures     {len(failures)}",
        f"overall median dev     {overall_median:.4f} km (limit 0.40)",
        f"overall max dev        {overall_max:.4f} km (limit 0.71)",
        f"drawn vertices         median {int(statistics.median(vertices))}, max {max(vertices)}",
        f"routes published       {len(polylines)}",
        f"payload bytes          {len(POLY.read_bytes()):,}",
        f"runtime                {time.time() - started:.0f} s",
        "",
        f"sha256 {digest}  (route-geometry-census.csv, the registered table)",
        f"sha256 {poly_digest}  (route-polylines.json, the page payload)",
        "",
        f"RESULT: {'PASS' if not failures else 'FAIL'} — a failing route is never drawn",
    ]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
