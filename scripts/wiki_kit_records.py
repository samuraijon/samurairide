#!/usr/bin/env python3
"""Refresh the register rows for the Wikipedia team-season kit dataset.

Run after `scripts/wiki_kit_crawl.py --seasons` writes new measurements.  The
crawl owns the private images, the private manifest and the two derived files;
this recipe owns the register facts that must follow them:

  SRC-055  the English Wikipedia kitimage source
  DS-032   the private analysis copy (sha256 of the private manifest)
  DT-113   measurement-only image table (meta sha256, row counts, coverage)
  DT-114   palette table (meta sha256, row counts, coverage)

The private paths stay out of the public register text.  Running this recipe
without the private manifest leaves the DS-032 hash and coverage unchanged and
still refreshes the two derived table rows from their committed metadata.

Run: python3 scripts/wiki_kit_records.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "data/register.csv"
IMG = ROOT / "data/derived/wiki-kit-images.csv"
PAL = ROOT / "data/derived/wiki-kit-palettes.csv"
IMG_META = ROOT / "data/derived/wiki-kit-images.meta.json"
PAL_META = ROOT / "data/derived/wiki-kit-palettes.meta.json"
MANIFEST = ROOT / "data/private/wiki-kits/manifest.csv"
SEARCH_URL = "https://en.wikipedia.org/w/index.php?search=insource%3A%22kitimage%22&ns0=1"
CITE = (
    "Cite: Wikipedia contributors, English Wikipedia team-season articles and file pages "
    "(kitimage search), accessed 2026-12-19, https://en.wikipedia.org/."
)


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def season_span(values: list[str]) -> str:
    years = sorted({int(v) for v in values if v})
    if not years:
        return "none"
    parts: list[str] = []
    start = prev = years[0]
    for year in years[1:]:
        if year == prev + 1:
            prev = year
            continue
        parts.append(str(start) if start == prev else f"{start}-{prev}")
        start = prev = year
    parts.append(str(start) if start == prev else f"{start}-{prev}")
    return ", ".join(parts)


def main() -> int:
    rows = read_csv(IMG)
    pal = read_csv(PAL)
    photos = [r for r in rows if r.get("provenance") == "jersey-photo"]
    params = [r for r in rows if r.get("provenance") == "kit-params"]
    meta_img = json.loads(IMG_META.read_text(encoding="utf-8"))
    meta_pal = json.loads(PAL_META.read_text(encoding="utf-8"))
    manifest = read_csv(MANIFEST) if MANIFEST.exists() else []
    stored = Counter(r.get("stored", "") for r in photos)
    fair = stored.get("fair-use-analysis-only", 0)
    free = stored.get("free", 0)
    private_unknown = stored.get("private-analysis-only", 0)
    teams = len({r.get("team", "") for r in photos if r.get("team")})
    span = season_span([r.get("season", "") for r in photos])
    articles = (meta_img.get("coverage") or {}).get("articles", 0)
    saved = len(manifest) if manifest else len(photos)

    today = date.today()
    day = today.isoformat()
    due = (today + timedelta(days=365)).isoformat()

    with REG.open(encoding="utf-8", newline="") as fh:
        register = list(csv.DictReader(fh))
        fields = list(register[0].keys()) if register else []
    by_id = {r["id"]: r for r in register}

    def upsert(row: dict) -> None:
        full = {k: row.get(k, "") for k in fields}
        if row["id"] in by_id:
            by_id[row["id"]].update(full)
        else:
            register.append(full)
            by_id[row["id"]] = full

    upsert({
        "id": "SRC-055", "kind": "source",
        "name": "English Wikipedia team-season kit images (kitimage)",
        "url": SEARCH_URL,
        "licence": "CC BY-SA 4.0 article text; images free or fair-use/non-free per file (analysis only; not redistributed)",
        "class": "B", "retrieved": day, "sha256": "",
        "coverage": f"{articles} team-season articles; {saved} kitimage files saved privately; {fair} fair-use, {free} free; seasons {span}; {teams} teams",
        "notes": CITE + " Each file page states its licence and author; the article title states the season. Images, including fair-use files, are saved only in a gitignored private store for private analysis and are never committed, published or served; only derived measurements are published. Owner instruction 2026-12-19 requires this private analysis copy.",
        "refresh_grade": "R2", "last_verified": day, "next_due": due,
        "usage_basis": "academic-citation",
    })

    if manifest:
        mbytes = sum(int(r.get("bytes") or 0) for r in manifest)
        mimes = Counter(r.get("mime", "") for r in manifest)
        widths = [int(r["width"]) for r in manifest if r.get("width")]
        heights = [int(r["height"]) for r in manifest if r.get("height")]
        dims = f"{min(widths)}-{max(max(widths), max(heights))} px" if widths and heights else "dimensions recorded"
        ds_row = {
            "id": "DS-032", "kind": "retrieval",
            "name": "English Wikipedia team-season kit images, private analysis copy",
            "url": SEARCH_URL,
            "licence": f"Mixed per file: {fair} fair-use/non-free, {free} free; analysis only",
            "class": "B", "retrieved": day, "sha256": sha256(MANIFEST),
            "coverage": f"{len(manifest)} images ({mbytes:,} bytes; {mimes.get('image/jpeg', 0)} JPEG, {mimes.get('image/png', 0)} PNG; {dims}); private manifest held with the images",
            "notes": CITE + " Raw images are held in a gitignored private store, not in data/raw, by owner instruction for analysis only; they are never committed, built or served. The manifest sha256 identifies the private manifest; its local paths are not published.",
            "refresh_grade": "R2", "last_verified": day, "next_due": due,
            "usage_basis": "academic-citation",
        }
        upsert(ds_row)
    else:
        print("private manifest absent: DS-032 hash and coverage left unchanged")

    upsert({
        "id": "DT-113", "kind": "derived",
        "name": "Wikipedia team-season kit colours (measurements only)",
        "url": "data/derived/wiki-kit-images.csv",
        "licence": f"Measurements only; source article text CC BY-SA 4.0; images per file ({fair} fair-use, {free} free) not redistributed",
        "class": "B", "retrieved": day, "sha256": meta_img["output_sha256"],
        "coverage": f"{len(rows)} rows: {len(photos)} jersey-photo rows (seasons {span}) + {len(params)} Dutch kit-params rows; {teams} teams",
        "notes": f"Produced by scripts/wiki_kit_crawl.py from SRC-055 and DS-032. Measurements only (hex, area share, colour family, licence, citation); raw images stay private and are never published. The stored column marks image handling: fair-use-analysis-only ({fair}), free ({free}), private-analysis-only ({private_unknown}), or blank for the {len(params)} kit-params rows. " + CITE,
        "refresh_grade": "R3", "last_verified": day, "next_due": due,
        "usage_basis": "official-facts",
    })

    upsert({
        "id": "DT-114", "kind": "derived",
        "name": "Wikipedia team-season kit palettes",
        "url": "data/derived/wiki-kit-palettes.csv",
        "licence": f"Measurements only; source article text CC BY-SA 4.0; images per file ({fair} fair-use, {free} free) not redistributed",
        "class": "B", "retrieved": day, "sha256": meta_pal["output_sha256"],
        "coverage": f"{len(pal)} palette rows: {len(photos)} images x 8 ranked colours",
        "notes": "Produced by scripts/wiki_kit_crawl.py from SRC-055 and DS-032. Ranked colours (hex, share, saturation, lightness) measured from the private analysis copies; no image is committed or served. " + CITE,
        "refresh_grade": "R3", "last_verified": day, "next_due": due,
        "usage_basis": "official-facts",
    })

    with REG.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(register)
    print(f"register: {len(register)} rows; SRC-055, DS-032, DT-113, DT-114 refreshed")
    print(f"DT-113 {len(rows)} rows / {len(photos)} photos / {len(params)} params; DT-114 {len(pal)} palette rows")
    if manifest:
        print(f"DS-032 {len(manifest)} private images; manifest sha256 {sha256(MANIFEST)[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
