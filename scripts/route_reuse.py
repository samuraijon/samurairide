#!/usr/bin/env python3
"""How much of a race route comes back the next edition.

Input   data/derived/route-polylines.json   (DT-017 drawn lines, base64 varint)
        data/derived/route-census.csv       (DT-016 route_id, season)
        data/derived/corpus.csv             (DT-003 is_stage per race and season)
Output  data/derived/route-reuse.csv

Each held course is rasterised onto a 0.01 degree grid (about 1.1 km north-south)
by walking every segment and marking the cells it crosses. Two editions of the
same race are compared with the Jaccard index: shared cells divided by all cells
either edition touches. 1.0 means the same roads, 0 means no shared cell.

Consecutive means the next held edition, which may be one or more seasons later;
the gap is written on every row rather than filled. Pairs where either route
covers fewer than 10 cells are dropped: a tight circuit repeats inside one cell
and makes the ratio noisy. Two same-season pairs are dropped for the same reason.

Deterministic: no timestamps, rows sorted by race then season.
"""
from __future__ import annotations

import base64
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLY = ROOT / "data" / "derived" / "route-polylines.json"
CENSUS = ROOT / "data" / "derived" / "route-census.csv"
CORPUS = ROOT / "data" / "derived" / "corpus.csv"
OUT = ROOT / "data" / "derived" / "route-reuse.csv"

CELL = 0.01       # degrees, about 1.1 km north-south
STEP = 0.002      # sampling step along a segment, degrees
MIN_CELLS = 10    # routes below this are too small to compare fairly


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
    out = []
    while i < len(raw):
        delta, i = read_varint(raw, i)
        lat += (delta >> 1) ^ -(delta & 1)
        delta, i = read_varint(raw, i)
        lon += (delta >> 1) ^ -(delta & 1)
        out.append((lon / 1e6, lat / 1e6))
    return out


def cells(points: list[tuple[float, float]]) -> set[tuple[int, int]]:
    out: set[tuple[int, int]] = set()
    for (lon1, lat1), (lon2, lat2) in zip(points, points[1:]):
        steps = max(1, math.ceil(max(abs(lat2 - lat1), abs(lon2 - lon1)) / STEP))
        for s in range(steps + 1):
            f = s / steps
            lat = lat1 + (lat2 - lat1) * f
            lon = lon1 + (lon2 - lon1) * f
            out.add((math.floor(lat / CELL), math.floor(lon / CELL)))
    if points:
        out.add((math.floor(points[0][1] / CELL), math.floor(points[0][0] / CELL)))
    return out


def main() -> None:
    polylines: dict[str, str] = json.loads(POLY.read_text(encoding="utf-8"))

    routes: dict[str, list[tuple[str, int]]] = {}
    with CENSUS.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            route_id = row["route_id"].strip()
            season = int(row["season"])
            name = route_id[len(str(season)):].strip() if route_id.startswith(str(season)) else route_id
            routes.setdefault(name, []).append((route_id, season))

    stage: dict[tuple[str, int], int] = {}
    with CORPUS.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            stage[(row["race_name"].strip(), int(row["season"]))] = int(row["is_stage"] or 0)

    rows = []
    for name, editions in routes.items():
        editions.sort(key=lambda e: e[1])
        shapes = []
        for route_id, season in editions:
            encoded = polylines.get(route_id)
            if not encoded:
                continue
            shape = cells(decode(encoded))
            if shape:
                shapes.append((season, shape, route_id))
        for (season_a, a, id_a), (season_b, b, id_b) in zip(shapes, shapes[1:]):
            if season_b - season_a < 1 or len(a) < MIN_CELLS or len(b) < MIN_CELLS:
                continue
            union = len(a | b)
            shared = len(a & b)
            rows.append({
                "race": name,
                "season_from": season_a,
                "season_to": season_b,
                "gap_years": season_b - season_a,
                "cells_from": len(a),
                "cells_to": len(b),
                "shared_cells": shared,
                "jaccard": round(shared / union, 4) if union else "",
                "stage": 1 if stage.get((id_a, season_a)) or stage.get((id_b, season_b)) else 0,
            })

    rows.sort(key=lambda r: (r["race"], r["season_from"]))
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for label, subset in (("all", rows),
                          ("one-day", [r for r in rows if not r["stage"]]),
                          ("stage", [r for r in rows if r["stage"]])):
        values = sorted(r["jaccard"] for r in subset)
        n = len(values)
        if not n:
            print(f"{label:>8}: no rows")
            continue
        median = values[n // 2] if n % 2 else (values[n // 2 - 1] + values[n // 2]) / 2
        same = sum(1 for v in values if v >= 0.8)
        new = sum(1 for v in values if v < 0.2)
        print(f"{label:>8}: n {n:>4}  median {median:.3f}  >=0.8 {same / n:5.1%}  <0.2 {new / n:5.1%}")
    print(f"{OUT.name}: {len(rows)} consecutive pairs across {len(routes)} races")


if __name__ == "__main__":
    main()
