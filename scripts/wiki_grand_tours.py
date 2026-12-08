#!/usr/bin/env python3
"""Giro d'Italia and Vuelta a España winners from Wikipedia edition articles.

Each edition article carries an {{Infobox cycling race report}} with the
as-ran distance and the winner's finishing time, which is exactly what was
missing for the Tour/Giro/Vuelta comparison (study A5, catalogue-status.md).

The page endpoint is used rather than api.php because api.php is 429-blocked
from this host; see docs/data/wiki-kit-crawl.md. One request per second, cached
by URL, and every row keeps its article URL.

Usage:
    python3 scripts/wiki_grand_tours.py --tour giro
    python3 scripts/wiki_grand_tours.py --tour vuelta
    python3 scripts/wiki_grand_tours.py --merge
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "wiki-grand-tours"
OUT = ROOT / "data" / "derived" / "grand-tours.csv"
UA = "CyclingMeasuredDataBot/0.1 (grand tour results research; contact via repository)"

TOURS = {
    "giro": {
        "name": "Giro d'Italia",
        "title": "{y} Giro d'Italia",
        "years": range(1909, 2026),
    },
    "vuelta": {
        "name": "Vuelta a España",
        "title": "{y} Vuelta a España",
        "years": range(1935, 2026),
    },
}

_last_request = 0.0


def fetch(title: str) -> tuple[str | None, str]:
    global _last_request
    url = (
        "https://en.wikipedia.org/w/index.php?title="
        + urllib.parse.quote(title.replace(" ", "_"), safe="")
        + "&action=raw"
    )
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE / f"{key}.txt"
    if path.exists():
        body = path.read_text(encoding="utf-8", errors="replace")
        return (None if not body or body.lstrip().startswith("<!DOCTYPE") else body), url
    wait = 0.7 - (time.time() - _last_request)
    if wait > 0:
        time.sleep(wait)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read().decode("utf-8", "replace")
        _last_request = time.time()
    except urllib.error.HTTPError as exc:
        _last_request = time.time()
        if exc.code == 404:
            body = ""
        elif exc.code in (429, 503):
            time.sleep(8)
            return fetch(title)
        else:
            raise
    except (urllib.error.URLError, TimeoutError):
        _last_request = time.time()
        time.sleep(4)
        return fetch(title)
    if body.lstrip().startswith("<!DOCTYPE"):
        body = ""
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return (body or None), url


def split_args(body: str) -> list[str]:
    parts, depth, buf = [], 0, ""
    for ch in body:
        if ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append(buf)
            buf = ""
        else:
            buf += ch
    parts.append(buf)
    return parts


def infobox(wikitext: str) -> dict[str, str]:
    match = re.search(r"\{\{\s*Infobox cycling race report\s*\|", wikitext, re.I)
    if not match:
        return {}
    depth, i = 1, match.end()
    while i < len(wikitext) and depth:
        if wikitext.startswith("{{", i):
            depth += 1
            i += 2
        elif wikitext.startswith("}}", i):
            depth -= 1
            i += 2
        else:
            i += 1
    fields: dict[str, str] = {}
    for arg in split_args(wikitext[match.end(): i - 2]):
        if "=" not in arg:
            continue
        key, value = arg.split("=", 1)
        fields[key.strip().lower()] = value.strip()
    return fields


def clean(text: str) -> str:
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*/>", "", text)
    text = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\{\{\s*UCI team code\s*\|([^}|]+)(?:\|[^}]*)?\}\}", r"\1", text, flags=re.I)
    text = re.sub(r"\{\{convert\|([^|}]+)\|[^}]*\}\}", r"\1", text, flags=re.I)
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = text.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", text).strip(" |")


def km(value: str) -> float | None:
    text = clean(value).replace(",", "")
    match = re.search(r"(\d+(?:\.\d+)?)", text)
    return float(match.group(1)) if match else None


def hours(value: str) -> float | None:
    text = clean(value).replace("’", "'").replace('"', '"')
    match = re.search(r"(\d+)\s*h\s*(?:(\d+)\s*'\s*)?(?:(\d+)\s*\")?", text, re.I)
    if not match:
        return None
    h = int(match.group(1))
    m = int(match.group(2) or 0)
    s = int(match.group(3) or 0)
    if h == 0:
        return None
    return h + m / 60 + s / 3600


def gc_time(body: str) -> str | None:
    """Some recent infoboxes leave |time= blank; the GC table still carries it."""
    match = re.search(r"^==+\s*(?:final )?general classification\s*==+", body, re.I | re.M)
    if not match:
        return None
    found = re.search(r"\d+\s*h\s*\d+\s*'\s*\d+\s*\"", body[match.end(): match.end() + 12000])
    return found.group(0) if found else None


def parse(tour_key: str, year: int) -> dict[str, object] | None:
    meta = TOURS[tour_key]
    title = meta["title"].format(y=year)
    body, url = fetch(title)
    if not body:
        return None
    fields = infobox(body)
    if not fields:
        return None
    distance = km(fields.get("distance", ""))
    time_raw = fields.get("time", "")
    note = ""
    time_h = hours(time_raw)
    if not time_h:
        fallback = gc_time(body)
        if fallback:
            time_raw = fallback
            time_h = hours(fallback)
            note = "time taken from the general classification table; infobox time was blank"
    winner = clean(fields.get("first", ""))
    if not winner or not distance or not time_h:
        return None
    if year == 1912 and meta["name"] == "Giro d'Italia":
        # The 1912 Giro was decided by team classification; `first` holds the team,
        # so the row must say that rather than passing a team off as a rider.
        note = "team classification: no individual winner; winner field holds the team"
    return {
        "tour": meta["name"],
        "year": year,
        "winner": winner,
        "nationality": clean(fields.get("first_nat", "")).upper(),
        "team": clean(fields.get("first_team", "")),
        "distance_km": round(distance, 1),
        "time_h": round(time_h, 4),
        "time_raw": clean(time_raw),
        "speed_kmh": round(distance / time_h, 3),
        "article_url": url,
        "parse_note": note,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tour", choices=sorted(TOURS))
    ap.add_argument("--merge", action="store_true")
    args = ap.parse_args()
    if not args.tour and not args.merge:
        ap.error("pass --tour or --merge")

    existing: dict[tuple[str, int], dict[str, object]] = {}
    if OUT.exists():
        with OUT.open() as fh:
            for row in csv.DictReader(fh):
                existing[(str(row["tour"]), int(row["year"]))] = row

    if args.tour:
        rows, missing = [], []
        for year in TOURS[args.tour]["years"]:
            row = parse(args.tour, year)
            if row:
                rows.append(row)
            else:
                missing.append(year)
        for row in rows:
            existing[(str(row["tour"]), int(row["year"]))] = row
        print(f"{TOURS[args.tour]['name']}: {len(rows)} editions parsed, {len(missing)} missing")
        if missing:
            print("missing years:", " ".join(map(str, missing)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    all_rows = [existing[k] for k in sorted(existing, key=lambda k: (k[0], k[1]))]
    with OUT.open("w", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "tour", "year", "winner", "nationality", "team", "distance_km",
                "time_h", "time_raw", "speed_kmh", "article_url", "parse_note",
            ],
        )
        writer.writeheader()
        writer.writerows(all_rows)
    print(f"wrote {len(all_rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
