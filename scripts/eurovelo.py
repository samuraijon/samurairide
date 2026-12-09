#!/usr/bin/env python3
"""EuroVelo route geometry from OpenStreetMap, via the Overpass API.

Reads no local file: fetches one Overpass response per route (EV1..EV19), keeps it in
data/raw/osm-eurovelo/ (gitignored), stitches the member ways of every route relation of that
number, measures the full geometry, and writes a drawing copy simplified to 300 m.

Data (c) OpenStreetMap contributors, ODbL 1.0. Kept as its own share-alike artefact.

Usage:
    python3 scripts/eurovelo.py 1 2 3        # fetch and measure these routes
    python3 scripts/eurovelo.py --write      # rebuild the derived tables from what is on disk
"""
import hashlib
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data/raw/osm-eurovelo")
OUT_CSV = os.path.join(ROOT, "data/derived/eurovelo-routes.csv")
OUT_JSON = os.path.join(ROOT, "data/derived/eurovelo-geometry.json")
OUT_META = os.path.join(ROOT, "data/derived/eurovelo-routes.meta.json")
ENDPOINT = "https://overpass-api.de/api/interpreter"
UA = "CyclingMeasured/1.0 (handbook research; https://github.com/samuraijon)"
RETRIEVED = "2026-12-09"
TOLERANCE_M = 300.0

CANON = {
    1: "Atlantic Coast Route", 2: "Capitals Route", 3: "Pilgrims Route",
    4: "Central Europe Route", 5: "Via Romea Francigena", 6: "Atlantic - Black Sea",
    7: "Sun Route", 8: "Mediterranean Route", 9: "Baltic - Adriatic",
    10: "Baltic Sea Cycle Route", 11: "East Europe Route", 12: "North Sea Cycle Route",
    13: "Iron Curtain Trail", 14: "Waters of Central Europe", 15: "Rhine Cycle Route",
    17: "Rhone Cycle Route", 19: "Meuse Cycle Route",
}



def haversine(a, b):
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def length_m(line):
    return sum(haversine(line[i], line[i + 1]) for i in range(len(line) - 1))


def perp_m(p, a, b):
    """Distance from p to segment ab, in metres, on a local equirectangular projection."""
    lat0 = math.radians(p[0])
    kx = 111320.0 * math.cos(lat0)
    ky = 110574.0
    ax, ay = (a[1] - p[1]) * kx, (a[0] - p[0]) * ky
    bx, by = (b[1] - p[1]) * kx, (b[0] - p[0]) * ky
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(ax, ay)
    t = max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
    return math.hypot(ax + t * dx, ay + t * dy)


def simplify(line, tol):
    if len(line) < 3:
        return line
    keep = [False] * len(line)
    keep[0] = keep[-1] = True
    stack = [(0, len(line) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        dmax, idx = 0.0, None
        for k in range(i + 1, j):
            d = perp_m(line[k], line[i], line[j])
            if d > dmax:
                dmax, idx = d, k
        if idx is not None and dmax > tol:
            keep[idx] = True
            stack.append((i, idx))
            stack.append((idx, j))
    return [p for p, k in zip(line, keep) if k]


def overpass(q):
    body = urllib.parse.urlencode({"data": q}).encode()
    last = None
    for attempt in range(6):
        req = urllib.request.Request(ENDPOINT, data=body, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                data = r.read()
            doc = json.loads(data)
            return doc
        except Exception as e:  # noqa: BLE001
            last = e
            wait = 10
            print(f"    retry after {e}; wait {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"overpass failed: {last}")


def fetch_osm_api(route_id, ids):
    """Fallback geometry: the OSM main API, one relation at a time.

    Overpass returns HTTP 502 for whole-route geometry under load; the main API returns a relation
    with its member ways and those ways' nodes, which is enough to draw each way without stitching.
    """
    out = []
    for rid in ids:
        url = f"https://api.openstreetmap.org/api/0.6/relation/{rid}/full.json"
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=120) as r:
                    doc = json.load(r)
                break
            except Exception as e:  # noqa: BLE001
                print(f"    osm api retry after {e}", flush=True)
                time.sleep(10 * (attempt + 1))
        else:
            raise RuntimeError(f"osm api failed for relation {rid}")
        nodes = {e["id"]: (e["lat"], e["lon"]) for e in doc["elements"] if e["type"] == "node"}
        ways = {e["id"]: e.get("nodes", []) for e in doc["elements"] if e["type"] == "way"}
        rel = next(e for e in doc["elements"] if e["type"] == "relation" and e["id"] == rid)
        members = []
        for m in rel.get("members", []):
            if m.get("type") != "way" or m["ref"] not in ways:
                continue
            geom = [nodes[n] for n in ways[m["ref"]] if n in nodes]
            if len(geom) >= 2:
                members.append({"type": "way", "ref": m["ref"], "geometry": [{"lat": a, "lon": b} for a, b in geom]})
        out.append({"type": "relation", "id": rid, "tags": rel.get("tags", {}), "members": members})
        time.sleep(1)
    return out


def fetch(route_id):
    """Two phases: the relation ids first, then geometry in small batches.

    One query for a whole route returns HTTP 502 on routes with many sections (EV7 first), so the
    geometry request is split and every batch is merged into one document.
    """
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, f"ev{route_id}.json")
    if os.path.exists(path) and os.path.getsize(path) > 200:
        return path
    base = f'rel["ref"~"^EV ?{route_id}$"]["network"="icn"]["type"="route"]'
    ids_doc = overpass(f"[out:json][timeout:120];{base};out ids;")
    ids = [e["id"] for e in ids_doc.get("elements", []) if e.get("type") == "relation"]
    print(f"  EV{route_id}: {len(ids)} relations")
    if not ids:
        raise SystemExit(f"EV{route_id}: no relations")
    elements = fetch_osm_api(route_id, ids)
    open(path, "w").write(json.dumps({"elements": elements}))
    print(f"  EV{route_id}: {len(elements)} relations, {os.path.getsize(path)/1e6:.1f} MB", flush=True)
    return path


def measure(route_id):
    path = os.path.join(RAW, f"ev{route_id}.json")
    doc = json.load(open(path))
    rels = [e for e in doc.get("elements", []) if e.get("type") == "relation"]
    seen_ways = {}
    names = []
    for rel in rels:
        name = (rel.get("tags") or {}).get("name") or ""
        if name:
            names.append(name)
        for m in rel.get("members", []):
            if m.get("type") != "way" or not m.get("geometry"):
                continue
            seen_ways[m["ref"]] = [(g["lat"], g["lon"]) for g in m["geometry"]]
    full = list(seen_ways.values())
    if not full:
        raise SystemExit(f"EV{route_id}: no way geometry in the response")
    km_full = sum(length_m(w) for w in full) / 1000.0
    lines = [simplify(w, TOLERANCE_M) for w in full]
    km_simple = sum(length_m(w) for w in lines) / 1000.0
    name = max(names, key=len) if names else f"EuroVelo {route_id}"
    # A relation name of the form "... - part Germany" is a section; prefer a short canonical name.
    short = min(names, key=len) if names else name
    lats = [p[0] for w in full for p in w]
    lons = [p[1] for w in full for p in w]
    return {
        "route": f"EV{route_id}",
        "name": f"EuroVelo {route_id} - {CANON[route_id]}" if route_id in CANON else short,
        "relations": len(rels),
        "ways": len(full),
        "points": sum(len(w) for w in full),
        "km": round(km_full, 1),
        "km_drawn": round(km_simple, 1),
        "min_lat": round(min(lats), 4),
        "max_lat": round(max(lats), 4),
        "min_lon": round(min(lons), 4),
        "max_lon": round(max(lons), 4),
        "lines": lines,
    }


def write(rows):
    rows.sort(key=lambda r: int(r["route"][2:]))
    with open(OUT_CSV, "w") as f:
        cols = ["route", "name", "relations", "ways", "points", "km", "km_drawn",
                "min_lat", "max_lat", "min_lon", "max_lon"]
        f.write(",".join(cols) + "\n")
        for r in rows:
            vals = [str(r[c]).replace(",", ";") if c == "name" else str(r[c]) for c in cols]
            f.write(",".join(vals) + "\n")
    payload = {
        "retrieved": RETRIEVED,
        "licence": "ODbL 1.0",
        "source": "OpenStreetMap contributors, EuroVelo route relations (network=icn, ref=EV1..EV19)",
        "simplify_m": TOLERANCE_M,
        "routes": [
            {"id": r["route"], "name": r["name"], "km": r["km"], "km_drawn": r["km_drawn"],
             "lines": [[[round(a, 5), round(b, 5)] for a, b in line] for line in r["lines"]]}
            for r in rows
        ],
    }
    open(OUT_JSON, "w").write(json.dumps(payload, separators=(",", ":")))
    h = {p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in (OUT_CSV, OUT_JSON)}
    meta = {
        "id": "DT-029",
        "name": "EuroVelo route geometry",
        "source_id": "SRC-018",
        "licence": "ODbL 1.0",
        "retrieved": RETRIEVED,
        "rows": len(rows),
        "total_km": round(sum(r["km"] for r in rows), 1),
        "points_full": sum(r["points"] for r in rows),
        "points_drawn": sum(len(l) for r in rows for l in r["lines"]),
        "simplify_m": TOLERANCE_M,
        "sha256": h,
        "script": "scripts/eurovelo.py",
        "note": "Full geometry measured; the drawing copy is Douglas-Peucker at 300 m per member way. "
                "Raw Overpass JSON is in data/raw/osm-eurovelo (gitignored).",
    }
    open(OUT_META, "w").write(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} routes: {meta['total_km']} km, "
          f"{meta['points_full']} full points, {meta['points_drawn']} drawn points")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--write":
        ids = sorted(int(f[2:-5]) for f in os.listdir(RAW) if f.startswith("ev"))
        rows = [measure(i) for i in ids]
        write(rows)
    else:
        ids = [int(a) for a in args]
        for i in ids:
            print(f"EV{i}")
            fetch(i)
