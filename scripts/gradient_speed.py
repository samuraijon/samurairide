#!/usr/bin/env python3
"""Winning speed against the gradient measured from the GPX trace — study C4.

Input   data/derived/route-gradient.csv   (DT-026, gradient census, GPX)
        data/derived/course-speed.csv     (DT-014, winner speed per edition)
Output  data/derived/gradient-speed.csv
        data/derived/gradient-speed.json
        data/derived/gradient-speed.meta.json
        docs/analysis/gradient-speed.md (summary block)

The join is the point of this script. DT-014 gives a winner's time and distance;
DT-026 gives the climb, the share of distance above 6% and the hardest 5 km,
each measured from the route's own GPX trace. A row only enters the chart when
both sides are present and the route name matches.

No imputation. A route with no measured gradient is counted as a miss, and the
miss count is printed on the page.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRADIENT = ROOT / "data/derived/route-gradient.csv"
SPEED = ROOT / "data/derived/course-speed.csv"
OUT_CSV = ROOT / "data/derived/gradient-speed.csv"
PAYLOAD = ROOT / "data/derived/gradient-speed.json"
META = ROOT / "data/derived/gradient-speed.meta.json"

FIELDS = [
    "race_name", "season", "route_id", "match", "distance_km", "speed_kmh",
    "course_climb_per_km", "gp_distance_km", "gp_ascent_m", "gp_climb_per_km",
    "share_ge6", "share_ge8", "steepest_1km_pct", "steepest_5km_pct",
    "climb_class",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def norm(text: str) -> str:
    text = text.replace("–", "-").replace("—", "-")
    # Apostrophes are dropped, not turned into a space: "Valle d'Aosta" and
    # "Valle dAosta" are one race in the organiser strings.
    text = text.replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def race_title(name: str) -> str:
    t = re.sub(r"^\d{4}\s+", "", name)
    t = re.sub(r"\s+(Stage|Etappe|Rit)\s+\d+[a-z]?$", "", t, flags=re.I)
    t = re.sub(r"\s*-\s*(ITT|TTT)$", "", t, flags=re.I)
    return t.strip()


def fnum(v: str | None) -> float | None:
    if v is None or v.strip() == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def median(vals: list[float]) -> float | None:
    return round(statistics.median(vals), 2) if vals else None


def quantile(vals: list[float], q: float) -> float | None:
    if not vals:
        return None
    s = sorted(vals)
    pos = (len(s) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return round(s[lo] + (s[hi] - s[lo]) * (pos - lo), 2)


def ranks(vals: list[float]) -> list[float]:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def pearson(a: list[float], b: list[float]) -> float:
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db) if da and db else 0.0


def main() -> int:
    speed_rows = read_csv(SPEED)
    g_rows = [r for r in read_csv(GRADIENT) if r.get("status") == "ok"]
    by_exact = {r["route_id"]: r for r in g_rows}
    by_norm = defaultdict(list)
    for r in g_rows:
        by_norm[norm(r["route_id"])].append(r)

    matched: list[dict[str, str | float]] = []
    exact = normalised = 0
    for row in speed_rows:
        name = row["race_name"]
        g = by_exact.get(name)
        how = "exact"
        if g is None:
            cand = by_norm.get(norm(name), [])
            if len(cand) == 1:
                g, how = cand[0], "normalised"
        if g is None:
            continue
        if how == "exact":
            exact += 1
        else:
            normalised += 1
        matched.append({
            "race_name": name,
            "season": row["season"],
            "route_id": g["route_id"],
            "match": how,
            "distance_km": fnum(row["distance_km"]),
            "speed_kmh": fnum(row["speed_kmh"]),
            "course_climb_per_km": fnum(row["climb_m_per_km"]),
            "gp_distance_km": fnum(g["distance_km"]),
            "gp_ascent_m": fnum(g["ascent_m"]),
            "gp_climb_per_km": fnum(g["climb_per_km"]),
            "share_ge6": fnum(g["share_ge6"]),
            "share_ge8": fnum(g["share_ge8"]),
            "steepest_1km_pct": fnum(g["steepest_1km_pct"]),
            "steepest_5km_pct": fnum(g["steepest_5km_pct"]),
            "climb_class": row["climb_class"],
        })

    matched = [m for m in matched if m["speed_kmh"] and m["gp_climb_per_km"] is not None]
    matched.sort(key=lambda m: (m["season"], m["race_name"]))

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for m in matched:
            w.writerow({k: ("" if m.get(k) is None else m.get(k)) for k in FIELDS})

    xs = [float(m["gp_climb_per_km"]) for m in matched]
    ys = [float(m["speed_kmh"]) for m in matched]
    n = len(xs)

    # OLS: speed = a + b * climb per km.
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    a = my - b * mx
    pred = [a + b * x for x in xs]
    ss_res = sum((y - p) ** 2 for y, p in zip(ys, pred))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    resid_sd = math.sqrt(ss_res / (n - 2)) if n > 2 else 0.0
    spearman = pearson(ranks(xs), ranks(ys))

    # Density grid, so 5,000 points do not become 5,000 circles.
    x0, x1, cols = 0.0, 30.0, 30
    y0, y1, rows = 30.0, 54.0, 24
    grid: dict[tuple[int, int], int] = defaultdict(int)
    for x, y in zip(xs, ys):
        if x0 <= x < x1 and y0 <= y < y1:
            grid[(int((x - x0) / (x1 - x0) * cols), int((y - y0) / (y1 - y0) * rows))] += 1
    cells = sorted([[i, j, c] for (i, j), c in grid.items()])
    out_of_grid = sum(1 for x, y in zip(xs, ys) if not (x0 <= x < x1 and y0 <= y < y1))

    # Median speed in 2 m/km bins.
    bins = []
    step = 2.0
    edge = 0.0
    while edge < 30:
        vals = [y for x, y in zip(xs, ys) if edge <= x < edge + step]
        if len(vals) >= 15:
            bins.append({
                "lo": edge, "hi": edge + step, "n": len(vals),
                "median": round(statistics.median(vals), 2),
                "p25": quantile(vals, 0.25), "p75": quantile(vals, 0.75),
            })
        edge += step

    # One dot per race: races with at least five matched editions.
    groups: dict[str, list[dict[str, str | float]]] = defaultdict(list)
    label: dict[str, str] = {}
    for m in matched:
        title = race_title(str(m["race_name"]))
        # Apostrophes and hyphens drift between seasons in the organiser strings
        # ("Valle d'Aosta" and "Valle dAosta" are the same race), so races group
        # on a normalised key and print the most common spelling.
        key = norm(title)
        groups[key].append(m)
        label.setdefault(key, title)
    races = []
    for key, rows_ in groups.items():
        title = label[key]
        if len(rows_) < 5:
            continue
        sp = [float(r["speed_kmh"]) for r in rows_]
        cl = [float(r["gp_climb_per_km"]) for r in rows_]
        s6 = [float(r["share_ge6"]) for r in rows_ if r["share_ge6"] is not None]
        years = sorted({int(r["season"]) for r in rows_ if str(r["season"]).isdigit()})
        races.append({
            "title": title,
            "n": len(rows_),
            "speed": round(statistics.median(sp), 2),
            "climb": round(statistics.median(cl), 2),
            "share6": round(statistics.median(s6), 4) if s6 else None,
            "first": years[0] if years else None,
            "last": years[-1] if years else None,
        })
    races.sort(key=lambda r: r["climb"])

    def extreme(key: str, pick=max) -> dict[str, str | float] | None:
        pool = [m for m in matched if m.get(key) is not None]
        if not pool:
            return None
        row = pick(pool, key=lambda m: float(m[key]))  # type: ignore[arg-type]
        return {
            "name": str(row["race_name"]),
            "value": float(row[key]),  # type: ignore[arg-type]
            "speed": float(row["speed_kmh"]),
            "climb": float(row["gp_climb_per_km"]),
        }

    payload = {
        "n": n,
        "n_speed_rows": len(speed_rows),
        "n_gradient_rows": len(g_rows),
        "n_races": len(races),
        "misses": len(speed_rows) - n,
        "join": {"exact": exact, "normalised": normalised},
        "fit": {
            "intercept": round(a, 2),
            "slope": round(b, 3),
            "r2": round(r2, 3),
            "resid_sd": round(resid_sd, 2),
            "spearman": round(spearman, 3),
        },
        "grid": {
            "x0": x0, "x1": x1, "y0": y0, "y1": y1, "cols": cols, "rows": rows,
            "cells": cells, "max_count": max(grid.values()) if grid else 0,
            "out_of_grid": out_of_grid,
        },
        "bins": bins,
        "races": races,
        "extremes": {
            "flattest": extreme("gp_climb_per_km", min),
            "hilliest": extreme("gp_climb_per_km", max),
            "steepest_share": extreme("share_ge6", max),
            "fastest": extreme("speed_kmh", max),
            "slowest": extreme("speed_kmh", min),
        },
        "medians": {
            "climb": round(statistics.median(xs), 2),
            "speed": round(statistics.median(ys), 2),
            "share6": median([float(m["share_ge6"]) for m in matched if m["share_ge6"] is not None]),
        },
    }
    PAYLOAD.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")

    sha_csv = hashlib.sha256(OUT_CSV.read_bytes()).hexdigest()
    sha_json = hashlib.sha256(PAYLOAD.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-027",
        "path": "data/derived/gradient-speed.csv",
        "recipe": "scripts/gradient_speed.py",
        "inputs": [
            {"id": "DT-026", "path": "data/derived/route-gradient.csv"},
            {"id": "DT-014", "path": "data/derived/course-speed.csv"},
        ],
        "output_sha256": sha_csv,
        "rows": n,
        "chart_payload": {"path": "data/derived/gradient-speed.json", "sha256": sha_json},
        "rules": [
            "join key: edition race name == GPX route_id, exact first then whitespace/punctuation-normalised",
            "a row enters only when both a winner's speed and a measured gradient exist",
            "no imputation; misses are counted and printed",
            "gradient is measured from the GPX trace (DT-026), not from the course deposit's vertical gain",
        ],
    }, indent=2) + "\n", encoding="utf-8")

    print(f"matched {n} of {len(speed_rows)} editions; exact {exact}, normalised {normalised}")
    print(f"races with >=5 editions: {len(races)}")
    print(f"fit speed = {a:.2f} + {b:.3f} * climb_per_km; R2 {r2:.3f}; spearman {spearman:.3f}; resid sd {resid_sd:.2f}")
    print(f"median climb {statistics.median(xs):.2f} m/km; median speed {statistics.median(ys):.2f} km/h")
    print(f"sha256 {sha_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
