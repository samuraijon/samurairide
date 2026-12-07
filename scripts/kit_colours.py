#!/usr/bin/env python3
"""Measure kit colours from Wikimedia Commons jersey graphics.

What this publishes: colour values (hex) and their share of the drawn area,
plus the file's licence and the date it was uploaded. What it never publishes:
the image itself.

That distinction is the whole point. A hex value and a proportion are facts
about an image, not a reproduction of it, so the measurement is publishable
even where the source graphic is not. Where the file is free (PD-shape, CC0,
CC BY), the licence is recorded and the plate can additionally be shown.

Usage:
    python3 scripts/kit_colours.py --limit 40 --out data/derived/kit-colours.csv
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
UA = "SamuraiRideDataBot/0.1 (cycling reference; contact via repository)"

QUERIES = [
    "jersey cycling filetype:drawing",
    "maillot cyclisme filetype:drawing",
    "cycling jersey champion filetype:drawing",
]

# Backgrounds and near-white paper are not kit colours.
WHITE_CUTOFF = 244
ALPHA_CUTOFF = 200
QUANT = 16  # quantise to 16 levels per channel


def api(params: dict, attempts: int = 4) -> dict:
    """Call the Commons API with backoff.

    Wikimedia answers 429 when a client bursts; the retry is not politeness,
    it is the only way to get a complete run. Pacing is per request.
    """
    params = dict(params)
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    delay = 2.0
    last: Exception | None = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as r:
                time.sleep(0.4)
                return json.load(r)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in (429, 503):
                raise
            print(f"  {exc.code}; backing off {delay:.0f}s (attempt {attempt + 1}/{attempts})", file=sys.stderr)
            time.sleep(delay)
            delay *= 2.5
        except (urllib.error.URLError, TimeoutError) as exc:
            last = exc
            time.sleep(delay)
            delay *= 2.0
    raise last if last else RuntimeError("api failed")


def search(query: str, limit: int) -> list[str]:
    out: list[str] = []
    offset = 0
    while len(out) < limit:
        try:
            data = api(
                {
                    "action": "query",
                    "list": "search",
                    "srsearch": query,
                    "srnamespace": "6",
                    "srlimit": "50",
                    "sroffset": offset,
                }
            )
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"  search failed: {exc}", file=sys.stderr)
            break
        hits = data.get("query", {}).get("search", [])
        if not hits:
            break
        out.extend(h["title"] for h in hits)
        if "continue" in data:
            offset = data["continue"]["sroffset"]
        else:
            break
    return out[:limit]


def imageinfo(titles: list[str]) -> dict[str, dict]:
    meta: dict[str, dict] = {}
    for i in range(0, len(titles), 20):
        batch = titles[i : i + 20]
        try:
            data = api(
                {
                    "action": "query",
                    "titles": "|".join(batch),
                    "prop": "imageinfo",
                    "iiprop": "url|extmetadata|size",
                    "iiurlwidth": "220",
                }
            )
        except Exception as exc:  # noqa: BLE001 - keep going, report the batch
            print(f"  imageinfo failed: {exc}", file=sys.stderr)
            continue
        for page in data.get("query", {}).get("pages", {}).values():
            ii = (page.get("imageinfo") or [{}])[0]
            if not ii:
                continue
            ext = ii.get("extmetadata", {}) or {}

            def field(name: str) -> str:
                return (ext.get(name, {}) or {}).get("value", "") or ""

            meta[page["title"]] = {
                "thumb": ii.get("thumburl") or ii.get("url"),
                "licence": field("LicenseShortName"),
                "artist": _strip_html(field("Artist")),
                "date": field("DateTimeOriginal")[:10],
                "page": "https://commons.wikimedia.org/wiki/"
                + urllib.parse.quote(page["title"].replace(" ", "_")),
            }
    return meta


def _strip_html(value: str) -> str:
    out, depth = [], 0
    for ch in value:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return " ".join("".join(out).split())[:120]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read()


def palette(data: bytes, max_colours: int = 4) -> tuple[list[tuple[str, float]], int]:
    """Return [(hex, share)] for the largest colour blocks, and the pixel count."""
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    img.thumbnail((180, 180))
    counts: Counter[tuple[int, int, int]] = Counter()
    kept = 0
    for r, g, b, a in img.getdata():
        if a < ALPHA_CUTOFF:
            continue
        if r > WHITE_CUTOFF and g > WHITE_CUTOFF and b > WHITE_CUTOFF:
            continue
        counts[(r // QUANT * QUANT, g // QUANT * QUANT, b // QUANT * QUANT)] += 1
        kept += 1
    if not kept:
        return [], 0
    return [
        (f"#{r:02X}{g:02X}{b:02X}", round(n / kept, 3))
        for (r, g, b), n in counts.most_common(max_colours)
    ], kept


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--out", default="data/derived/kit-colours.csv")
    ap.add_argument("--cache", default="data/raw/kit")
    ap.add_argument(
        "--query",
        action="append",
        default=None,
        help="override the built-in queries (repeatable), e.g. --query 'Cycling kit jersey filetype:drawing'",
    )
    args = ap.parse_args()
    queries = args.query or QUERIES

    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)

    titles: list[str] = []
    for q in queries:
        titles.extend(search(q, args.limit))
    seen: set[str] = set()
    titles = [t for t in titles if not (t in seen or seen.add(t))][: args.limit]
    print(f"candidate files: {len(titles)}")

    meta = imageinfo(titles)
    print(f"with metadata: {len(meta)}")

    rows = []
    for title, m in meta.items():
        url = m.get("thumb")
        if not url:
            continue
        try:
            slug = title.replace("File:", "").replace(" ", "_").replace("/", "-")[:90]
            path = cache / slug
            if path.exists():
                data = path.read_bytes()
            else:
                data = fetch(url)
                path.write_bytes(data)
            colours, kept = palette(data)
        except Exception as exc:  # noqa: BLE001 - one bad file must not stop the run
            print(f"  skip {title}: {exc}", file=sys.stderr)
            continue
        if not colours:
            continue
        rows.append(
            {
                "file": title,
                "licence": m["licence"],
                "artist": m["artist"],
                "graphic_date": m["date"],
                "c1": colours[0][0],
                "s1": colours[0][1],
                "c2": colours[1][0] if len(colours) > 1 else "",
                "s2": colours[1][1] if len(colours) > 1 else "",
                "c3": colours[2][0] if len(colours) > 2 else "",
                "s3": colours[2][1] if len(colours) > 2 else "",
                "px": kept,
                "source_page": m["page"],
            }
        )

    rows.sort(key=lambda r: r["file"])
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        if rows:
            w.writeheader()
            w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {out}")

    licences = Counter(r["licence"] for r in rows)
    print("licences:", dict(licences))
    for r in rows[:8]:
        print(f"  {r['file'][:52]:52} {r['c1']} {r['s1']:>5}  {r['c2']} {r['s2']:>5}  [{r['licence']}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
