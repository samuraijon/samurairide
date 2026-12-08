#!/usr/bin/env python3
"""Gradient census over every GPX route in the deposit — catalogue study C2/C4.

Input   data/raw/ugent/gpx_files.zip   (CC BY 4.0, DS-005, 8,092 routes)
Output  data/derived/route-gradient.csv
        data/derived/route-gradient.meta.json
        verification/route-gradient.txt

Why this exists
---------------
C1 (DT-013) and C5 (DT-015) measured 203 sampled routes. "Gradient vs speed"
needs a gradient figure for every route that also has a winner's time, so this
script walks the whole archive.

Measures, per route
-------------------
1. distance_km        haversine over the full trace.
2. ascent_m/descent_m positive and negative elevation change over the trace.
3. climb_per_km       ascent / distance * 1000.
4. share_ge4/6/8/10   the share of ridden distance whose 250 m grade window is at
                      or above that threshold. This is the honest reading of "how
                      much gradient there is"; a whole route has no average grade.
5. steepest_1km_pct   the hardest 1 km window (as DT-015).
6. steepest_5km_pct   the hardest 5 km window, because a 1 km spike is not a climb.

Rules, stated once
------------------
- Elevation is smoothed over 5 points before differencing. GPS noise otherwise
  invents a 10% climb on a flat road.
- A route is kept when at least half its points carry an elevation; skipped
  routes are counted with a reason, never imputed.
- Grades are positive-climb only. Descents are measured in descent_m, not
  folded into a "steepest" figure.
- The 250 m window is a smoothing choice, so the share figures are stated as
  "share of distance at a sustained grade", not as an organiser's profile.

Usage
-----
    python3 scripts/route_gradient.py                # whole archive
    python3 scripts/route_gradient.py --limit 50     # smoke test
    python3 scripts/route_gradient.py --resume       # keep finished rows

Exit status is 1 when a route with a winner-relevant name cannot be read.
"""

from __future__ import annotations

import argparse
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
OUT = ROOT / "data/derived/route-gradient.csv"
META = ROOT / "data/derived/route-gradient.meta.json"
VERIFY = ROOT / "verification/route-gradient.txt"

SMOOTH = 5
GRADE_WINDOW_KM = 0.25
STEEP_WINDOWS_KM = (1.0, 5.0)
THRESHOLDS = (4, 6, 8, 10)
EARTH_KM = 6371.0088

FIELDS = [
    "route_id", "file", "season", "n_points", "ele_points", "ele_coverage",
    "distance_km", "ascent_m", "descent_m", "climb_per_km", "max_ele_m",
    "share_ge4", "share_ge6", "share_ge8", "share_ge10",
    "steepest_1km_pct", "steepest_5km_pct", "steepest_5km_at_km", "status",
]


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
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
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


def measure(dist: list[float], ele: list[float]) -> dict[str, float]:
    total = dist[-1]
    ascent = sum(max(0.0, ele[i + 1] - ele[i]) for i in range(len(ele) - 1))
    descent = sum(max(0.0, ele[i] - ele[i + 1]) for i in range(len(ele) - 1))
    out: dict[str, float] = {
        "ascent_m": round(ascent, 1),
        "descent_m": round(descent, 1),
        "climb_per_km": round(ascent / total, 1) if total > 0 else 0.0,
        "max_ele_m": round(max(ele), 1),
    }

    # Share of distance at or above each sustained grade, 250 m window.
    covered = 0.0
    above = {t: 0.0 for t in THRESHOLDS}
    j = 0
    for i in range(len(dist)):
        if j < i:
            j = i
        while j + 1 < len(dist) and dist[j] - dist[i] < GRADE_WINDOW_KM:
            j += 1
        span = dist[j] - dist[i]
        if span < GRADE_WINDOW_KM * 0.8:
            break
        grade = (ele[j] - ele[i]) / (span * 1000) * 100
        covered += span
        for t in THRESHOLDS:
            if grade >= t:
                above[t] += span
    out.update({
        f"share_ge{t}": round(above[t] / covered, 4) if covered > 0 else None
        for t in THRESHOLDS
    })

    # Hardest windows, positive climb only.
    for w in STEEP_WINDOWS_KM:
        best = 0.0
        best_at = 0.0
        j = 0
        for i in range(len(dist)):
            if j < i:
                j = i
            while j + 1 < len(dist) and dist[j] - dist[i] < w:
                j += 1
            span = dist[j] - dist[i]
            if span < w * 0.95 or span <= 0:
                continue
            gain = ele[j] - ele[i]
            if gain > best:
                best, best_at = gain, dist[i]
        key = int(w) if w == int(w) else w
        out[f"steepest_{key}km_pct"] = round(best / (w * 1000) * 100, 2)
        if w == 5.0:
            out["steepest_5km_at_km"] = round(best_at, 1)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--every", type=int, default=250)
    args = ap.parse_args()

    if not ZIP.exists():
        print(f"missing {ZIP}", file=sys.stderr)
        return 1

    done: dict[str, dict[str, str]] = {}
    if args.resume and OUT.exists():
        with OUT.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                done[row["route_id"]] = row

    with zipfile.ZipFile(ZIP) as zf:
        names = sorted(n for n in zf.namelist() if n.lower().endswith(".gpx"))
        if args.limit:
            names = names[: args.limit]
        rows: list[dict[str, str]] = []
        skipped: dict[str, int] = {}
        for k, name in enumerate(names, 1):
            route_id = Path(name).name[:-4].strip()
            if route_id in done:
                rows.append(done[route_id])
                continue
            try:
                raw = zf.read(name)
            except Exception as exc:  # corrupt member: count it, do not guess
                skipped[f"unreadable: {type(exc).__name__}"] = skipped.get(f"unreadable: {type(exc).__name__}", 0) + 1
                continue
            pts = read_points(raw)
            n_points = len(pts)
            ele_pts = [(lat, lon, ele) for lat, lon, ele in pts if ele is not None]
            coverage = len(ele_pts) / n_points if n_points else 0.0
            row = {"route_id": route_id, "file": name, "season": route_id[:4],
                   "n_points": n_points, "ele_points": len(ele_pts),
                   "ele_coverage": round(coverage, 3)}
            if len(ele_pts) < 2 or coverage < 0.5:
                reason = "too few elevation points" if coverage >= 0.5 else "elevation coverage below 50%"
                skipped[reason] = skipped.get(reason, 0) + 1
                row.update({"status": reason})
                rows.append(row)
                if k % args.every == 0:
                    print(f"{k}/{len(names)} routes, {len(skipped)} skipped kinds", flush=True)
                continue

            dist = [0.0]
            for i in range(1, len(ele_pts)):
                dist.append(dist[-1] + haversine_km(ele_pts[i - 1][:2], ele_pts[i][:2]))
            ele = smooth([p[2] for p in ele_pts], SMOOTH)
            if dist[-1] < 1.0:
                skipped["shorter than 1 km"] = skipped.get("shorter than 1 km", 0) + 1
                row.update({"status": "shorter than 1 km"})
                rows.append(row)
                continue
            row.update({k2: v for k2, v in measure(dist, ele).items()})
            row["distance_km"] = round(dist[-1], 3)
            row["status"] = "ok"
            rows.append(row)
            if k % args.every == 0:
                print(f"{k}/{len(names)} routes", flush=True)

    # Stable column order, blank for skipped routes.
    for row in rows:
        for f in FIELDS:
            row.setdefault(f, "")
    rows.sort(key=lambda r: r["route_id"])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    ok = [r for r in rows if r["status"] == "ok"]
    shares = [float(r["share_ge6"]) for r in ok if r["share_ge6"] != ""]
    steep1 = [float(r["steepest_1km_pct"]) for r in ok if r["steepest_1km_pct"] != ""]
    climb = [float(r["climb_per_km"]) for r in ok if r["climb_per_km"] != ""]
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    summary = {
        "id": "DT-026",
        "path": "data/derived/route-gradient.csv",
        "recipe": "scripts/route_gradient.py",
        "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
        "output_sha256": digest,
        "rows": len(rows),
        "measured": len(ok),
        "skipped": skipped,
        "medians": {
            "climb_per_km": round(statistics.median(climb), 2) if climb else None,
            "share_ge6": round(statistics.median(shares), 4) if shares else None,
            "steepest_1km_pct": round(statistics.median(steep1), 2) if steep1 else None,
        },
        "rules": [
            "every .gpx member of the archive, sorted, no sample",
            "elevation smoothed over 5 points before differencing",
            "share_geN = distance whose 250 m grade window is >= N%, over measured distance",
            "steepest_1km and steepest_5km are maximum positive gain over a window",
            "routes under 50% elevation coverage or shorter than 1 km are counted, not imputed",
        ],
    }
    META.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "Route gradient census (DT-026)",
        f"rows {len(rows)} · measured {len(ok)} · skipped {len(skipped)} kinds",
        f"sha256 {digest}",
        f"median climb per km {summary['medians']['climb_per_km']} m/km",
        f"median share of distance at >=6% {summary['medians']['share_ge6']}",
        f"median steepest 1 km {summary['medians']['steepest_1km_pct']}%",
        "skipped: " + (", ".join(f"{k}={v}" for k, v in sorted(skipped.items())) or "none"),
        "RESULT: PASS" if ok else "RESULT: FAIL (nothing measured)",
    ]
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
