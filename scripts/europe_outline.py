"""Europe land and country borders for the EuroVelo canvas map.

Input: Natural Earth 1:50m admin-0 countries (public domain), downloaded once to
/tmp/ne50.geojson by the caller. Output: data/geo/europe-50m.json, one ring per
country outer boundary plus the same rings drawn as border lines. The canvas map
uses the rings for the land fill and the lines for the national borders, so the
coastline and the internal borders both come from the same 1:50m source.

Run: python3 scripts/europe_outline.py
"""

import json
import math
import os

SRC = "/tmp/ne50.geojson"
OUT = "data/geo/europe-50m.json"
BOX = (-26.0, 33.0, 46.0, 72.5)  # lon min, lat min, lon max, lat max


def dp(points, tol):
    """Douglas-Peucker on a list of [lon, lat] pairs."""
    if len(points) < 3:
        return points
    ax, ay = points[0]
    bx, by = points[-1]
    dx, dy = bx - ax, by - ay
    den = math.hypot(dx, dy) or 1e-9
    best_i, best_d = 0, -1.0
    for i in range(1, len(points) - 1):
        px, py = points[i]
        d = abs(dy * px - dx * py + bx * ay - by * ax) / den
        if d > best_d:
            best_i, best_d = i, d
    if best_d <= tol:
        return [points[0], points[-1]]
    left = dp(points[: best_i + 1], tol)
    right = dp(points[best_i:], tol)
    return left[:-1] + right


def in_box(p):
    return BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]


def touches_box(ring):
    if any(in_box(p) for p in ring):
        return True
    # A ring that encloses the box without vertices inside it (rare here).
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return not (max(xs) < BOX[0] or min(xs) > BOX[2] or max(ys) < BOX[1] or min(ys) > BOX[3])


def main():
    data = json.load(open(SRC))
    rings = []
    for feature in data["features"]:
        geom = feature.get("geometry") or {}
        if geom.get("type") not in ("Polygon", "MultiPolygon"):
            continue
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for poly in polys:
            for k, ring in enumerate(poly):
                # Outer rings only: the fill is one colour, so holes are invisible.
                if k > 0:
                    continue
                if len(ring) < 4 or not touches_box(ring):
                    continue
                # dp needs two distinct endpoints; a closed ring repeats its first.
                pts = [[round(x, 4), round(y, 4)] for x, y in ring]
                if pts[0] == pts[-1]:
                    pts = pts[:-1]
                simplified = dp(pts, 0.008)
                if len(simplified) >= 3:
                    simplified.append(simplified[0])
                    rings.append(simplified)

    doc = {
        "source": "Natural Earth 1:50m admin-0 countries, public domain",
        "box": list(BOX),
        "rings": rings,
    }
    os.makedirs("data/geo", exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(doc, fh, separators=(",", ":"))
    size = os.path.getsize(OUT)
    points = sum(len(r) for r in rings)
    print(f"{len(rings)} rings, {points} points, {size / 1024:.0f} KB -> {OUT}")


if __name__ == "__main__":
    main()
