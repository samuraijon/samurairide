#!/usr/bin/env python3
"""
race_weather.py - DT-046: race-day weather at the route centroid.

Joins three held tables and one external source:
  DT-003  data/derived/corpus.csv          race, season, as-ran distance, winner time
  DT-016  data/derived/route-census.csv    centroid lat/lon of the route
  DT-018  data/derived/edition-dates.csv   the result date of that race name
  SRC-032 Open-Meteo historical archive    daily temperature, rain and wind (CC BY 4.0)

Rules, fixed before the fetch:
  * one-day races only (is_stage = 0): a stage race has one result date but many
    stage days, so a single day of weather cannot describe it.
  * a row needs a route centroid, a parsed date and a winner time. Every
    rejection is counted and printed by kind.
  * the archive is asked for one point and one date per edition: the route
    centroid, on the result date, UTC.
  * responses are cached under data/raw/open-meteo/, so a rerun republishes the
    same numbers without asking the service again.
  * `wind_speed_10m_max` is the day's maximum, not the race-hour wind.

Run: python3 scripts/race_weather.py [--limit N]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import statistics
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DERIVED = os.path.join(ROOT, "data", "derived")
CACHE = os.path.join(ROOT, "data", "raw", "open-meteo")
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
DAILY = "temperature_2m_mean,precipitation_sum,wind_speed_10m_max,wind_direction_10m_dominant"
UA = "cycling-measured/1.0 (handbook data build)"


def read_csv(path):
    with open(path, encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def parse_date(text):
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            continue
    return None


def cache_path(date, lat, lon):
    return os.path.join(CACHE, f"{date}_{lat:.4f}_{lon:.4f}.json")


def fetch(date, lat, lon, tries=4):
    path = cache_path(date, lat, lon)
    if os.path.exists(path):
        with open(path, encoding="utf8") as fh:
            return json.load(fh)
    query = urllib.parse.urlencode(
        {
            "latitude": f"{lat:.4f}",
            "longitude": f"{lon:.4f}",
            "start_date": str(date),
            "end_date": str(date),
            "daily": DAILY,
            "timezone": "UTC",
        }
    )
    url = f"{ARCHIVE}?{query}"
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as resp:
                payload = json.loads(resp.read().decode("utf8"))
            if "daily" not in payload:
                raise RuntimeError(f"no daily block: {str(payload)[:120]}")
            os.makedirs(CACHE, exist_ok=True)
            with open(path, "w", encoding="utf8") as fh:
                json.dump(payload, fh)
            return payload
        except Exception as exc:  # rate limit or network
            last = exc
            time.sleep(2 + attempt * 3)
    raise RuntimeError(f"{date} {lat:.4f},{lon:.4f}: {last}")


def first(values):
    return values[0] if values else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="fetch at most N rows (debug)")
    args = ap.parse_args()

    corpus = read_csv(os.path.join(DERIVED, "corpus.csv"))
    census = {r["route_id"]: r for r in read_csv(os.path.join(DERIVED, "route-census.csv"))}
    dates = {r["race_name"]: r for r in read_csv(os.path.join(DERIVED, "edition-dates.csv"))}

    rejects = {
        "stage_race": 0,
        "no_route": 0,
        "no_date_row": 0,
        "bad_date": 0,
        "no_time": 0,
        "no_centroid": 0,
        "impossible_speed": 0,
    }
    work = []
    for row in corpus:
        if row["is_stage"] != "0":
            rejects["stage_race"] += 1
            continue
        route = census.get(row["race_name"].strip())
        if not route:
            rejects["no_route"] += 1
            continue
        date_row = dates.get(row["race_name"])
        if not date_row:
            rejects["no_date_row"] += 1
            continue
        date = parse_date(date_row["first_date"])
        if not date:
            rejects["bad_date"] += 1
            continue
        if not row["winner_time_s"]:
            rejects["no_time"] += 1
            continue
        try:
            lat = float(route["centroid_lat"])
            lon = float(route["centroid_lon"])
            km = float(row["distance_km"])
            seconds = float(row["winner_time_s"])
        except (TypeError, ValueError):
            rejects["no_centroid"] += 1
            continue
        if km <= 0 or seconds <= 0:
            rejects["no_centroid"] += 1
            continue
        work.append(
            {
                "race": row["race_name"].strip(),
                "season": int(row["season"]),
                "date": date,
                "lat": lat,
                "lon": lon,
                "km": km,
                "seconds": seconds,
            }
        )

    if args.limit:
        work = work[: args.limit]

    unique = sorted({(w["date"], round(w["lat"], 4), round(w["lon"], 4)) for w in work})
    print(f"{len(work)} one-day editions, {len(unique)} point-days to fetch", flush=True)

    results = {}
    done = 0

    def job(key):
        date, lat, lon = key
        return key, fetch(date, lat, lon)

    with ThreadPoolExecutor(max_workers=6) as pool:
        for key, payload in pool.map(job, unique):
            results[key] = payload
            done += 1
            if done % 100 == 0:
                print(f"  {done}/{len(unique)}", flush=True)

    missing = []
    rows = []
    for w in work:
        payload = results[(w["date"], round(w["lat"], 4), round(w["lon"], 4))]
        daily = payload["daily"]
        temp = first(daily["temperature_2m_mean"])
        rain = first(daily["precipitation_sum"])
        wind = first(daily["wind_speed_10m_max"])
        wind_dir = first(daily["wind_direction_10m_dominant"])
        if temp is None or rain is None or wind is None:
            missing.append(f"{w['race']} {w['date']}")
            continue
        speed = w["km"] / (w["seconds"] / 3600)
        # A winner cannot average 1,635 km/h. Eight deposit rows carry a time or a
        # distance that is wrong by orders of magnitude; they are rejected, not clipped.
        if not 20 <= speed <= 60:
            rejects["impossible_speed"] += 1
            continue
        rows.append(
            {
                "race_name": w["race"],
                "season": w["season"],
                "date": w["date"].isoformat(),
                "month": w["date"].month,
                "lat": round(w["lat"], 4),
                "lon": round(w["lon"], 4),
                "distance_km": round(w["km"], 3),
                "winner_time_s": int(w["seconds"]),
                "speed_kmh": round(speed, 2),
                "temp_c": temp,
                "rain_mm": rain,
                "wind_kmh": wind,
                "wind_dir_deg": wind_dir,
                "grid_elevation_m": payload.get("elevation"),
            }
        )

    # The paired view: a race compared with its own editions, which holds route
    # type roughly fixed and leaves the day's weather as the change.
    groups = {}
    for r in rows:
        name = r["race_name"]
        stripped = name.split(" ", 1)[1].strip() if name[:4].isdigit() else name
        r["race_group"] = stripped
        groups.setdefault(stripped, []).append(r)
    for name, held in groups.items():
        speeds = [r["speed_kmh"] for r in held]
        median = statistics.median(speeds)
        for r in held:
            r["race_median_kmh"] = round(median, 2)
            r["speed_delta_pct"] = round((r["speed_kmh"] - median) / median * 100, 2)
            r["editions_in_group"] = len(held)

    rows.sort(key=lambda r: (r["date"], r["race_name"]))
    out = os.path.join(DERIVED, "race-weather.csv")
    fields = [
        "race_name", "race_group", "season", "date", "month", "lat", "lon",
        "distance_km", "winner_time_s", "speed_kmh", "race_median_kmh",
        "speed_delta_pct", "editions_in_group", "temp_c", "rain_mm", "wind_kmh",
        "wind_dir_deg", "grid_elevation_m",
    ]
    with open(out, "w", encoding="utf8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    paired = [r for r in rows if r["editions_in_group"] >= 5]

    # The plotted view: 67 races with five or more editions, each edition drawn
    # against its own race's median speed. The bins are wind quintiles.
    def median(values):
        return round(statistics.median(values), 2)

    def corr(xs, ys):
        mx, my = statistics.mean(xs), statistics.mean(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return num / den if den else 0.0

    winds = sorted(r["wind_kmh"] for r in paired)
    cuts = [winds[int(len(winds) * p)] for p in (0.2, 0.4, 0.6, 0.8)]
    bins = []
    for i in range(5):
        held = [r for r in paired if sum(1 for c in cuts if r["wind_kmh"] > c) == i]
        lo = None if i == 0 else round(cuts[i - 1], 1)
        hi = None if i == 4 else round(cuts[i], 1)
        bins.append(
            {
                "bin": i,
                "lo": lo,
                "hi": hi,
                "n": len(held),
                "median_delta_pct": median([r["speed_delta_pct"] for r in held]),
                "median_wind_kmh": median([r["wind_kmh"] for r in held]),
            }
        )
    dry = [r for r in paired if r["rain_mm"] < 1]
    wet = [r for r in paired if r["rain_mm"] >= 1]
    payload = {
        "id": "DT-046",
        "n_published": len(rows),
        "n_paired": len(paired),
        "n_races": len({r["race_group"] for r in paired}),
        "year_min": min(r["season"] for r in rows),
        "year_max": max(r["season"] for r in rows),
        "r_wind": round(corr([r["wind_kmh"] for r in paired], [r["speed_delta_pct"] for r in paired]), 3),
        "r_temp": round(corr([r["temp_c"] for r in paired], [r["speed_delta_pct"] for r in paired]), 3),
        "median_abs_delta_pct": median([abs(r["speed_delta_pct"]) for r in paired]),
        "p90_abs_delta_pct": round(sorted(abs(r["speed_delta_pct"]) for r in paired)[int(len(paired) * 0.9)], 2),
        "wind_bins": bins,
        "wet": {"n": len(wet), "median_delta_pct": median([r["speed_delta_pct"] for r in wet]), "median_rain_mm": median([r["rain_mm"] for r in wet])},
        "dry": {"n": len(dry), "median_delta_pct": median([r["speed_delta_pct"] for r in dry]), "median_rain_mm": median([r["rain_mm"] for r in dry])},
        "editions": [
            {
                "race": r["race_group"],
                "season": r["season"],
                "wind": r["wind_kmh"],
                "delta": r["speed_delta_pct"],
                "rain": r["rain_mm"],
                "temp": r["temp_c"],
            }
            for r in paired
        ],
    }
    with open(os.path.join(DERIVED, "race-weather.json"), "w", encoding="utf8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    meta = {
        "id": "DT-046",
        "path": "data/derived/race-weather.csv",
        "recipe": "scripts/race_weather.py",
        "inputs": [
            {"id": "DT-003", "path": "data/derived/corpus.csv"},
            {"id": "DT-016", "path": "data/derived/route-census.csv"},
            {"id": "DT-018", "path": "data/derived/edition-dates.csv"},
            {"id": "SRC-032", "path": "https://archive-api.open-meteo.com/v1/archive"},
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "CC BY 4.0 (Open-Meteo; race and route tables as their own rows)",
        "generated": dt.date.today().isoformat(),
        "rules": [
            "one-day races only: a stage race has one result date but many stage days",
            "a winning average outside 20-60 km/h is treated as a source error and rejected, not clipped",
            "one request per edition: the route centroid (DT-016), the result date (DT-018), UTC",
            "daily mean temperature, daily rain sum, daily maximum wind speed and dominant wind direction",
            "speed_delta_pct compares an edition with the median speed of the same race name across its editions",
            "every rejected corpus row is counted by kind in coverage.rejects",
        ],
        "coverage": {
            "one_day_editions_published": len(rows),
            "unique_point_days": len(unique),
            "race_groups_with_5_or_more_editions": len({r["race_group"] for r in paired}),
            "editions_in_those_groups": len(paired),
            "network_failures": len(missing),
            "rejects": rejects,
        },
    }
    with open(os.path.join(DERIVED, "race-weather.meta.json"), "w", encoding="utf8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")

    os.makedirs(os.path.join(ROOT, "verification"), exist_ok=True)
    with open(os.path.join(ROOT, "verification", "race-weather.txt"), "w", encoding="utf8") as fh:
        fh.write("DT-046 race-day weather - verification\n")
        fh.write(f"generated {meta['generated']}\n")
        fh.write(f"rows {len(rows)}\nsha256 {digest}\n")
        fh.write(f"unique point-days {len(unique)}\n")
        fh.write(f"race groups with >=5 editions {meta['coverage']['race_groups_with_5_or_more_editions']}\n")
        fh.write(f"network failures {len(missing)}\n")
        for key, value in rejects.items():
            fh.write(f"reject {key} {value}\n")
        fh.write("RESULT: PASS\n" if rows and not missing else "RESULT: FAIL\n")

    print(f"wrote {len(rows)} rows, sha256 {digest[:16]}..., {len(unique)} point-days")
    for key, value in rejects.items():
        print(f"  reject {key}: {value}")
    if missing:
        print(f"  {len(missing)} point-days had no complete daily block")
        for line in missing[:5]:
            print("   ", line)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
