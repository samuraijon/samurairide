#!/usr/bin/env python3
"""Download and measure team-kit images from Wikipedia for private analysis.

Two sources:

* team articles on en, nl, de and fr Wikipedia — kit parameters (`body1`,
  `leftarm1`, ...) and/or a `kit_image` / `kitimage` photo;
* English Wikipedia team-season articles that set `kitimage`, found with the
  `insource:"kitimage"` search, because the season page states the season.

Wikimedia's api.php is rate-limited from this host, so this crawler uses the
ordinary page endpoints (`action=raw`, category HTML, `Special:FilePath`) and
caches every response under `.cache/wiki-kits/http/`.  `kit_archive.py` and
`kit_fast_crawl.py` remain the free-only public archive for Commons files.

Storage rule (owner instruction, 2026-12-19): every downloaded image is saved
under the gitignored private directory `data/private/wiki-kits/images/`, with a
manifest at `data/private/wiki-kits/manifest.csv`.  Images are never committed,
built into the site or published, whether free or fair-use.  Only derived measurements are published: hex values, area shares, colour family,
  licence and citation.  Image dimensions, bytes and local paths stay in the private
  manifest.  Fair-use files are labelled
`fair-use-analysis-only` so the owner can include or exclude them explicitly.

Extraction order per article:
  1. kit parameters — the pattern filename carries the season, so the kit is
     dated by name, not upload date;
  2. a jersey photo (`kit_image` / `kitimage`) — sampled, with the season from
     the article title (team-season pages) or the pattern/valid year.

Usage:
    python3 scripts/wiki_kit_crawl.py --seasons --max-articles 500
    python3 scripts/wiki_kit_crawl.py --pages "2021 Deceuninck–Quick-Step season"
    python3 scripts/wiki_kit_crawl.py --wikis en,nl --max-articles 250
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HTTP = ROOT / ".cache" / "wiki-kits" / "http"
PRIVATE = ROOT / "data" / "private" / "wiki-kits"
IMAGES = PRIVATE / "images"
MANIFEST = PRIVATE / "manifest.csv"
PALETTES_OUT = ROOT / "data" / "derived" / "wiki-kit-palettes.csv"
UA = "SamuraiRideDataBot/0.5 (https://github.com/samuraijon; samuraijon@users.noreply.github.com)"
FREE = re.compile(r"(cc0|public domain|pd-|cc[ -]by(-sa)?|cc-by|cc by)", re.I)
KITIMAGE_QUERY = 'insource:"kitimage"'
KITIMAGE_SEARCH_URL = (
    "https://en.wikipedia.org/w/index.php?"
    + urllib.parse.urlencode(
        {
            "action": "query",
            "list": "search",
            "srsearch": KITIMAGE_QUERY,
            "srnamespace": "0",
            "srlimit": "500",
            "format": "json",
            "formatversion": "2",
        }
    )
)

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
    r"^[ \t]*\|[ \t]*(pattern_[a-z]+\d*|body\d*|leftarm\d*|rightarm\d*|shorts\d*|socks\d*|"
    r"kit_image|kitimage|tenue|geldig|valid|disbanded|opgeheven|status)[ \t]*=[ \t]*([^\r\n]*)$",
    re.I | re.M,
)
YEAR = re.compile(r"(19|20)\d{2}")
JERSEY_WORDS = re.compile(r"(jersey|maillot|tenue|shirt|tricot|trikot|camiseta|maglia|\bkit\b)", re.I)
NON_KIT = re.compile(r"(champion|maillot.*(belg|fran|ital|esp|neder|wereld|europ)|logo|car\b|bus\b|flag|map\b)", re.I)

RESULT_FIELDS = [
    "wiki", "page", "team", "season", "sex", "level", "provenance", "pattern",
    "colour", "share", "colour2", "family", "file", "file_date", "licence",
    "artist", "sha1", "disbanded", "page_url", "confidence", "stored",
]
MANIFEST_FIELDS = [
    "file", "wiki", "page", "team", "season", "licence", "stored",
    "source_page", "image_url", "local_path", "sha1", "bytes", "width",
    "height", "mime", "retrieved",
]
PALETTE_FIELDS = ["file", "sha1", "rank", "hex", "share", "sat", "light"]
IMAGE_EXT = {"JPEG": "jpg", "PNG": "png", "GIF": "gif", "WEBP": "webp"}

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


def search_kitimage_pages(
    host: str = "en.wikipedia.org", query: str = KITIMAGE_QUERY, limit: int = 500
) -> list[str]:
    """Search article titles whose wikitext sets kitimage (cached page call)."""
    out: list[str] = []
    offset = 0
    while len(out) < limit:
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srnamespace": "0",
            "srlimit": str(min(500, max(1, limit - len(out)))),
            "format": "json",
            "formatversion": "2",
        }
        if offset:
            params["sroffset"] = str(offset)
        url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
        doc = json.loads(http_get(url))
        hits = doc.get("query", {}).get("search", [])
        out.extend(h["title"] for h in hits if h.get("title"))
        cont = doc.get("continue") or {}
        if not cont.get("sroffset") or not hits:
            break
        offset = int(cont["sroffset"])
    return list(dict.fromkeys(out))[:limit]


def _field(text: str, names: tuple[str, ...]) -> str:
    for name in names:
        m = re.search(rf"\|\s*{name}\s*=\s*([^\n]+)", text, re.I)
        if m:
            value = re.sub(r"\}\}\s*$", "", m.group(1)).strip()
            value = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", value)
            value = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", value)
            value = re.sub(r"<[^>]+>", "", value)
            value = re.sub(r"\{\{[^}]*\}\}", "", value)
            return re.sub(r"\s+", " ", value).strip("'\" ")[:180]
    return ""


def licence_of(host: str, file_title: str, _depth: int = 0) -> dict:
    """Read a file's wikitext for its licence template, artist and date."""
    text = raw(host, file_title)
    if not text:
        return {}
    redirect = re.match(r"\s*#redirect\s*\[\[([^\]|#]+)", text, re.I)
    if redirect and _depth < 3:
        return licence_of(host, redirect.group(1).strip(), _depth + 1)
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
    return {
        "licence": licence,
        "text": text,
        "author": _field(text, ("author", "artist")),
        "file_date": _field(text, ("date",)),
        "host": host,
        "file_title": file_title,
    }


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


def hsl(hexv: str) -> tuple[float, float]:
    """Return (saturation, lightness) in 0..1 for a hex colour."""
    s = hexv.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    try:
        r, g, b = (int(s[i : i + 2], 16) / 255 for i in (0, 2, 4))
    except (ValueError, IndexError):
        return 0.0, 0.0
    mx, mn = max(r, g, b), min(r, g, b)
    light = (mx + mn) / 2
    if mx == mn:
        sat = 0.0
    elif light > 0.5:
        sat = (mx - mn) / (2 - mx - mn)
    else:
        sat = (mx - mn) / (mx + mn)
    return round(sat, 3), round(light, 3)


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


def stored_status(licence: str) -> str:
    low = (licence or "").lower()
    if "fair" in low or "non-free" in low:
        return "fair-use-analysis-only"
    if FREE.search(licence or ""):
        return "free"
    return "private-analysis-only"


def manifest_upsert(row: dict) -> None:
    existing: list[dict] = []
    if MANIFEST.exists():
        with MANIFEST.open(encoding="utf-8", newline="") as fh:
            existing = list(csv.DictReader(fh))
    key = (row.get("page", ""), row.get("sha1", ""))
    existing = [
        r for r in existing
        if (r.get("page", ""), r.get("sha1", "")) != key
    ]
    existing.append({k: row.get(k, "") for k in MANIFEST_FIELDS})
    existing.sort(key=lambda r: (r.get("file", ""), r.get("page", "")))
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS)
        w.writeheader()
        w.writerows(existing)


def store_image(
    data: bytes,
    file_title: str,
    *,
    wiki: str,
    page: str,
    team: str,
    season: str,
    licence: str,
    image_url: str,
    source_page: str,
) -> dict:
    """Save an image in the gitignored private store and record its manifest row."""
    digest = hashlib.sha1(data).hexdigest()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        fmt = (im.format or "").upper()
        width, height = im.size
    ext = IMAGE_EXT.get(fmt)
    if not ext:
        suffix = Path(file_title.split(":", 1)[-1]).suffix.lstrip(".").lower()
        ext = suffix if suffix and re.fullmatch(r"[a-z0-9]{2,5}", suffix) else "img"
    IMAGES.mkdir(parents=True, exist_ok=True)
    path = IMAGES / f"{digest[:16]}.{ext}"
    if not path.exists():
        path.write_bytes(data)
    mime = {
        "JPEG": "image/jpeg", "PNG": "image/png", "GIF": "image/gif", "WEBP": "image/webp",
    }.get(fmt, f"image/{ext}")
    row = {
        "file": file_title,
        "wiki": wiki,
        "page": page,
        "team": team,
        "season": season,
        "licence": licence or "unknown",
        "stored": stored_status(licence),
        "source_page": source_page,
        "image_url": image_url,
        "local_path": str(path.relative_to(ROOT)),
        "sha1": digest,
        "bytes": len(data),
        "width": width,
        "height": height,
        "mime": mime,
        "retrieved": date.today().isoformat(),
    }
    manifest_upsert(row)
    return row


def palette_rows_for(file_title: str, sha1: str, ph: list[tuple[str, float]]) -> list[dict]:
    rows: list[dict] = []
    for rank, (hexv, share) in enumerate(ph, 1):
        sat, light = hsl(hexv)
        rows.append({
            "file": file_title, "sha1": sha1, "rank": rank, "hex": hexv,
            "share": share, "sat": sat, "light": light,
        })
    return rows


def team_from_title(title: str) -> str:
    team = re.sub(r"^\d{4}\s+", "", title).strip()
    team = re.sub(r"\s+season$", "", team, flags=re.I).strip()
    team = re.sub(r"\s*\((?:men's|women's) team\)\s*$", "", team, flags=re.I).strip()
    return team or title


def is_season_title(title: str) -> bool:
    return bool(re.match(r"^\d{4}\s+.+\sseason$", title, re.I))


def kitimage_name(value: str) -> str:
    m = re.search(
        r"(?:File:|Image:|Fichier:)?\s*([^|\[\]\n{}]+?\.(?:jpg|jpeg|png|webp|gif))",
        value or "", re.I,
    )
    if not m:
        return ""
    name = m.group(1).strip().strip("'\"").replace("_", " ")
    return re.sub(r"^(?:File|Image|Fichier):\s*", "", name, flags=re.I).strip()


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
    if "kitimage" in params and "kit_image" not in params:
        params["kit_image"] = params["kitimage"]
    cats = [c[1] for c in re.findall(r"\[\[(Category|Categorie|Catégorie|Categoría|Kategorie):([^\]|]+)", text)]
    blob = (" ".join(cats) + " " + title).lower()
    if not cats:
        blob += " " + text[:1200].lower()
    status = (params.get("status", "") + " " + " ".join(cats[:6])).lower()
    sex = "women" if re.search(r"women|vrouw|f[ée]min|femme|frau", blob + " " + status) else "men"
    if re.search(r"worldteam|world tour", blob + " " + status):
        level = "world"
    elif re.search(r"proteam|pro team|professional continental|pro series|proseries", blob + " " + status):
        level = "pro"
    elif re.search(r"continental|continentale", blob + " " + status):
        level = "continental"
    else:
        level = "unknown"
    return {"params": params, "sex": sex, "level": level}


def write_meta(path: Path, meta_path: Path, meta: dict) -> None:
    data = path.read_bytes()
    with path.open(encoding="utf-8", newline="") as fh:
        rows = sum(1 for _ in csv.DictReader(fh))
    meta.update({
        "output_sha256": hashlib.sha256(data).hexdigest(),
        "rows": rows,
    })
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wikis", default="en,nl")
    ap.add_argument("--max-articles", type=int, default=200)
    ap.add_argument("--out", default="data/derived/wiki-kit-images.csv")
    ap.add_argument("--palettes-out", default=str(PALETTES_OUT.relative_to(ROOT)))
    ap.add_argument("--seasons", action="store_true", help="crawl en.wikipedia team-season pages that set kitimage")
    ap.add_argument("--season-query", default=KITIMAGE_QUERY)
    ap.add_argument("--pages", nargs="*", default=None, help="specific en.wikipedia article titles to crawl")
    ap.add_argument("--wiki-host", default="en.wikipedia.org", help="wiki host for --pages")
    args = ap.parse_args()

    HTTP.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)

    articles: list[tuple[str, str]] = []
    season_pages: set[tuple[str, str]] = set()
    if args.pages:
        host = args.wiki_host
        articles = [(host, t) for t in args.pages]
        season_pages = {(h, t) for h, t in articles if is_season_title(t)}
    elif args.seasons:
        titles = search_kitimage_pages("en.wikipedia.org", args.season_query, args.max_articles)
        print(f"search {args.season_query!r}: {len(titles)} team-season articles", flush=True)
        articles = [("en.wikipedia.org", t) for t in titles[: args.max_articles]]
        season_pages = {("en.wikipedia.org", t) for _, t in articles}
    else:
        wikis = args.wikis.split(",")
        per_wiki = max(1, args.max_articles // len(wikis))
        for wiki in wikis:
            host = f"{wiki}.wikipedia.org"
            found: list[str] = []
            for cat in CATEGORIES.get(wiki, []):
                found.extend(category_tree(host, cat))
            seen: set[str] = set()
            found = [t for t in found if not (t.lower() in seen or seen.add(t.lower()))]
            print(f"{wiki}: {len(found)} articles, taking {min(per_wiki, len(found))}", flush=True)
            articles.extend((host, t) for t in found[:per_wiki])
    index = commons_patterns() if not args.seasons and not args.pages else {}
    if index:
        print(f"commons kit patterns indexed: {len(index)}", flush=True)

    results: list[dict] = []
    palette_rows: list[dict] = []
    errors: list[str] = []
    for i, (host, title) in enumerate(articles, 1):
        text = raw(host, title)
        if not text:
            errors.append(f"page empty: {host} {title}")
            continue
        p = parse(text, title)
        params = p["params"]
        wiki = host.split(".")[0]
        season_page = (host, title) in season_pages or is_season_title(title)
        team = team_from_title(title) if season_page else title
        page_url = f"https://{host}/wiki/" + urllib.parse.quote(title.replace(" ", "_"))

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
                if season_page and candidate == title:
                    season_conf = "medium"
                else:
                    season_conf = "high" if (pattern and candidate == pattern) else "medium"
                break
        tri = params.get("disbanded") or params.get("opgeheven") or ""
        disbanded = YEAR.search(tri).group(0) if YEAR.search(tri) else ""

        file_title = match_pattern(pattern, index) if pattern else ""
        hexes: list[tuple[str, float]] = []
        info: dict = {}
        if file_title:
            info = licence_of("commons.wikimedia.org", file_title)
            image_url = thumb_url("commons.wikimedia.org", file_title)
            source_page = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(file_title.replace(" ", "_"))
            try:
                data = http_get(image_url, binary=True)
                ph = palette(data, max_colours=8)
                stored = store_image(
                    data, file_title, wiki=wiki, page=title, team=team, season=season,
                    licence=info.get("licence", ""), image_url=image_url, source_page=source_page,
                )
                palette_rows.extend(palette_rows_for(file_title, stored["sha1"], ph))
                hexes = ph
            except Exception as exc:  # noqa: BLE001
                errors.append(f"pattern {file_title}: {exc}")
                print(f"  pattern {file_title}: {exc}", file=sys.stderr)
        for h in (body, *arms, shorts):
            if re.fullmatch(r"[0-9a-fA-F]{3,6}", h or ""):
                hexes.append((f"#{h}", 0.08))
        if hexes and not season_page:
            total = sum(s for _, s in hexes) or 1
            hexes = [(h, s / total) for h, s in hexes]
            top = max(hexes, key=lambda q: q[1])
            results.append({
                "wiki": wiki, "page": title, "team": team, "season": season,
                "sex": p["sex"], "level": p["level"], "provenance": "kit-params",
                "pattern": pattern, "colour": top[0], "share": round(top[1], 3),
                "colour2": hexes[1][0] if len(hexes) > 1 else "",
                "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
                "file": file_title, "file_date": "", "licence": info.get("licence", ""),
                "artist": info.get("author", ""), "sha1": "",
                "disbanded": disbanded, "page_url": page_url,
                "confidence": season_conf if file_title else "medium", "stored": "",
            })

        photo_value = params.get("kit_image") or params.get("tenue") or ""
        if not photo_value:
            maybe = params.get("image", "")
            if JERSEY_WORDS.search(maybe) and not NON_KIT.search(maybe):
                photo_value = maybe
        fname = kitimage_name(photo_value)
        if not fname:
            print(f"  [{i}/{len(articles)}] {title}: no photo", flush=True)
            continue
        if NON_KIT.search(fname) or (not season_page and not JERSEY_WORDS.search(fname)):
            print(f"  [{i}/{len(articles)}] {title}: photo skipped ({fname[:50]})", flush=True)
            errors.append(f"photo skipped ({fname}): {title}")
            continue
        photo = fname if fname.lower().startswith("file:") else f"File:{fname}"
        pinfo = licence_of(host, photo)
        if not pinfo.get("licence"):
            commons_info = licence_of("commons.wikimedia.org", photo)
            if commons_info.get("licence"):
                pinfo = commons_info
        image_url = thumb_url(host, photo)
        resolved_host = pinfo.get("host", host)
        resolved_title = pinfo.get("file_title", photo)
        source_page = f"https://{resolved_host}/wiki/" + urllib.parse.quote(resolved_title.replace(" ", "_"))
        licence = pinfo.get("licence", "")
        resolved_title = pinfo.get("file_title", photo)
        try:
            data = http_get(image_url, binary=True)
            stored = store_image(
                data, resolved_title, wiki=wiki, page=title, team=team, season=season,
                licence=licence, image_url=image_url, source_page=source_page,
            )
            ph = palette(data, max_colours=8)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"photo {photo}: {exc}")
            print(f"  [{i}/{len(articles)}] {title}: photo failed ({exc})", flush=True)
            continue
        if not ph:
            errors.append(f"photo unreadable: {photo}")
            print(f"  [{i}/{len(articles)}] {title}: photo unreadable", flush=True)
            continue
        palette_rows.extend(palette_rows_for(resolved_title, stored["sha1"], ph))
        top = ph[0]
        results.append({
            "wiki": wiki, "page": title, "team": team,
            "season": season, "sex": p["sex"], "level": p["level"],
            "provenance": "jersey-photo", "pattern": "", "colour": top[0],
            "share": round(top[1], 3), "colour2": ph[1][0] if len(ph) > 1 else "",
            "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
            "file": resolved_title, "file_date": pinfo.get("file_date", ""), "licence": licence,
            "artist": pinfo.get("author", ""), "sha1": stored["sha1"],
            "disbanded": disbanded, "page_url": page_url,
            "confidence": "medium" if season_page else "low",
            "stored": stored["stored"],
        })
        print(
            f"  [{i}/{len(articles)}] {title}: {stored['stored']} {len(ph)} colours",
            flush=True,
        )

    results.sort(key=lambda r: (r["team"].lower(), r["season"], r["provenance"], r["page"].lower()))
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict] = []
    if out.exists():
        with out.open(encoding="utf-8", newline="") as fh:
            existing = list(csv.DictReader(fh))
    new_keys = {(r["wiki"], r["page"], r["provenance"]) for r in results}
    merged = [
        {k: r.get(k, "") for k in RESULT_FIELDS}
        for r in existing
        if (r.get("wiki", ""), r.get("page", ""), r.get("provenance", "")) not in new_keys
    ]
    merged.extend({k: r.get(k, "") for k in RESULT_FIELDS} for r in results)
    merged.sort(key=lambda r: (r["team"].lower(), r["season"], r["provenance"], r["page"].lower()))
    if merged:
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=RESULT_FIELDS)
            w.writeheader()
            w.writerows(merged)

    pal_out = ROOT / args.palettes_out
    pal_out.parent.mkdir(parents=True, exist_ok=True)
    existing_pal: list[dict] = []
    if pal_out.exists():
        with pal_out.open(encoding="utf-8", newline="") as fh:
            existing_pal = list(csv.DictReader(fh))
    pal_keys = {(r["file"], r["sha1"]) for r in palette_rows}
    pal_sha1s = {r["sha1"] for r in palette_rows}
    merged_pal = [
        {k: r.get(k, "") for k in PALETTE_FIELDS}
        for r in existing_pal
        if (r.get("file", ""), r.get("sha1", "")) not in pal_keys
        and r.get("sha1", "") not in pal_sha1s
    ]
    merged_pal.extend({k: r.get(k, "") for k in PALETTE_FIELDS} for r in palette_rows)
    merged_pal.sort(key=lambda r: (r["file"].lower(), int(r["rank"] or 0)))
    if merged_pal:
        with pal_out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=PALETTE_FIELDS)
            w.writeheader()
            w.writerows(merged_pal)

    if out.resolve() == (ROOT / "data/derived/wiki-kit-images.csv").resolve():
        write_meta(
            out, out.with_name("wiki-kit-images.meta.json"),
            {
                "id": "DT-113",
                "name": "Wikipedia team-season kit colours (measurements only)",
                "path": args.out,
                "recipe": "scripts/wiki_kit_crawl.py",
                "inputs": [
                    {"id": "SRC-055", "path": KITIMAGE_SEARCH_URL},
                ],
                "generated": date.today().isoformat(),
                "licence": "Measurements only; source article text CC BY-SA 4.0; images per file (free or fair-use, not redistributed)",
                "rules": [
                    "images are saved only in gitignored data/private/wiki-kits/images and never published",
                    "fair-use images are marked fair-use-analysis-only in the stored column",
                    "a colour is the largest area share of the image after border removal; white is kept",
                    "season comes from the team-season article title; a photo is evidence for that page, not a colour timeline",
                    "only derived measurements (hex, share, family, citation) are committed",
                ],
                "coverage": {
                    "articles": len(articles),
                    "with_image": len({r["page"] for r in results if r["provenance"] == "jersey-photo"}),
                },
                "retrieved": date.today().isoformat(),
            },
        )
        if pal_out.resolve() == PALETTES_OUT.resolve():
            write_meta(
                pal_out, pal_out.with_name("wiki-kit-palettes.meta.json"),
                {
                    "id": "DT-114",
                    "name": "Wikipedia team-season kit palettes",
                    "path": args.palettes_out,
                    "recipe": "scripts/wiki_kit_crawl.py",
                    "inputs": [
                        {"id": "SRC-055", "path": KITIMAGE_SEARCH_URL},
                    ],
                    "generated": date.today().isoformat(),
                    "licence": "Measurements only; source article text CC BY-SA 4.0; images per file (free or fair-use, not redistributed)",
                    "rules": [
                        "one row per ranked colour, up to 8 per image",
                        "share is the area share of kept pixels after border removal",
                        "sat and light are HSL saturation and lightness of the quantised colour",
                        "images stay private; only these measurements are committed",
                    ],
                    "coverage": {
                        "images": len({r["sha1"] for r in palette_rows}),
                        "colours_per_image": 8,
                    },
                    "retrieved": date.today().isoformat(),
                },
            )

    print(f"private images: {len(list(IMAGES.glob('*')))} in {IMAGES}")
    print(f"wrote {len(merged)} rows -> {out}")
    print(f"wrote {len(merged_pal)} palette rows -> {pal_out}")
    for key in ("provenance", "confidence", "level", "licence", "stored"):
        print(f"  {key}:", dict(Counter(r[key] for r in results).most_common(8)))
    print(f"  downloaded: {len({r['sha1'] for r in results if r['sha1']})} unique image(s)")
    print(f"  errors: {len(errors)}")
    for e in errors[:10]:
        print("   ", e)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
