#!/usr/bin/env python3
"""DT-081: 40-point elevation profiles for every GPX route in the deposit.

Input   data/raw/ugent/gpx_files.zip  (DS-005)
Output  data/derived/route-elevation-profiles.csv
        data/derived/route-elevation-profiles.meta.json

Study C2 needs an elevation series for every route, not the 203-route sample
DT-013 draws. Each trace is resampled at 40 evenly spaced points by distance
before the elevation is read, so profile shape is comparable across routes of
different length. Elevation is kept in metres as well as normalised 0-1, so the
shape and the scale can be separated.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / "data/raw/ugent/gpx_files.zip"
OUT = ROOT / "data/derived/route-elevation-profiles.csv"
META = ROOT / "data/derived/route-elevation-profiles.meta.json"
POINTS = 40
NS = {"g": "http://www.topografix.com/GPX/1/1"}


def haversine(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371.0088 * 2 * math.asin(math.sqrt(h))


def read_trace(data: bytes) -> tuple[list[float], list[float]]:
    """Return cumulative distance (km) and elevation (m) for the first track."""
    root = ET.fromstring(data)
    lat = []
    lon = []
    ele = []
    for pt in root.iter():
        tag = pt.tag.split("}")[-1]
        if tag != "trkpt" and tag != "rtept":
            continue
        try:
            lat.append(float(pt.attrib["lat"]))
            lon.append(float(pt.attrib["lon"]))
        except (KeyError, ValueError):
            continue
        e = None
        for child in pt:
            if child.tag.split("}")[-1] == "ele" and child.text:
                try:
                    e = float(child.text)
                except ValueError:
                    e = None
                break
        ele.append(e if e is not None else math.nan)
    if len(lat) < 2:
        return [], []
    dist = [0.0]
    for i in range(1, len(lat)):
        dist.append(dist[-1] + haversine((lat[i - 1], lon[i - 1]), (lat[i], lon[i])))
    return dist, ele


def resample(dist: list[float], ele: list[float]) -> list[float]:
    total = dist[-1]
    if total <= 0:
        return []
    out = []
    j = 0
    for k in range(POINTS):
        target = total * k / (POINTS - 1)
        while j + 1 < len(dist) and dist[j + 1] < target:
            j += 1
        if j + 1 >= len(dist):
            out.append(ele[-1])
            continue
        span = dist[j + 1] - dist[j]
        frac = 0.0 if span <= 0 else (target - dist[j]) / span
        a, b = ele[j], ele[j + 1]
        if math.isnan(a):
            a = b
        if math.isnan(b):
            b = a
        out.append(a + (b - a) * frac)
    return out


def main() -> None:
    files = 0
    kept = 0
    skipped = []
    rows = []
    with zipfile.ZipFile(ZIP) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith(".gpx")]
        for name in sorted(names):
            files += 1
            try:
                dist, ele = read_trace(zf.read(name))
            except ET.ParseError:
                skipped.append([name, "unreadable XML"])
                continue
            if len(dist) < 2 or all(math.isnan(e) for e in ele):
                skipped.append([name, "no elevation or fewer than two points"])
                continue
            prof = resample(dist, ele)
            if not prof:
                skipped.append([name, "zero-length trace"])
                continue
            lo, hi = min(prof), max(prof)
            span = hi - lo
            route_id = re.sub(r"^gpx_[^/]*/", "", name)[:-4].strip()
            row = {
                "route_id": route_id,
                "distance_km": round(dist[-1], 3),
                "min_m": round(lo, 1),
                "max_m": round(hi, 1),
                "ascent_m": round(sum(max(0.0, prof[i] - prof[i - 1]) for i in range(1, POINTS)), 1),
            }
            for k, v in enumerate(prof):
                row[f"p{k:02d}_m"] = round(v, 1)
                row[f"p{k:02d}_n"] = round((v - lo) / span, 4) if span > 0 else 0.0
            rows.append(row)
            kept += 1

    fields = ["route_id", "distance_km", "min_m", "max_m", "ascent_m"]
    fields += [f"p{k:02d}_m" for k in range(POINTS)]
    fields += [f"p{k:02d}_n" for k in range(POINTS)]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "id": "DT-081",
        "path": "data/derived/route-elevation-profiles.csv",
        "recipe": "pipeline/routes/elevation_profiles.py",
        "inputs": [{"id": "DS-005", "path": "data/raw/ugent/gpx_files.zip"}],
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "CC BY 4.0 (inherited from DS-005)",
        "rules": [
            f"every readable GPX member resampled at {POINTS} points by cumulative haversine distance",
            "elevation read from each trkpt; a missing ele is filled from its neighbour, never from a model",
            "p00_n-p39_n are min-max normalised, so shape survives and scale does not",
            "p00_m-p39_m keep metres, so a flat route and an alpine route differ in scale",
            "a trace with no elevation at all is skipped and counted, never flattened to zero",
        ],
        "skipped": skipped,
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"gpx members {files:,}; kept {kept:,}; skipped {len(skipped):,}")
    if skipped[:5]:
        print("first skips:", skipped[:5])


if __name__ == "__main__":
    main()
