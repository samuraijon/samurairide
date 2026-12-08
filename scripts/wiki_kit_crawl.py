#!/usr/bin/env python3
"""Crawl team kit colours from Wikipedia and Wikimedia without the API.

Wikimedia's api.php is rate-limited hard from this host (HTTP 429 on every call),
but the ordinary page endpoints still serve: `?action=raw` for wikitext,
`/wiki/Category:...` for the category tree, `Special:FilePath` for thumbnails.
This crawler uses those three, so it keeps working inside the limit.

Extraction order per article:
  1. kit parameters (`pattern_b1`, `body1`, `leftarm1`, `shorts1`) — the pattern
     filename carries the season, so the kit is dated by name, not upload date;
  2. a jersey photo (`kit_image`) — sampled, with the upload date recorded as a
     fallback only, never as the kit's first season.

Published: hex values, shares, family, page and file citation, licence.
Never published: the image. Fair-use photos live only in `.cache/wiki-kits/`,
which is gitignored and outside every build path.

Usage:
    python3 scripts/wiki_kit_crawl.py --wikis en,nl --max-articles 250
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "wiki-kits"
HTTP = ROOT / ".cache" / "http"
MANIFEST = CACHE / "manifest.csv"
UA = "SamuraiRideDataBot/0.3 (cycling reference; contact via repository)"
FREE = re.compile(r"(cc0|public domain|pd-|cc[ -]by(-sa)?|cc-by|cc by)", re.I)

CATEGORIES = {
    "en": [
        "Category:UCI WorldTeams",
        "Category:UCI ProTeams",
        "Category:UCI Continental Teams (Europe)",
        "Category:UCI Continental Teams (America)",
        "Category:UCI Continental Teams (Asia)",
        "Category:UCI Women's Teams",
    ],
    "nl": ["Categorie:Wielerploeg"],
    "de": ["Kategorie:Radsportteam"],
    "fr": ["Catégorie:Équipe cycliste"],
}

KIT_KEYS = re.compile(
    r"^\|\s*(pattern_[a-z]+\d*|body\d*|leftarm\d*|rightarm\d*|shorts\d*|socks\d*|"
    r"kit_image|tenue|geldig|valid|disbanded|opgeheven)\s*=\s*(.*)$",
    re.I | re.M,
)
YEAR = re.compile(r"(19|20)\d{2}")
JERSEY_WORDS = re.compile(r"(jersey|maillot|tenue|shirt|tricot|trikot|camiseta|maglia)", re.I)
NON_KIT = re.compile(r"(champion|maillot.*(belg|fran|ital|esp|neder|wereld|europ)|logo|car\b|bus\b|flag|map\b)", re.I)

FAMILIES: list[tuple[str, tuple[int, int, int]]] = []
with open(ROOT / "data/derived/kit-colour-families.csv", encoding="utf-8") as fh:
    for cells in csv.reader(fh):
        if len(cells) < 2:
            continue
        name, hexv = cells[0].strip(), cells[1].strip().lstrip("#")
        if len(hexv) == 3:
            hexv = "".join(c * 2 for c in hexv)
        if not name or name == "family" or len(hexv) != 6:
            continue
        try:
            rgb = tuple(int(hexv[i : i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            continue
        FAMILIES.append((name, rgb))  # type: ignore[arg-type]


def http_get(url: str, binary: bool = False, attempts: int = 5):
    """Page endpoints only: these answer where api.php is throttled."""
    key = hashlib.sha1(url.encode()).hexdigest()
    cache_path = HTTP / key
    if cache_path.exists():
        return cache_path.read_bytes() if binary else cache_path.read_text(encoding="utf-8", errors="replace")
    delay = 3.0
    for _ in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            HTTP.mkdir(parents=True, exist_ok=True)
            cache_path.write_bytes(data)
            time.sleep(0.35)
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 503):
                raise
            time.sleep(delay)
            delay *= 2
        except (urllib.error.URLError, TimeoutError):
            time.sleep(delay)
            delay *= 1.8
    raise RuntimeError(f"failed: {url}")


def raw(host: str, title: str) -> str:
    url = f"https://{host}/w/index.php?title={urllib.parse.quote(title.replace(' ', '_'))}&action=raw"
    try:
        return http_get(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  raw {host} {title}: {exc}", file=sys.stderr)
        return ""


def page_links(host: str, page: str) -> tuple[list[str], list[str]]:
    """Return (article titles, subcategory titles) from a rendered page."""
    url = f"https://{host}/wiki/{urllib.parse.quote(page.replace(' ', '_'))}"
    try:
        html = http_get(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  page {host} {page}: {exc}", file=sys.stderr)
        return [], []
    # Only the category's own blocks count: the page also carries a global
    # category navigation tree, and following that crawls all of Wikipedia.
    sub_block = ""
    if 'id="mw-subcategories"' in html:
        sub_block = html.split('id="mw-subcategories"', 1)[1].split('id="mw-pages"', 1)[0]
    page_block = html.split('id="mw-pages"', 1)[1] if 'id="mw-pages"' in html else html
    page_block = page_block.split('id="catlinks"', 1)[0]
    blocks = sub_block + page_block
    if not blocks:
        blocks = html
    articles: list[str] = []
    subcats: list[str] = []
    for href in re.findall(r'href="/wiki/([^"#?]+)"', blocks):
        title = urllib.parse.unquote(href).replace("_", " ")
        if ":" in title:
            ns, rest = title.split(":", 1)
            if ns in ("Category", "Categorie", "Catégorie", "Categoría", "Kategorie"):
                subcats.append(f"{ns}:{rest}")
            continue
        if title.startswith(("Special", "Help", "File", "Template", "Portal", "Wikipedia")):
            continue
        articles.append(title)
    return list(dict.fromkeys(articles)), list(dict.fromkeys(subcats))


def category_files(host: str, category: str) -> list[str]:
    """File: titles listed on a category page (Commons kit patterns live here)."""
    url = f"https://{host}/wiki/{urllib.parse.quote(category.replace(' ', '_'))}"
    try:
        html = http_get(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  files {host} {category}: {exc}", file=sys.stderr)
        return []
    block = html.split('id="mw-pages"', 1)[1] if 'id="mw-pages"' in html else html
    block = block.split('id="catlinks"', 1)[0]
    out: list[str] = []
    for href in re.findall(r'href="/wiki/([^"#?]+)"', block):
        title = urllib.parse.unquote(href).replace("_", " ")
        if title.startswith("File:") and title.lower().endswith((".png", ".svg", ".jpg", ".jpeg")):
            out.append(title)
    return list(dict.fromkeys(out))


def category_tree(host: str, category: str, depth: int = 3, cap: int = 600) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    queue = [(category, 0)]
    while queue and len(out) < cap:
        cat, level = queue.pop(0)
        if cat in seen or level > depth:
            continue
        seen.add(cat)
        arts, subs = page_links(host, cat)
        out.extend(arts)
        for sub in subs:
            # Skip season-by-year categories ("Wielerploeg in 1991") and staff
            # categories: their pages carry no kit and swamp the crawl.
            if re.search(r"\b(in|per|de|saison)\s+\d{4}\b", sub, re.I):
                continue
            if re.search(r"(ploegleider|manager|coach|directeur)", sub, re.I):
                continue
            if sub not in seen:
                queue.append((sub, level + 1))
        print(f"  {host} {cat}: {len(arts)} articles, {len(subs)} subcats", flush=True)
    return out[:cap]


def licence_of(host: str, file_title: str) -> dict:
    """Read a file's wikitext for its licence template and upload date."""
    text = raw(host, file_title)
    if not text:
        return {}
    low = text.lower()
    licence = ""
    for pattern, label in (
        (r"\bcc0\b", "CC0"),
        (r"cc[- ]by[- ]sa", "CC BY-SA"),
        (r"cc[- ]by", "CC BY"),
        (r"\bpd[- ]|public domain", "Public domain"),
        (r"non-free|fair[- ]use", "fair use (analysis only)"),
    ):
        if re.search(pattern, low):
            licence = label
            break
    return {"licence": licence, "text": text}


def thumb_url(host: str, file_title: str, width: int = 260) -> str:
    name = file_title.split(":", 1)[-1]
    return f"https://{host}/wiki/Special:FilePath/{urllib.parse.quote(name.replace(' ', '_'))}?width={width}"


def palette(data: bytes, max_colours: int = 4) -> list[tuple[str, float]]:
    """Dominant colours, white included: a white kit is a kit colour."""
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    img.thumbnail((200, 200))
    px = list(img.getdata())
    has_alpha = any(a < 240 for _, _, _, a in px)
    w, h = img.size
    border: Counter[tuple[int, int, int]] = Counter()
    for x in range(w):
        for y in (0, h - 1):
            border[px[y * w + x][:3]] += 1
    for y in range(h):
        for x in (0, w - 1):
            border[px[y * w + x][:3]] += 1
    bg = border.most_common(1)[0][0] if border else None
    counts: Counter[tuple[int, int, int]] = Counter()
    kept = 0
    for r, g, b, a in px:
        if has_alpha and a < 200:
            continue
        if not has_alpha and bg and abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) < 42:
            continue
        counts[(r // 16 * 16, g // 16 * 16, b // 16 * 16)] += 1
        kept += 1
    if not kept:
        return []
    return [(f"#{r:02X}{g:02X}{b:02X}", round(n / kept, 3)) for (r, g, b), n in counts.most_common(max_colours)]


def family_of(hexv: str) -> str:
    hexv = hexv.strip().lstrip("#")
    if len(hexv) == 3:
        hexv = "".join(c * 2 for c in hexv)
    try:
        rgb = tuple(int(hexv[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return ""
    return min(FAMILIES, key=lambda f: sum((a - b) ** 2 for a, b in zip(rgb, f[1])))[0]


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def manifest_append(row: dict) -> None:
    new = not MANIFEST.exists()
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "sha1", "licence", "source_page", "stored"])
        if new:
            w.writeheader()
        w.writerow(row)


def commons_patterns() -> dict[str, str]:
    titles = category_files("commons.wikimedia.org", "Category:Cycling kit templates")
    index: dict[str, str] = {}
    for title in titles:
        if not title.lower().endswith((".png", ".svg", ".jpg", ".jpeg")):
            continue
        key = norm(title.replace("Kit body", "").replace("Kit ", ""))
        index[key] = title
    return index


def match_pattern(value: str, index: dict[str, str]) -> str:
    key = norm(value.lstrip("_").replace("_", " "))
    if not key:
        return ""
    if key in index:
        return index[key]
    tokens = set(key.split())
    best, score = "", 0.0
    for k, title in index.items():
        kt = set(k.split())
        if not kt:
            continue
        overlap = len(tokens & kt) / len(tokens | kt)
        if overlap > score:
            best, score = title, overlap
    return best if score >= 0.72 else ""


def parse(text: str, title: str) -> dict:
    params = {m.group(1).lower(): m.group(2).strip() for m in KIT_KEYS.finditer(text)}
    cats = [c[1] for c in re.findall(r"\[\[(Category|Categorie|Catégorie|Categoría|Kategorie):([^\]|]+)", text)]
    blob = (" ".join(cats) + " " + title).lower()
    if not cats:
        blob += " " + text[:1200].lower()
    sex = "women" if re.search(r"women|vrouw|f[ée]min|femme|frau", blob) else "men"
    if re.search(r"worldteam|world tour", blob):
        level = "world"
    elif re.search(r"proteam|professional continental|pro series|proseries", blob):
        level = "pro"
    elif re.search(r"continental|continentale", blob):
        level = "continental"
    else:
        level = "unknown"
    return {"params": params, "sex": sex, "level": level}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wikis", default="en,nl")
    ap.add_argument("--max-articles", type=int, default=200)
    ap.add_argument("--out", default="data/derived/wiki-kit-images.csv")
    args = ap.parse_args()

    CACHE.mkdir(parents=True, exist_ok=True)
    HTTP.mkdir(parents=True, exist_ok=True)
    index = commons_patterns()
    print(f"commons kit patterns indexed: {len(index)}", flush=True)

    wikis = args.wikis.split(",")
    per_wiki = max(1, args.max_articles // len(wikis))
    articles: list[tuple[str, str]] = []
    for wiki in wikis:
        host = f"{wiki}.wikipedia.org"
        found: list[str] = []
        for cat in CATEGORIES.get(wiki, []):
            found.extend(category_tree(host, cat))
        seen: set[str] = set()
        found = [t for t in found if not (t.lower() in seen or seen.add(t.lower()))]
        print(f"{wiki}: {len(found)} articles, taking {min(per_wiki, len(found))}", flush=True)
        articles.extend((host, t) for t in found[:per_wiki])

    results: list[dict] = []
    for i, (host, title) in enumerate(articles, 1):
        text = raw(host, title)
        if not text:
            continue
        p = parse(text, title)
        params = p["params"]
        pattern = params.get("pattern_b1") or params.get("pattern_b") or ""
        body = params.get("body1", "").lstrip("#")
        arms = [params.get("leftarm1", "").lstrip("#"), params.get("rightarm1", "").lstrip("#")]
        shorts = params.get("shorts1", "").lstrip("#")
        season = ""
        season_conf = "low"
        for candidate in (pattern, params.get("geldig", ""), params.get("valid", ""), title):
            yr = YEAR.search(candidate or "")
            if yr:
                season = yr.group(0)
                season_conf = "high" if (pattern and candidate == pattern) else "medium"
                break
        tri = params.get("disbanded") or params.get("opgeheven") or ""
        disbanded = YEAR.search(tri).group(0) if YEAR.search(tri) else ""

        file_title = match_pattern(pattern, index) if pattern else ""
        hexes: list[tuple[str, float]] = []
        info: dict = {}
        if file_title:
            info = licence_of("commons.wikimedia.org", file_title)
            try:
                data = http_get(thumb_url("commons.wikimedia.org", file_title), binary=True)
                hexes = palette(data)
                manifest_append({
                    "file": file_title, "sha1": hashlib.sha1(data).hexdigest(),
                    "licence": info.get("licence", ""),
                    "source_page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(file_title.replace(" ", "_")),
                    "stored": "free",
                })
            except Exception as exc:  # noqa: BLE001
                print(f"  pattern {file_title}: {exc}", file=sys.stderr)
        for h in (body, *arms, shorts):
            if re.fullmatch(r"[0-9a-fA-F]{3,6}", h or ""):
                hexes.append((f"#{h}", 0.08))
        if hexes:
            total = sum(s for _, s in hexes) or 1
            hexes = [(h, s / total) for h, s in hexes]
            top = max(hexes, key=lambda q: q[1])
            results.append({
                "wiki": host.split(".")[0], "page": title, "team": title, "season": season,
                "sex": p["sex"], "level": p["level"], "provenance": "kit-params",
                "pattern": pattern, "colour": top[0], "share": round(top[1], 3),
                "colour2": hexes[1][0] if len(hexes) > 1 else "",
                "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
                "file": file_title, "file_date": "", "licence": info.get("licence", ""),
                "artist": "", "sha1": "", "disbanded": disbanded,
                "page_url": f"https://{host}/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                "confidence": season_conf if file_title else "medium",
            })

        photo_value = params.get("kit_image") or params.get("tenue") or ""
        if not photo_value:
            maybe = params.get("image", "")
            if JERSEY_WORDS.search(maybe) and not NON_KIT.search(maybe):
                photo_value = maybe
        m = re.search(r"([^|\]\n]+\.(?:jpg|jpeg|png|svg|gif))", photo_value, re.I)
        if not m:
            print(f"  [{i}/{len(articles)}] {title}: {len(hexes)} colours", flush=True)
            continue
        fname = m.group(1).strip()
        if NON_KIT.search(fname) or not JERSEY_WORDS.search(fname):
            print(f"  [{i}/{len(articles)}] {title}: photo skipped ({fname[:40]})", flush=True)
            continue
        photo = fname if fname.lower().startswith("file:") else f"File:{fname}"
        pinfo = licence_of(host, photo)
        try:
            data = http_get(thumb_url(host, photo), binary=True)
            ph = palette(data)
        except Exception as exc:  # noqa: BLE001
            print(f"  photo {photo}: {exc}", file=sys.stderr)
            ph = []
        if not ph:
            print(f"  [{i}/{len(articles)}] {title}: photo unreadable", flush=True)
            continue
        top = ph[0]
        licence = pinfo.get("licence", "")
        manifest_append({
            "file": photo, "sha1": hashlib.sha1(data).hexdigest(),
            "licence": licence or "unknown",
            "source_page": f"https://{host}/wiki/" + urllib.parse.quote(photo.replace(" ", "_")),
            "stored": "free" if FREE.search(licence) else "fair-use-analysis-only",
        })
        results.append({
            "wiki": host.split(".")[0], "page": title, "team": title,
            "season": season, "sex": p["sex"], "level": p["level"],
            "provenance": "jersey-photo", "pattern": "", "colour": top[0],
            "share": round(top[1], 3), "colour2": ph[1][0] if len(ph) > 1 else "",
            "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
            "file": photo, "file_date": "", "licence": licence, "artist": "",
            "sha1": "", "disbanded": disbanded,
            "page_url": f"https://{host}/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
            "confidence": "low",
        })
        print(f"  [{i}/{len(articles)}] {title}: {len(hexes)} colours + photo", flush=True)

    results.sort(key=lambda r: (r["team"], r["season"], r["provenance"]))
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    if results:
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(results[0].keys()))
            w.writeheader()
            w.writerows(results)
    print(f"wrote {len(results)} rows -> {out}")
    for key in ("provenance", "confidence", "level", "licence"):
        print(f"  {key}:", dict(Counter(r[key] for r in results).most_common(8)))
    print(f"  teams: {len({r['team'] for r in results})}, seasons: {sorted({r['season'] for r in results if r['season']})[:8]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
