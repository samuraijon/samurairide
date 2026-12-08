#!/usr/bin/env python3
"""Map layers for /map/.

Input   data/derived/route-polylines.json   (DT-017 drawn lines, base64 varint)
        data/derived/route-census.csv       (DT-016 distance, ascent, centroid, season)
Output  data/derived/route-density.csv      (0.05 deg grid: routes touched, km)
        public/data/map/overview.json       (5-point line per route, for z 6-9)
        public/data/map/lookup.json         (route slug -> region chunk, deep links)
        public/data/map/routes/<key>.json   (metadata + full lines, 5 deg chunks)
        public/data/map/density.png         (2048x2048 mercator heat overlay)

The registered table stays DT-016/DT-017; these are page payloads and one density
grid, not a new registered dataset. Deterministic: no timestamps, sorted output.

Encoding note: route-polylines.json is microdegree lat/lon deltas, zigzag varint,
base64. This script decodes it with the same rules as src/lib/polyline.ts.
"""

from __future__ import annotations

import base64
import csv
import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
POLY = ROOT / "data/derived/route-polylines.json"
CENSUS = ROOT / "data/derived/route-census.csv"
DENSITY = ROOT / "data/derived/route-density.csv"
OUT = ROOT / "public/data/map"
OVERVIEW = OUT / "overview.json"
LOOKUP = OUT / "lookup.json"
REGIONS = OUT / "routes"
DENSITY_PNG = OUT / "density.png"

CELL = 0.05          # density cell, degrees (~5 km at the equator)
OVERVIEW_POINTS = 5  # vertices per route at world/continental zoom
REGION = 5.0         # chunk size, degrees


def read_varint(raw: bytes, i: int) -> tuple[int, int]:
    shift = 0
    result = 0
    while True:
        byte = raw[i]
        i += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, i
        shift += 7
        if shift > 49:
            raise ValueError("varint too long")


def decode(encoded: str) -> list[tuple[float, float]]:
    raw = base64.b64decode(encoded)
    i = 0
    lat = lon = 0
    out: list[tuple[float, float]] = []
    while i < len(raw):
        v, i = read_varint(raw, i)
        lat += (v >> 1) ^ -(v & 1)
        v, i = read_varint(raw, i)
        lon += (v >> 1) ^ -(v & 1)
        out.append((lat / 1e6, lon / 1e6))
    return out


def slugify(text: str) -> str:
    import re
    import unicodedata

    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("'", "").replace("\u2019", "")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:60] or "race"


def thin(points: list[tuple[float, float]], count: int) -> list[tuple[float, float]]:
    """Evenly spaced vertices by cumulative angle-free index, endpoints kept."""
    if len(points) <= count:
        return points
    step = (len(points) - 1) / (count - 1)
    picked = [points[round(i * step)] for i in range(count)]
    picked[0], picked[-1] = points[0], points[-1]
    return picked


def mercator_png(cells: dict[tuple[int, int], int], path: Path, size: int = 2048) -> None:
    """Heat overlay in Web Mercator, transparent where empty.

    The raster is drawn from DT-021's 0.05 deg cells, so the registered table and
    the picture on /map/ are the same numbers. One raster pixel covers about
    0.18 deg at world scale; several cells can fall in one pixel, and the pixel
    shows the strongest of them rather than a sum.
    """
    # Bin 5x5 cells (0.25 deg) for the raster: at 2048 px a single 0.05 deg cell
    # is sub-pixel, and stamping every one of them makes a speckle, not a surface.
    bins: dict[tuple[int, int], list[int]] = {}
    for (cy, cx), routes in cells.items():
        key = (cy // 5, cx // 5)
        bins.setdefault(key, []).append(routes)
    counts = sorted(sum(v) / len(v) for v in bins.values())
    # A single dense bin would flatten the rest; normalise at the 98th percentile.
    max_routes = counts[int(len(counts) * 0.98)] if counts else 1
    # A one-pixel mark disappears when a 2048 px world is shown at 1200 px, so
    # each route point is stamped as a soft 5x5 dot. Density is a reading aid,
    # not a measurement: the table DT-021 carries the counts.
    alpha_map = bytearray(size * size)
    colour = bytearray(size * size * 3)
    for (by, bx), vals in bins.items():
        routes = sum(vals) / len(vals)
        lat = (by * 5 + 2.5) * CELL
        lon = (bx * 5 + 2.5) * CELL
        rad = math.radians(max(-85.0, min(85.0, lat)))
        x = int((lon + 180.0) / 360.0 * size)
        y = int((1.0 - math.log(math.tan(rad) + 1.0 / math.cos(rad)) / math.pi) / 2.0 * size)
        if not (0 <= x < size and 0 <= y < size):
            continue
        t = min(1.0, (routes / max_routes) ** 0.45)
        a = int(65 + 85 * t)
        # ink, not heat: the relief is monochrome, so density reads as a light shadow
        r = int(60 - 30 * t)
        g = int(60 - 30 * t)
        b = int(64 - 30 * t)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                dist = (dx * dx + dy * dy) ** 0.5
                if dist > 2.2:
                    continue
                xx, yy = x + dx, y + dy
                if xx < 0 or yy < 0 or xx >= size or yy >= size:
                    continue
                j = yy * size + xx
                aa = int(a * (1 - dist / 2.8))
                if aa > alpha_map[j]:
                    alpha_map[j] = aa
                    colour[j * 3:j * 3 + 3] = bytes((r, g, b))
    data = bytearray(size * size * 4)
    for j in range(size * size):
        data[j * 4:j * 4 + 4] = bytes((colour[j * 3], colour[j * 3 + 1], colour[j * 3 + 2], alpha_map[j]))
    img = Image.frombytes("RGBA", (size, size), bytes(data))
    img.save(path, optimize=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    REGIONS.mkdir(parents=True, exist_ok=True)

    census: dict[str, dict] = {}
    with CENSUS.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            census[row["route_id"]] = row

    polylines: dict[str, str] = json.loads(POLY.read_text(encoding="utf-8"))
    density: dict[tuple[int, int], int] = {}
    density_km: dict[tuple[int, int], float] = {}
    pixels: dict[tuple[int, int], int] = {}
    pixel_size = 2048
    overview: dict[str, list[list[float]]] = {}
    lookup: dict[str, str] = {}
    regions: dict[str, dict[str, dict]] = {}

    missing = 0
    seen: dict[str, int] = {}
    for route_id, encoded in sorted(polylines.items()):
        meta = census.get(route_id)
        if not meta:
            missing += 1
            continue
        points = decode(encoded)
        if len(points) < 2:
            missing += 1
            continue

        base_slug = slugify(route_id)
        seen[base_slug] = seen.get(base_slug, 0) + 1
        # A handful of route names share a slug; suffix keeps every line drawn.
        slug = base_slug if seen[base_slug] == 1 else f"{base_slug}-{seen[base_slug]}"
        season = meta["season"]
        km = float(meta["distance_km"] or 0)
        ascent = float(meta["ascent_m"] or 0)
        clat = float(meta["centroid_lat"])
        clon = float(meta["centroid_lon"])

        thin_line = thin(points, OVERVIEW_POINTS)
        overview[slug] = [[round(lat, 2), round(lon, 2)] for lat, lon in thin_line]

        key = f"r{math.floor((clat + 90) / REGION)}_{math.floor((clon + 180) / REGION)}"
        regions.setdefault(key, {})[slug] = {
            "k": round(km, 1),
            "m": round(ascent),
            "y": int(season) if season else 0,
            "p": [[round(lat, 4), round(lon, 4)] for lat, lon in points],
        }
        lookup[slug] = key
        # Edition pages still link #r-<slugify(name)>; resolve the first match.
        lookup.setdefault(base_slug, key)

        cells = {(math.floor(lat / CELL), math.floor(lon / CELL)) for lat, lon in points}
        share = km / len(cells) if cells else 0
        for cell in cells:
            density[cell] = density.get(cell, 0) + 1
            density_km[cell] = density_km.get(cell, 0.0) + share

        route_pixels: set[tuple[int, int]] = set()
        for lat, lon in points[::2]:
            x = int((lon + 180) / 360 * pixel_size)
            y = int(
                (1 - math.asinh(math.tan(math.radians(lat))) / math.pi)
                / 2
                * pixel_size
            )
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    px_x, px_y = x + dx, y + dy
                    if 0 <= px_x < pixel_size and 0 <= px_y < pixel_size:
                        route_pixels.add((px_x, px_y))
        for pixel in route_pixels:
            pixels[pixel] = pixels.get(pixel, 0) + 1


    with DENSITY.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["cell_lat", "cell_lon", "routes", "km"])
        for (cy, cx) in sorted(density):
            writer.writerow(
                [f"{cy * CELL:.2f}", f"{cx * CELL:.2f}", density[(cy, cx)], f"{density_km[(cy, cx)]:.1f}"]
            )

    OVERVIEW.write_text(json.dumps(overview, separators=(",", ":")), encoding="utf-8")
    LOOKUP.write_text(json.dumps(lookup, separators=(",", ":")), encoding="utf-8")
    for key, lines in regions.items():
        (REGIONS / f"{key}.json").write_text(
            json.dumps(lines, separators=(",", ":")), encoding="utf-8"
        )

    mercator_png(density, DENSITY_PNG)

    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"routes published     {len(overview):,}")
    print(f"routes without meta  {missing}")
    print(f"density cells        {len(density):,}")
    print(f"region chunks        {len(regions):,}")
    print(f"density png          {DENSITY_PNG.stat().st_size:,} bytes")
    print(f"overview json        {OVERVIEW.stat().st_size:,} bytes")
    print(f"lookup json          {LOOKUP.stat().st_size:,} bytes")
    print(f"all map payloads     {total:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
