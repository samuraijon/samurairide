#!/usr/bin/env python3
"""Terrain for the EuroVelo routes: ascent, descent and highest point.

Samples each route's OSM member ways every 400 m and reads elevation from the
Mapzen Terrain Tiles on AWS Open Data (terrarium PNG, zoom 9, about 180 m per pixel).
Ascent is summed with a 10 m hysteresis: a climb counts only once it has gained
10 m above the last turning point, which stops DEM noise becoming fake climbing.
That makes the figure a lower bound, not a measurement of every roll in the road.

Elevation sources behind the tiles: SRTM, GMTED2010 and national models, free to
use with attribution (see https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

Usage: python3 scripts/eurovelo_terrain.py [--limit N]
"""
import argparse
import concurrent.futures
import io
import json
import math
import os
import sys
import time
import urllib.request

from PIL import Image

from eurovelo_draw import stitch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data/raw/osm-eurovelo")
TILES = os.path.join(ROOT, "data/raw/dem-terrarium")
OUT_CSV = os.path.join(ROOT, "data/derived/eurovelo-terrain.csv")
OUT_META = os.path.join(ROOT, "data/derived/eurovelo-terrain.meta.json")
ROUTES_CSV = os.path.join(ROOT, "data/derived/eurovelo-routes.csv")
ZOOM = 9
STEP_M = 400.0
HYSTERESIS_M = 10.0
UA = "CyclingMeasured/1.0 (handbook research; https://github.com/samuraijon)"
RETRIEVED = "2026-12-09"


def haversine(a, b):
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def ways_of(path):
    doc = json.load(open(path))
    ways = {}
    for rel in doc.get("elements", []):
        for m in rel.get("members", []):
            if m.get("type") == "way" and m.get("geometry"):
                ways[m["ref"]] = [(g["lat"], g["lon"]) for g in m["geometry"]]
    return list(ways.values())


def tile_xy(lat, lon):
    n = 2 ** ZOOM
    x = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    y = (1.0 - math.log(math.tan(lat_r) + 1 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return int(x), int(y), x - int(x), y - int(y)


_TILE_CACHE = {}


def tile(tx, ty):
    key = (tx, ty)
    if key in _TILE_CACHE:
        return _TILE_CACHE[key]
    path = os.path.join(TILES, str(ZOOM), str(tx), f"{ty}.png")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{ZOOM}/{tx}/{ty}.png"
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                open(path, "wb").write(data)
                break
            except Exception:  # noqa: BLE001
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
    img = Image.open(path).convert("RGB")
    _TILE_CACHE[key] = img
    return img


def elevation(lat, lon):
    tx, ty, fx, fy = tile_xy(lat, lon)
    img = tile(tx, ty)
    px = min(255, max(0, int(fx * 256)))
    py = min(255, max(0, int(fy * 256)))
    r, g, b = img.getpixel((px, py))
    h = (r * 256 + g + b / 256.0) - 32768.0
    # Sea pixels carry bathymetry; a coastal route would otherwise fall 1,000 m
    # into the water and climb back out. Ground is the floor.
    return max(0.0, h)


def sample_line(line):
    """Points roughly every STEP_M metres along one way, plus both ends."""
    out = [line[0]]
    target = STEP_M
    walked = 0.0
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        seg = haversine(a, b)
        if seg <= 0:
            continue
        last = 0.0
        while walked + seg - last >= target:
            t = (target - walked) / seg
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            target += STEP_M
        walked += seg
    if out[-1] != line[-1]:
        out.append(line[-1])
    return out


def ascent_of(series):
    """Positive gain with a hysteresis: noise under 10 m never counts."""
    if not series:
        return 0.0, 0.0, 0.0, 0.0
    lo = hi = series[0]
    up = down = 0.0
    anchor = series[0]
    for h in series[1:]:
        lo, hi = min(lo, h), max(hi, h)
        delta = h - anchor
        if delta >= HYSTERESIS_M:
            up += delta
            anchor = h
        elif delta <= -HYSTERESIS_M:
            down -= delta
            anchor = h
    return up, down, lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    os.makedirs(TILES, exist_ok=True)
    routes = {}
    ids = sorted((f for f in os.listdir(RAW) if f.startswith("ev") and f.endswith(".json")),
                 key=lambda f: int(f[2:-5]))
    if args.limit:
        ids = ids[: args.limit]
    for f in ids:
        rid = f"EV{int(f[2:-5])}"
        routes[rid] = stitch(ways_of(os.path.join(RAW, f)))
        print(f"{rid}: {len(routes[rid])} chains", flush=True)

    # Read the measured lengths so ascent per km uses the same distance as the bar chart.
    km = {}
    for line in open(ROUTES_CSV).read().splitlines()[1:]:
        cells = line.split(",")
        km[cells[0]] = float(cells[5])

    # Unique tiles for one pass of parallel downloads, so the sample loop does no network.
    needed = set()
    for ways in routes.values():
        for line in ways:
            for lat, lon in sample_line(line):
                tx, ty, _, _ = tile_xy(lat, lon)
                needed.add((tx, ty))
    missing = [t for t in needed if not os.path.exists(os.path.join(TILES, str(ZOOM), str(t[0]), f"{t[1]}.png"))]
    print(f"tiles needed {len(needed)}, to fetch {len(missing)}", flush=True)

    def fetch(t):
        try:
            tile(t[0], t[1])
            return 0
        except Exception as exc:  # noqa: BLE001
            print(f"  tile {t}: {exc}", file=sys.stderr)
            return 1

    if missing:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            done = sum(pool.map(fetch, missing))
        print(f"fetched {done} of {len(missing)} tiles", flush=True)

    rows = []
    for rid, ways in routes.items():
        up = down = 0.0
        lo, hi = 9000.0, -500.0
        n = 0
        series_all = []
        for line in ways:
            pts = sample_line(line)
            heights = [elevation(lat, lon) for lat, lon in pts]
            series_all.extend(heights)
            n += len(heights)
            u, d, l, h = ascent_of(heights)
            up += u
            down += d
            lo, hi = min(lo, l), max(hi, h)
        r = {
            "route": rid,
            "km": km.get(rid, ""),
            "samples": n,
            "ascent_m": round(up),
            "descent_m": round(down),
            "min_m": round(lo),
            "max_m": round(hi),
            "ascent_per_km": round(up / km[rid], 1) if km.get(rid) else "",
        }
        rows.append(r)
        print(f"{rid}: {r['ascent_m']} m up, {r['ascent_per_km']} m/km, max {r['max_m']} m", flush=True)

    rows.sort(key=lambda r: int(r["route"][2:]))
    cols = ["route", "km", "samples", "ascent_m", "descent_m", "min_m", "max_m", "ascent_per_km"]
    with open(OUT_CSV, "w") as fh:
        fh.write(",".join(cols) + "\n")
        for r in rows:
            fh.write(",".join(str(r[c]) for c in cols) + "\n")

    import hashlib
    sha = hashlib.sha256(open(OUT_CSV, "rb").read()).hexdigest()
    meta = {
        "id": "DT-033",
        "name": "EuroVelo terrain profile",
        "path": "data/derived/eurovelo-terrain.csv",
        "recipe": "scripts/eurovelo_terrain.py",
        "rules": "R3",
        "generated": RETRIEVED,
        "source_id": "SRC-022",
        "licence": "free use with attribution (SRTM, GMTED2010 and national models, via Mapzen Terrain Tiles)",
        "retrieved": RETRIEVED,
        "rows": len(rows),
        "method": "Each route's OSM member ways are joined at shared nodes and sampled every 400 m; "
                  "elevation is read from Mapzen Terrain Tiles (terrarium, zoom 9, about 180 m per "
                  "pixel) at the nearest pixel. Ascent and descent are summed with a 10 m hysteresis, so "
                  "changes under 10 m are treated as noise. Ascent per km divides by the measured OSM "
                  "length in DT-029.",
        "inputs": ["data/raw/osm-eurovelo", "data/derived/eurovelo-routes.csv",
                   "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/"],
        "output_sha256": sha,
        "script": "scripts/eurovelo_terrain.py",
        "note": "Lower bound on climbing: 400 m sampling and 10 m hysteresis both remove small climbs. "
                "Coastline and border areas mix DEM sources. Raw tiles are in data/raw/dem-terrarium (gitignored).",
    }
    open(OUT_META, "w").write(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows -> {OUT_CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
