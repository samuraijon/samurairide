#!/usr/bin/env python3
"""Refresh register rows for the Wikipedia team-kit image datasets.

Run after `scripts/wiki_kit_crawl.py --seasons --teams --fresh` writes new
measurements.  The crawl owns the gitignored private images and manifest plus
the derived tables; this recipe owns the public register facts that follow:

  SRC-055  English Wikipedia team-season kitimage source
  SRC-056  multilingual Wikipedia team-article kit and page image source
  SRC-057  multilingual Wikipedia team-page source (names, rosters, results links)
  DS-032   private analysis copies (sha256 of the private manifest)
  DT-113   measurement-only image table (hash, row counts, coverage, image_kind)
  DT-114   palette table (hash, row counts, coverage)
  DT-115   crawl log of stored, failed and skipped candidates
  DT-116   multilingual team-page inventory (names, roster and results link counts)

The private paths stay out of the public register text, and image hashes are
not published: they remain in the private manifest only.  Running this recipe
without the private manifest leaves DS-032 unchanged and still refreshes the
derived table rows from their committed metadata.

Run: python3 scripts/wiki_kit_records.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "data/register.csv"
IMG = ROOT / "data/derived/wiki-kit-images.csv"
PAL = ROOT / "data/derived/wiki-kit-palettes.csv"
LOG = ROOT / "data/derived/wiki-kit-crawl-log.csv"
IMG_META = ROOT / "data/derived/wiki-kit-images.meta.json"
PAL_META = ROOT / "data/derived/wiki-kit-palettes.meta.json"
LOG_META = ROOT / "data/derived/wiki-kit-crawl-log.meta.json"
PAGES = ROOT / "data/derived/wiki-team-pages.csv"
PAGES_META = ROOT / "data/derived/wiki-team-pages.meta.json"
MANIFEST = ROOT / "data" / "private" / "wiki-kits" / "manifest.csv"
SEASON_URL = "https://en.wikipedia.org/w/index.php?search=insource%3A%22kitimage%22&ns0=1"
WIKI_NAMES = {
    "en": "English", "nl": "Dutch", "fr": "French", "de": "German", "it": "Italian",
    "es": "Spanish", "pt": "Portuguese", "no": "Norwegian", "sv": "Swedish",
    "ru": "Russian", "eu": "Basque", "ca": "Catalan",
}
SEASON_TITLE = re.compile(r"^\d{4}\s+.+\sseason$", re.I)


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha1(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def season_span(values: list[str]) -> str:
    years = sorted({int(v) for v in values if v and v.isdigit()})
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


def licence_split(rows: list[dict]) -> Counter:
    return Counter(r.get("stored", "") for r in rows)


def split_phrase(counts: Counter, total: int | None = None) -> str:
    fair = counts.get("fair-use-analysis-only", 0)
    free = counts.get("free", 0)
    unknown = counts.get("private-analysis-only", 0)
    parts = [f"{fair} fair-use", f"{free} free"]
    if unknown:
        parts.append(f"{unknown} licence unread")
    return ", ".join(parts)


def verify_meta(path: Path, meta: dict, meta_name: str) -> None:
    if sha256(path) != meta.get("output_sha256"):
        raise SystemExit(f"{meta_name}: output hash mismatch with meta")
    actual_rows = len(read_csv(path))
    if actual_rows != meta.get("rows"):
        raise SystemExit(f"{meta_name}: row count {actual_rows} != meta {meta.get('rows')}")


def main() -> int:
    rows = read_csv(IMG)
    pal = read_csv(PAL)
    log = read_csv(LOG)
    pages = read_csv(PAGES) if PAGES.exists() else []
    meta_img = json.loads(IMG_META.read_text(encoding="utf-8"))
    meta_pal = json.loads(PAL_META.read_text(encoding="utf-8"))
    meta_log = json.loads(LOG_META.read_text(encoding="utf-8"))
    meta_pages = json.loads(PAGES_META.read_text(encoding="utf-8")) if PAGES_META.exists() else {}
    verify_meta(IMG, meta_img, "DT-113")
    verify_meta(PAL, meta_pal, "DT-114")
    verify_meta(LOG, meta_log, "DT-115")
    if pages:
        verify_meta(PAGES, meta_pages, "DT-116")
    wikis = meta_img.get("coverage", {}).get("wikis") or ["en", "nl"]
    cite = (
        "Cite: Wikipedia contributors, "
        + ", ".join(WIKI_NAMES.get(w, w) for w in wikis)
        + " Wikipedia team and team-season articles and file pages (kitimage, kit_image, localized infobox fields), "
        + "accessed " + date.today().isoformat() + ", https://" + ".wikipedia.org/, https://".join(wikis)
        + ".wikipedia.org/."
    )

    photos = [r for r in rows if r.get("provenance") in ("jersey-photo", "page-photo")]
    params = [r for r in rows if r.get("provenance") == "kit-params"]
    season_photos = [r for r in photos if SEASON_TITLE.match(r.get("page", ""))]
    team_photos = [r for r in photos if not SEASON_TITLE.match(r.get("page", ""))]
    kinds = Counter(r.get("image_kind", "") for r in rows)
    stored = licence_split(photos)
    fair = stored.get("fair-use-analysis-only", 0)
    free = stored.get("free", 0)
    unknown = stored.get("private-analysis-only", 0)
    teams = len({r.get("team", "") for r in photos if r.get("team")})
    span = season_span([r.get("season", "") for r in season_photos])
    cov = meta_img.get("coverage") or {}
    season_articles = cov.get("team_season_articles", 0)
    team_by_wiki = cov.get("team_articles_by_wiki") or {}
    en_team_articles = team_by_wiki.get("en", cov.get("en_team_articles", 0))
    nl_team_articles = team_by_wiki.get("nl", cov.get("nl_team_articles", 0))
    log_decisions = Counter(r.get("decision", "") for r in log)
    failed = log_decisions.get("failed", 0)
    skipped = log_decisions.get("skipped", 0)
    stored_log = log_decisions.get("stored", 0)

    manifest = read_csv(MANIFEST) if MANIFEST.exists() else []
    if manifest:
        bad: list[str] = []
        for r in manifest:
            local = r.get("local_path", "")
            if not local or not r.get("sha1"):
                bad.append(r.get("file", "(no file)"))
                continue
            path = ROOT / local
            if not path.exists():
                bad.append(f"{r.get('file', '')}: missing stored file")
            elif sha1(path) != r["sha1"]:
                bad.append(f"{r.get('file', '')}: sha1 mismatch")
        if bad:
            raise SystemExit("manifest audit failed: " + "; ".join(bad[:5]))
        # Publish no image hash, hash stem or private path in the public tables.
        public_files = [IMG, PAL, LOG] + ([PAGES] if PAGES.exists() else [])
        public_text = "\n".join(p.read_text(encoding="utf-8") for p in public_files)
        for r in manifest:
            digest = r.get("sha1", "")
            if digest and (digest in public_text or digest[:16] in public_text):
                raise SystemExit(f"private image hash published for {r.get('file', '')}")
        if "/".join(("data", "private", "wiki-kits")) in public_text:
            raise SystemExit("private store path published in a derived table")

    manifest_season = [r for r in manifest if r.get("scope") == "team-season"]
    manifest_team = [r for r in manifest if r.get("scope") == "team"]
    distinct_files = len({r.get("sha1", "") for r in manifest if r.get("sha1")})
    manifest_other = [r for r in manifest if r.get("scope") not in ("team-season", "team")]
    m_season_stored = licence_split(manifest_season)
    m_team_stored = licence_split(manifest_team)
    m_all_stored = licence_split(manifest)
    season_failed = sum(1 for r in log if r.get("scope") == "team-season" and r.get("decision") == "failed")
    team_failed = sum(1 for r in log if r.get("scope") == "team" and r.get("decision") == "failed")
    team_skipped = sum(1 for r in log if r.get("scope") == "team" and r.get("decision") == "skipped")
    team_photos_by_wiki = Counter(r.get("wiki", "") for r in team_photos)
    season_teams = len({r.get("team", "") for r in season_photos if r.get("team")})
    images_in_pal = len({r.get("file", "") for r in pal if r.get("file")})
    team_photo_split = ", ".join(
        f"{team_photos_by_wiki.get(w, 0)} {w}" for w in wikis if team_photos_by_wiki.get(w, 0)
    ) or "0"
    wiki_list = ", ".join(WIKI_NAMES.get(w, w) for w in wikis)
    max_rank = max((int(r["rank"]) for r in pal if r.get("rank", "").isdigit()), default=0)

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

    team_url = next(
        (item.get("path", "") for item in meta_img.get("inputs", []) if item.get("id") == "SRC-057"),
        next(
            (item.get("path", "") for item in meta_img.get("inputs", []) if item.get("id") == "SRC-056"),
            "https://en.wikipedia.org/",
        ),
    )
    saved_season = len(manifest_season) if manifest else len(season_photos)
    saved_team = len(manifest_team) if manifest else len(team_photos)

    upsert({
        "id": "SRC-055", "kind": "source",
        "name": "English Wikipedia team-season kit images (kitimage + page photos)",
        "url": SEASON_URL,
        "licence": "CC BY-SA 4.0 article text; images free or fair-use/non-free per file (analysis only; not redistributed)",
        "class": "B", "retrieved": day, "sha256": "",
        "coverage": (
            f"{season_articles} team-season articles; {saved_season} image rows saved privately "
            f"(kit images, localized photos and lead photos; {split_phrase(m_season_stored)}); "
            f"{season_failed} recorded failure(s); seasons {span}; {season_teams} teams"
        ),
        "notes": cite + (
            " Each file page states its licence and author; the article title states the season. "
            "Images, including photographs and fair-use files, are saved only in a gitignored private store for "
            "private analysis and are never committed, published or served; only derived "
            "measurements are published. Owner instructions 2026-12-19/20 require this private analysis copy."
        ),
        "refresh_grade": "R2", "last_verified": day, "next_due": due,
        "usage_basis": "academic-citation",
    })

    upsert({
        "id": "SRC-056", "kind": "source",
        "name": "Multilingual Wikipedia team-article kit and page images",
        "url": team_url,
        "licence": "CC BY-SA 4.0 article text; images free, fair-use/non-free or unread per file (analysis only; not redistributed)",
        "class": "B", "retrieved": day, "sha256": "",
        "coverage": (
            f"{len(pages)} team pages across {len(wikis)} wikis ({wiki_list}); {saved_team} team-article "
            f"image rows saved privately ({team_photo_split}; {split_phrase(m_team_stored)}); "
            f"{team_failed} recorded failure(s), {team_skipped} skipped; "
            f"{len(params)} kit-parameter rows use template colours"
        ),
        "notes": cite + (
            " English team articles come from a non-empty `kit_image` search; Dutch, French, German, "
            "Italian, Spanish, Portuguese, Norwegian, Swedish, Russian, Basque and Catalan team articles "
            "come from local team category trees. Localized infobox photos and lead page images are "
            "included as well as kit images; photos are allowed for private analysis. Images, including "
            "fair-use and other non-free files, stay only in the gitignored private store; every "
            "candidate decision (stored, failed or skipped) is recorded in DT-115."
        ),
        "refresh_grade": "R2", "last_verified": day, "next_due": due,
        "usage_basis": "academic-citation",
    })

    if manifest:
        mbytes = sum(int(r.get("bytes") or 0) for r in manifest)
        mimes = Counter(r.get("mime", "") for r in manifest)
        widths = [int(r["width"]) for r in manifest if r.get("width", "").isdigit()]
        heights = [int(r["height"]) for r in manifest if r.get("height", "").isdigit()]
        dims = (
            f"{min(widths + heights)}-{max(widths + heights)} px"
            if widths and heights else "dimensions recorded"
        )
        gif = mimes.get("image/gif", 0)
        gif_text = f", {gif} GIF" if gif else ""
        extra = f"; {len(manifest_other)} other scope" if manifest_other else ""
        upsert({
            "id": "DS-032", "kind": "retrieval",
            "name": "Multilingual Wikipedia kit and team images, private analysis copies",
            "url": SEASON_URL,
            "licence": (
                f"Mixed per file: {m_all_stored.get('fair-use-analysis-only', 0)} fair-use/non-free, "
                f"{m_all_stored.get('free', 0)} free"
                + (f", {m_all_stored.get('private-analysis-only', 0)} licence unread" if m_all_stored.get('private-analysis-only', 0) else "")
                + "; analysis only"
            ),
            "class": "B", "retrieved": day, "sha256": sha256(MANIFEST),
            "coverage": (
                f"{len(manifest)} manifest rows / {distinct_files} distinct files ({mbytes:,} bytes; "
                f"{mimes.get('image/jpeg', 0)} JPEG, {mimes.get('image/png', 0)} PNG{gif_text}; {dims}); {len(manifest_season)} season + "
                f"{len(manifest_team)} team-article files{extra}; {failed} recorded failure(s) not stored; "
                "private manifest held with the images"
            ),
            "notes": cite + (
                " Images include kit graphics and team/race photographs from localized infobox fields and "
                "lead page images. Raw images are held in a gitignored private store, not in data/raw, by owner "
                "instructions for analysis only; they are never committed, built or served. The "
                "manifest sha256 identifies the private manifest; its local paths and image hashes are not published."
            ),
            "refresh_grade": "R2", "last_verified": day, "next_due": due,
            "usage_basis": "academic-citation",
        })
    else:
        print("private manifest absent: DS-032 hash and coverage left unchanged")

    kind_note = ", ".join(
        f"{k} {kinds.get(k, 0)}"
        for k in ("flat_jersey_drawing", "photograph", "colour_swatch", "other", "kit_params")
    )
    upsert({
        "id": "DT-113", "kind": "derived",
        "name": "Wikipedia team kit colours and page-image measurements",
        "url": "data/derived/wiki-kit-images.csv",
        "licence": (
            f"Measurements only; source article text CC BY-SA 4.0; images per file "
            f"({fair} fair-use, {free} free) not redistributed"
        ),
        "class": "B", "retrieved": day, "sha256": meta_img["output_sha256"],
        "coverage": (
            f"{len(rows)} rows: {len(season_photos)} team-season image rows + {len(team_photos)} "
            f"team-article image rows + {len(params)} kit-parameter rows; {teams} teams; seasons {span}"
        ),
        "notes": (
            "Produced by scripts/wiki_kit_crawl.py from SRC-055, SRC-056 and DS-032. Measurements only "
            "(hex, area share, colour family, image_kind, licence, citation); raw images stay private "
            "and no image hash is published. jersey-photo marks explicit kit image fields and page-photo "
            "marks localized infobox photos or lead page images. image_kind: " + (kind_note or "none") + " (rule in "
            "docs/data/wiki-kit-crawl.md). stored: fair-use-analysis-only "
            f"({fair}), free ({free}), private-analysis-only ({unknown}), or blank for the "
            f"{len(params)} kit-parameter rows. " + cite
        ),
        "refresh_grade": "R3", "last_verified": day, "next_due": due,
        "usage_basis": "official-facts",
    })

    upsert({
        "id": "DT-114", "kind": "derived",
        "name": "Wikipedia team kit palettes",
        "url": "data/derived/wiki-kit-palettes.csv",
        "licence": (
            f"Measurements only; source article text CC BY-SA 4.0; images per file "
            f"({fair} fair-use, {free} free) not redistributed"
        ),
        "class": "B", "retrieved": day, "sha256": meta_pal["output_sha256"],
        "coverage": (
            f"{len(pal)} palette rows: {images_in_pal} images x "
            + (f"{max_rank} ranked colours" if max_rank and len(pal) == images_in_pal * max_rank else f"up to {max_rank or 8} ranked colours")
        ),
        "notes": (
            "Produced by scripts/wiki_kit_crawl.py from SRC-055, SRC-056 and DS-032. Ranked colours "
            "(hex, share, saturation, lightness, image_kind) measured from the private analysis copies; "
            "no image is committed or served and no image hash is published. " + cite
        ),
        "refresh_grade": "R3", "last_verified": day, "next_due": due,
        "usage_basis": "official-facts",
    })

    upsert({
        "id": "DT-115", "kind": "derived",
        "name": "Wikipedia kit image crawl log",
        "url": "data/derived/wiki-kit-crawl-log.csv",
        "licence": "Crawl decisions only; source article text CC BY-SA 4.0",
        "class": "B", "retrieved": day, "sha256": meta_log["output_sha256"],
        "coverage": (
            f"{len(log)} candidate decisions: {stored_log} stored, {failed} failed, {skipped} skipped; "
            f"{meta_log.get('coverage', {}).get('unresolved_errors', 0)} unresolved errors"
        ),
        "notes": (
            "Produced by scripts/wiki_kit_crawl.py from SRC-055, SRC-056 and SRC-057. One row per image "
            "candidate (kit image, localized infobox photo or lead page image) or article fetch failure; "
            "failed and skipped rows carry a reason, so a missing or unparseable file is never silently "
            "skipped; unresolved_errors counts articles that failed to fetch plus failed or skipped rows "
            "without a reason. Public file titles and page URLs only; no image bytes, image hashes or "
            "local paths. " + cite
        ),
        "refresh_grade": "R3", "last_verified": day, "next_due": due,
        "usage_basis": "official-facts",
    })

    pages_by_wiki = Counter(r.get("wiki", "") for r in pages)
    roster_pages = sum(1 for r in pages if r.get("roster_section") == "yes")
    results_pages = sum(1 for r in pages if r.get("results_section") == "yes")
    roster_links_total = sum(int(r.get("roster_links") or 0) for r in pages)
    results_links_total = sum(int(r.get("results_links") or 0) for r in pages)
    kit_pages = sum(1 for r in pages if r.get("has_kit_image") == "yes")
    photo_pages = sum(1 for r in pages if r.get("has_photo") == "yes")
    param_pages = sum(1 for r in pages if r.get("has_kit_params") == "yes")
    upsert({
        "id": "SRC-057", "kind": "source",
        "name": "Multilingual Wikipedia cycling team pages (names, images, rosters, results)",
        "url": team_url,
        "licence": "CC BY-SA 4.0 article text; page titles and link counts are public facts",
        "class": "B", "retrieved": day, "sha256": "",
        "coverage": (
            f"{len(pages)} article pages across {len(wikis)} wikis ({wiki_list}); "
            f"{kit_pages} with kit image fields, {photo_pages} with infobox/lead photos, "
            f"{param_pages} with kit colour parameters; {roster_pages} with roster/squad sections "
            f"({roster_links_total} unique links) and {results_pages} with palmares/victory sections "
            f"({results_links_total} unique links)"
        ),
        "notes": cite + (
            " Local-language team page titles are recorded as local team names; roster and results "
            "counts are heuristic counts of unique linked article titles in matching sections. "
            "Only public titles, links and counts are stored; no private image bytes, hashes or paths."
        ),
        "refresh_grade": "R2", "last_verified": day, "next_due": due,
        "usage_basis": "academic-citation",
    })

    if pages:
        upsert({
            "id": "DT-116", "kind": "derived",
            "name": "Wikipedia team pages: multilingual names, images, rosters and results links",
            "url": "data/derived/wiki-team-pages.csv",
            "licence": "Public page titles, links and counts only; article text CC BY-SA 4.0",
            "class": "B", "retrieved": day, "sha256": meta_pages["output_sha256"],
            "coverage": (
                f"{len(pages)} team pages across {len(wikis)} wikis ({', '.join(f'{w} {pages_by_wiki.get(w, 0)}' for w in wikis)}); "
                f"{kit_pages} kit-image fields, {photo_pages} photo fields, {param_pages} kit-parameter pages; "
                f"{roster_pages} roster sections ({roster_links_total} unique links), "
                f"{results_pages} results sections ({results_links_total} unique links)"
            ),
            "notes": (
                "Produced by scripts/wiki_kit_crawl.py from SRC-057. One row per crawled team or "
                "team-season article; team is the local-language page title. roster_links and "
                "results_links are heuristic counts of unique linked article titles in matching "
                "sections (races, riders and teams can be mixed); they are inventory signals, not "
                "verified roster or winner tables. " + cite
            ),
            "refresh_grade": "R3", "last_verified": day, "next_due": due,
            "usage_basis": "official-facts",
        })

    with REG.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(register)
    print(f"register: {len(register)} rows; SRC-055, SRC-056, SRC-057, DS-032, DT-113, DT-114, DT-115, DT-116 refreshed")
    print(
        f"DT-113 {len(rows)} rows / {len(season_photos)} season photos / {len(team_photos)} team photos / "
        f"{len(params)} params; DT-114 {len(pal)} palette rows; DT-115 {len(log)} log rows; "
        f"DT-116 {len(pages)} team-page rows"
    )
    if manifest:
        print(f"DS-032 {len(manifest)} private images; manifest sha256 {sha256(MANIFEST)[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
