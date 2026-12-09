#!/usr/bin/env python3
"""Turn data/derived/sportive-events.csv into the field-size payload CH-022 draws.

Only events with a numeric participant figure are plotted. The basis of each figure is classified
by hand from the source text, because a start list, a finisher count and a press estimate are not
the same measurement.
"""
import csv
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data/derived/sportive-events.csv")
OUT = os.path.join(ROOT, "data/derived/sportive-field.json")

# official = the organiser or its timing partner states it; secondary = a re-index or a press report
BASIS = {
    "Ötztaler Radmarathon": ("official", "started", 4284),
    "Maratona dles Dolomites-Enel": ("official", "participants", None),
    "L'Etape du Tour de France": ("secondary", "timed finishers", 17439),
    "La Marmotte Granfondo Alpes": ("secondary", "classified finishers", 6960),
    "Mallorca 312 OK Mobility": ("official", "participants", None),
    "Ibercaja Quebrantahuesos by TotalEnergies": ("official", "participants", None),
    "La Stelvio Santini": ("secondary", "participants", None),
    "Amstel Gold Race Toerversie": ("official", "participants", None),
    "Cape Town Cycle Tour": ("official", "participants", None),
}


def num(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d+", s):
        return int(s)
    return None


rows = list(csv.DictReader(open(SRC)))
out = []
for r in rows:
    n = num(r["finishers"])
    if not n:
        continue
    basis, kind, entered = BASIS.get(r["event"], ("unknown", "participants", None))
    out.append({
        "event": r["event"],
        "country": r["country"],
        "year": r["year"],
        "km": num(r["distance_km"]),
        "n": n,
        "basis": basis,
        "kind": kind,
        "entered": entered,
        "source": r["finishers_source"],
        "url": r["official_url"],
        "gpx": r["gpx_available"],
        "gpx_terms": r["gpx_terms"],
    })
out.sort(key=lambda d: d["n"])
payload = {
    "retrieved": "2026-12-09",
    "licence": "facts, cited per event",
    "events_in_layer": len(rows),
    "plotted": len(out),
    "official": sum(1 for d in out if d["basis"] == "official"),
    "secondary": sum(1 for d in out if d["basis"] == "secondary"),
    "with_gpx": sum(1 for d in out if d["gpx"] == "yes"),
    "events": out,
}
open(OUT, "w").write(json.dumps(payload, indent=2) + "\n")
CSV = os.path.join(ROOT, "data/derived/sportive-field.csv")
with open(CSV, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\r\n")
    w.writerow(["event", "country", "year", "km", "n", "basis", "kind", "entered"])
    for d in out:
        w.writerow([d["event"], d["country"], d["year"], d["km"] or "", d["n"], d["basis"], d["kind"], d["entered"] or ""])
sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
meta = {
    "id": "DT-030",
    "name": "Sportive and gran fondo field sizes",
    "source_id": "SRC-019",
    "licence": "facts; no reuse licence claimed over the compilation",
    "retrieved": "2026-12-09",
    "rows": len(out),
    "sha256": sha,
    "script": "scripts/sportive_field.py",
    "note": "Built from data/derived/sportive-events.csv. Basis per event is stated in the payload: "
            "official figures come from the organiser or its timing partner, secondary figures from a "
            "re-index or press report. Counts mix participants, finishers and timed finishers.",
}
open(os.path.join(ROOT, "data/derived/sportive-field.meta.json"), "w").write(json.dumps(meta, indent=2) + "\n")
print(f"{len(out)} of {len(rows)} events plotted; {payload['official']} official, {payload['secondary']} secondary; {payload['with_gpx']} with a GPX")
print("range", out[0]["n"], "-", out[-1]["n"])
