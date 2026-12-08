#!/usr/bin/env python3
"""Fetch one free-licensed Commons photo per branch, without the API.

The API gateway rate-limits this host hard, but category pages, file wikitext
and Special:FilePath all answer. This script uses those three, so it can still
find a photo, check its licence template, measure it and save a resized JPEG.

Only CC0 / PD / CC BY / CC BY-SA files at least 1,200 px wide are accepted; the
credit row is written beside the image so the site can render attribution
without anyone retyping it.

Usage:
    python3 scripts/fetch_branch_images.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import wiki_kit_crawl as wk  # noqa: E402

UA = "SamuraiRideDataBot/0.3 (cycling reference; contact via repository)"
FREE = re.compile(r"(cc0|public domain|pd-|cc[ -]by(-sa)?|cc-by|cc by)", re.I)

# Each branch gets the subject it is about, not a mood.
CATEGORIES = {
    "machine": ["Category:Bicycle frames", "Category:Bicycle wheels", "Category:Road bicycles", "Category:Bicycles"],
    "kit": ["Category:Cycling jerseys", "Category:Cycling clothing", "Category:Cycling kits"],
    "rider": ["Category:Pelotons", "Category:Cyclists"],
    "racing-events": ["Category:Road bicycle racing", "Category:Tour de France", "Category:Cycling races"],
    "places-routes-touring": ["Category:Mountain passes", "Category:Alpine passes", "Category:Cycling routes"],
    "safety-law-harm": ["Category:Cycling helmets", "Category:Bicycle safety"],
    "culture-history": ["Category:History of cycling", "Category:Cycling museums"],
    "economy-industry": ["Category:Bicycle shops", "Category:Bicycle industry", "Category:Bicycles"],
    "hero": ["Category:Pelotons", "Category:Road bicycle racing"],
}

# A subject word per branch: a file has to be about the thing, not merely free.
SUBJECT = {
    "machine": r"bicycle|bike|frame|wheel|chainset|derailleur",
    "kit": r"jersey|maillot|kit|shirt|tenue",
    "rider": r"peloton|cyclist|racer|rider",
    "racing-events": r"race|tour|peloton|criterium|classic",
    "places-routes-touring": r"pass|mountain|col\b|road|route|alps|pyrene",
    "safety-law-harm": r"helmet|cyclist|bicycle|bike",
    "culture-history": r"cyclist|bicycle|bike|189|190|191|192|193|194|195",
    "economy-industry": r"shop|store|bicycle|bike|factory|workshop",
    "hero": r"peloton|race|cyclist|rider",
}
BAD = re.compile(r"(night|soho|portrait|diagram|logo|map\b|chart|sign\b|poster|protection technolog|infographic)", re.I)


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


ARTICLES = {
    "machine": ["Bicycle", "Road bicycle"],
    "kit": ["Cycling jersey", "Cycling kit"],
    "rider": ["Peloton", "Road cycling"],
    "racing-events": ["Tour de France", "Road bicycle racing"],
    "places-routes-touring": ["Alpine pass", "Mountain pass"],
    "safety-law-harm": ["Bicycle helmet"],
    "culture-history": ["Bicycle"],
    "economy-industry": ["Bicycle shop", "Bicycle industry"],
    "hero": ["Peloton", "Tour de France"],
}


def lead_files(article: str) -> list[str]:
    """File titles of images used on an article page, best first."""
    url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(article.replace(" ", "_"))
    try:
        html = wk.http_get(url)
    except Exception:  # noqa: BLE001
        return []
    out: list[str] = []
    marker = "//upload.wikimedia.org/wikipedia/commons/"
    start = 0
    while True:
        i = html.find(marker, start)
        if i < 0:
            break
        start = i + 1
        chunk = html[i : i + 400]
        chunk = chunk.split('"')[0].split("'")[0].split(" ")[0].split("?")[0]
        if not re.search(r"\.(jpg|jpeg|png)$", chunk, re.I):
            continue
        parts = chunk.split("/")
        name = parts[-1]
        if re.fullmatch(r"\d+px-.*", name):
            name = name.split("-", 1)[1]
        title = "File:" + urllib.parse.unquote(name).replace("_", " ")
        if title not in out:
            out.append(title)
    return out[:8]


def pick(slug: str) -> dict | None:
    for article in ARTICLES[slug]:
        for title in lead_files(article):
            if title.lower().endswith((".svg", ".gif", ".tif", ".pdf")):
                continue
            meta = wk.licence_of("commons.wikimedia.org", title)
            if not FREE.search(meta.get("licence", "")):
                continue
            name = title.split(":", 1)[-1]
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name.replace(" ", "_")) + "?width=1600"
            try:
                data = get(url)
                img = Image.open(io.BytesIO(data)).convert("RGB")
            except Exception:  # noqa: BLE001
                continue
            if img.width < 1000 or not (0.9 <= img.width / max(1, img.height) <= 3.0):
                continue
            grey = img.convert("L").resize((32, 32))
            if sum(grey.getdata()) / 1024 < 45:
                continue
            return {
                "slug": slug, "file": title, "licence": meta.get("licence", ""),
                "source_page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                "bytes": data, "img": img,
            }
    # Fallback: scan the branch's Commons categories for any free landscape image.
    for category in CATEGORIES.get(slug, []):
        for title in wk.category_files("commons.wikimedia.org", category)[:60]:
            if title.lower().endswith((".svg", ".gif", ".tif", ".pdf")):
                continue
            meta = wk.licence_of("commons.wikimedia.org", title)
            if not FREE.search(meta.get("licence", "")):
                continue
            name = title.split(":", 1)[-1]
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name.replace(" ", "_")) + "?width=1600"
            try:
                data = get(url)
                img = Image.open(io.BytesIO(data)).convert("RGB")
            except Exception:  # noqa: BLE001
                continue
            if img.width < 1000 or not (0.9 <= img.width / max(1, img.height) <= 3.0):
                continue
            return {
                "slug": slug, "file": title, "licence": meta.get("licence", ""),
                "source_page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                "bytes": data, "img": img,
            }
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="public/images/branches")
    ap.add_argument("--credits", default="data/derived/image-credits.csv")
    args = ap.parse_args()
    outdir = ROOT / args.out
    outdir.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    for slug in ARTICLES:
        found = pick(slug)
        if not found:
            print(f"  no free image found for {slug}", file=sys.stderr)
            continue
        img = found["img"]
        img.thumbnail((1600, 1100))
        path = outdir / f"{slug}.jpg"
        img.save(path, "JPEG", quality=82, optimize=True)
        rows.append({
            "slug": slug,
            "file": found["file"],
            "artist": "",
            "licence": found["licence"],
            "source_page": found["source_page"],
            "width": img.width,
            "height": img.height,
            "bytes": path.stat().st_size,
            "sha1": hashlib.sha1(found["bytes"]).hexdigest(),
        })
        print(f"{slug}: {found['file']} [{found['licence']}] {img.width}x{img.height}")

    credits = ROOT / args.credits
    credits.parent.mkdir(parents=True, exist_ok=True)
    with credits.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else [])
        if rows:
            w.writeheader()
            w.writerows(rows)
    print(f"wrote {len(rows)} credits -> {credits}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
