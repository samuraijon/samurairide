#!/usr/bin/env python3
"""EuroVelo drawing payloads, one per level of detail.

The OSM geometry is 2.03 million points. Drawing all of it in the page is what made
the page heavy, so this script writes the same routes at four tolerances for a
canvas map that swaps level as you zoom:

    l0  2,000 m   overview
    l1    600 m
    l2    200 m
    l3     60 m   one file per route, fetched only when that route is in view
    l4     15 m   the same, only at street zoom

Format (little endian):
    magic  "EVB1"
    u8     level index
    u16    tolerance in metres
    u16    route count
    route: u8 id length, id bytes, u16 line count
    line:  u32 point count, then zigzag varint deltas of lat, lon in 1e-5 degrees

The geometry is (c) OpenStreetMap contributors, ODbL 1.0, and stays a separate
share-alike artefact.

Usage: python3 scripts/eurovelo_draw.py
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data/raw/osm-eurovelo")
OUT = os.path.join(ROOT, "public/data/eurovelo")
LEVELS = [2000, 600, 200, 60, 15]
SCALE = 100000  # 1e-5 degree, about 1.1 m


def haversine(a, b):
    import math
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def perp_m(p, a, b):
    import math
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


def ways_of(path):
    doc = json.load(open(path))
    ways = {}
    for rel in doc.get("elements", []):
        for m in rel.get("members", []):
            if m.get("type") == "way" and m.get("geometry"):
                ways[m["ref"]] = [(g["lat"], g["lon"]) for g in m["geometry"]]
    return list(ways.values())


def stitch(ways):
    """Join member ways into chains at shared endpoints.

    Every OSM way keeps both endpoints under Douglas-Peucker, so 233k separate ways
    cost at least 466k points at every tolerance. Joining them at identical node
    coordinates (the same node appears with the same lat/lon) cuts the endpoint count
    and lets a coarse tolerance remove the detail it is meant to remove.
    """
    remaining = list(ways)
    ends = {}
    for i, w in enumerate(remaining):
        for key in (f"{w[0][0]:.6f},{w[0][1]:.6f}", f"{w[-1][0]:.6f},{w[-1][1]:.6f}"):
            ends.setdefault(key, []).append(i)
    used = [False] * len(remaining)
    chains = []
    for i, w in enumerate(remaining):
        if used[i]:
            continue
        used[i] = True
        chain = list(w)
        for direction in (1, 1, 1, 1, -1, -1, -1, -1):  # keep extending, tail and head
            for _ in range(len(remaining)):
                key = f"{chain[-1 if direction == 1 else 0][0]:.6f},{chain[-1 if direction == 1 else 0][1]:.6f}"
                nxt = None
                for j in ends.get(key, []):
                    if used[j] or j == i:
                        continue
                    w2 = remaining[j]
                    if f"{w2[0][0]:.6f},{w2[0][1]:.6f}" == key:
                        nxt = w2
                    elif f"{w2[-1][0]:.6f},{w2[-1][1]:.6f}" == key:
                        nxt = list(reversed(w2))
                    if nxt is not None:
                        used[j] = True
                        break
                if nxt is None:
                    break
                seg = nxt[1:]
                if direction == 1:
                    chain.extend(seg)
                else:
                    chain = list(reversed(seg)) + chain
        chains.append(chain)
    return chains


def varint(n):
    out = bytearray()
    n = (n << 1) ^ (n >> 63) if n < 0 else n << 1
    n &= (1 << 64) - 1
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def encode(routes, level=0, tol=0):
    out = bytearray(b"EVB1")
    out += struct.pack("<BHH", level, tol, len(routes))
    for route_id, lines in routes:
        out += struct.pack("<B", len(route_id)) + route_id.encode()
        out += struct.pack("<H", len(lines))
        for line in lines:
            out += struct.pack("<I", len(line))
            plat = plon = 0
            for lat, lon in line:
                ilat, ilon = round(lat * SCALE), round(lon * SCALE)
                out += varint(ilat - plat) + varint(ilon - plon)
                plat, plon = ilat, ilon
    return bytes(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "l3"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "l4"), exist_ok=True)
    ids = sorted((f for f in os.listdir(RAW) if f.startswith("ev") and f.endswith(".json")),
                 key=lambda f: int(f[2:-5]))
    geometry = {}
    for f in ids:
        rid = f"EV{int(f[2:-5])}"
        ways = ways_of(os.path.join(RAW, f))
        geometry[rid] = stitch(ways)
        print(f"{rid}: {len(ways)} ways -> {len(geometry[rid])} chains", flush=True)

    for level, tol in enumerate(LEVELS):
        routes = [(rid, [simplify(c, tol) for c in chains]) for rid, chains in geometry.items()]
        points = sum(len(l) for _, lines in routes for l in lines)
        if level < 3:
            data = encode(routes, level, tol)
            path = os.path.join(OUT, f"routes-l{level}.bin")
            open(path, "wb").write(data)
            print(f"l{level} {tol} m: {points:,} points, {len(data)/1e6:.2f} MB -> {path}")
        else:
            total = 0
            for rid, lines in routes:
                data = encode([(rid, lines)], level, tol)
                open(os.path.join(OUT, f"l{level}/{rid}.bin"), "wb").write(data)
                total += len(data)
                print(f"  {rid}: {sum(len(l) for l in lines):,} points, {len(data)/1e3:.0f} kB")
            print(f"l{level} {tol} m: {points:,} points, {total/1e6:.2f} MB across {len(routes)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
