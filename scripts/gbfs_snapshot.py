#!/usr/bin/env python3
"""Take one GBFS snapshot from three official bike-share feeds.

GBFS is a live feed, not an archive: it publishes the current station list and
status. This recipe fetches the discovery document and the station-information
feed for three systems, counts the stations and sums the published capacity,
and stores the raw JSON with its sha256. The row is a snapshot on one date, not
a time series, and the page says so.

Systems (autodiscovery URLs from MobilityData's systems.csv):
  Citi Bike, New York (US)
  Velib' Metropole, Paris (FR)
  Bicing, Barcelona (ES)

Output
  data/derived/gbfs-snapshot.csv
  data/derived/gbfs-snapshot.meta.json

Run: python3 scripts/gbfs_snapshot.py
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "gbfs"
OUT = ROOT / "data" / "derived" / "gbfs-snapshot.csv"
META = ROOT / "data" / "derived" / "gbfs-snapshot.meta.json"
UA = "cycling-measured/1.0 (handbook data build)"
SYSTEMS = [
    ("lyft_nyc", "Citi Bike", "US", "https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json"),
    ("velib_paris", "Velib' Metropole", "FR",
     "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/gbfs.json"),
    ("bicing", "Bicing", "ES",
     "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def feed_url(doc: dict, name: str) -> str:
    data = doc.get("data") or {}
    feeds = (data.get("en") or {}).get("feeds") or data.get("feeds") or []
    for feed in feeds:
        if feed.get("name") == name:
            return feed["url"]
    return ""


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    retrieved = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    inputs = []
    for system_id, name, country, discovery in SYSTEMS:
        doc = get(discovery)
        (RAW / f"{system_id}-gbfs.json").write_text(json.dumps(doc), encoding="utf-8")
        station_url = feed_url(doc, "station_information")
        if not station_url:
            raise SystemExit(f"{system_id}: no station_information feed")
        stations_doc = get(station_url)
        (RAW / f"{system_id}-station_information.json").write_text(
            json.dumps(stations_doc), encoding="utf-8")
        stations = (stations_doc.get("data") or {}).get("stations") or []
        capacity = 0
        for station in stations:
            value = station.get("capacity") or station.get("vehicle_capacity") or 0
            try:
                capacity += int(value)
            except (TypeError, ValueError):
                pass
        path = RAW / f"{system_id}-station_information.json"
        rows.append({
            "system_id": system_id,
            "name": name,
            "country": country,
            "stations": len(stations),
            "capacity": capacity,
            "station_feed_url": station_url,
            "retrieved_utc": retrieved,
            "sha256": sha256(path),
            "licence": "GBFS public feed; operator terms",
            "source_id": "DS-024",
        })
        inputs.append({"id": "DS-024", "path": str(path.relative_to(ROOT)), "url": station_url})
        inputs.append({"id": "DS-024", "path": str((RAW / f'{system_id}-gbfs.json').relative_to(ROOT)),
                       "url": discovery})

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-097",
        "path": "data/derived/gbfs-snapshot.csv",
        "recipe": "scripts/gbfs_snapshot.py",
        "inputs": inputs,
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "GBFS public feeds; each operator's terms",
        "rules": [
            "one row per system, on one retrieval timestamp",
            "stations counts the station_information feed",
            "capacity sums the published capacity where the feed carries it",
            "a snapshot is not a time series; there is no open GBFS archive",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    print(f"{len(rows)} systems at {retrieved}")
    for r in rows:
        print(f"  {r['name']}: {r['stations']} stations, capacity {r['capacity']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
