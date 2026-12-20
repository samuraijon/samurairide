#!/usr/bin/env python3
"""Download and measure team-kit images from Wikipedia for private analysis.

Scope (canonical full run):

* English Wikipedia team-season articles that set `kitimage` (search
  `insource:"kitimage"`, 296 titles);
* English Wikipedia team articles with a non-empty `kit_image` (search
  `insource:/kit_image[ ]*=[ ]*[^ \\n|}]/`, 162 titles);
* team articles on 12 Wikipedia language editions from their local team
  category trees: English, Dutch, French, German, Italian, Spanish, Portuguese,
  Norwegian, Swedish, Russian, Basque and Catalan.  Localized infobox fields
  feed kit colours, kit images (`kitimage`, `kit_image`, `tenue`,
  `ИзображениеФормы`, `trikot`) and team/race photographs (`imagen`, `imagem`,
  `immagine`, `foto`, `bild`, `bilde`, `afbeelding`, `image`, `изображение`);
  when a page has no image field the lead page image is used.  A separate
  `wiki-team-pages.csv` inventory records local team names and heuristic
  roster and palmares/victory-section link counts.

The crawler uses batch API calls for page texts, lead images and file pages,
and `Special:FilePath` for image thumbnails.  Responses are cached under
`.cache/wiki-kits/http/` and `.cache/wiki-kits/pages/` for replay.
`kit_archive.py` and `kit_fast_crawl.py` remain the free-only public archive for
Commons files.

Storage rule (owner instructions, 2026-12-19/20): every downloaded image,
including photographs, is saved under a gitignored private store, with a private
manifest.  Images are never committed, built into the site or published, whether
free, fair-use or licence unread.  Only derived measurements are published: hex
values, area shares, colour family, image kind, licence and citation.  Image
dimensions, bytes, hashes and local paths stay in the private manifest.
Fair-use files are labelled `fair-use-analysis-only`; other non-free or unread
licences are labelled `private-analysis-only` so the owner can include or
exclude them explicitly.

Every kit-image candidate is recorded in the committed crawl log
(`data/derived/wiki-kit-crawl-log.csv`) as stored, failed or skipped with a
reason.  A failed fetch never disappears silently.

`image_kind` is assigned from observable evidence, in this order:
  1. colour_swatch — file name, description or category says flag, swatch,
     colour icon or colour combination, or the name starts with `600px`;
  2. photograph — title, description or category says photo, photograph,
     picture, team photo, group photo, in action, riding, wearing, podium,
     training, portrait, squad, line-up, in the peloton, race photo, stage
     photo, or at/during a race, stage or tour;
  3. flat_jersey_drawing — jersey/kit/teamkit/maillot/tenue/shirt/tricot/
     trikot/camiseta/maglia/drawing/illustration/graphic (singular or plural)
     in the same evidence;
  4. measured fallback — a swatch if the top colour covers at least 0.75 and
     only two palette colours reach 0.05; otherwise other (for example a
     low-resolution local team-named file whose page gives only the team name).
Kit-parameter rows with no stored image use `kit_params`.  Explicit
`kit_image`, `kitimage` and `tenue` values are never skipped on filename
content: a 600 px flag swatch or a team called Champion System is a real
source image and is classified after measurement.

Usage:
    python3 scripts/wiki_kit_crawl.py --seasons --teams --fresh
    python3 scripts/wiki_kit_crawl.py --pages "Team Flanders–Baloise" \\
        --out tmp/test.csv --palettes-out tmp/test-pal.csv --log-out tmp/test-log.csv
    python3 scripts/wiki_kit_crawl.py --wikis en,nl --max-articles 200
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HTTP = ROOT / ".cache" / "wiki-kits" / "http"
PAGE_CACHE = ROOT / ".cache" / "wiki-kits" / "pages"
PRIVATE = ROOT / "data" / "private" / "wiki-kits"
IMAGES = PRIVATE / "images"
MANIFEST = PRIVATE / "manifest.csv"
IMG_OUT = ROOT / "data/derived/wiki-kit-images.csv"
PAL_OUT = ROOT / "data/derived/wiki-kit-palettes.csv"
LOG_OUT = ROOT / "data/derived/wiki-kit-crawl-log.csv"
PAGES_OUT = ROOT / "data/derived/wiki-team-pages.csv"
TEAM_PAGE_FIELDS = [
    "wiki", "page", "scope", "team", "has_kit_image", "has_photo", "has_kit_params",
    "roster_section", "roster_links", "results_section", "results_links", "page_url",
]
UA = "SamuraiRideDataBot/0.5 (https://github.com/samuraijon; samuraijon@users.noreply.github.com)"
FREE = re.compile(r"(cc0|cc[- ]?zero|public domain|pd-|cc[ -]by(-sa)?|cc-by|cc by|gfdl|gnu free documentation)", re.I)
KITIMAGE_QUERY = 'insource:"kitimage"'
KIT_IMAGE_QUERY = r"insource:/kit_image[ ]*=[ ]*[^ \n|}]/"
KITIMAGE_NONEMPTY_QUERY = r"insource:/kitimage[ ]*=[ ]*[^ \n|}]/"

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
    "fr": ["Catégorie:Équipe cycliste"],
    "de": ["Kategorie:Radsportteam"],
    "it": ["Categoria:Squadre ciclistiche"],
    "es": ["Categoría:Equipos ciclistas"],
    "pt": ["Categoria:Equipas de ciclismo"],
    "no": ["Kategori:Sykkellag"],
    "sv": ["Kategori:Cykellag"],
    "ru": ["Категория:Велосипедные команды"],
    "eu": ["Kategoria:Txirrindularitza taldeak"],
    "ca": ["Categoria:Clubs ciclistes"],
}

KIT_KEYS = re.compile(
    r"^[ \t]*\|[ \t]*(pattern_[a-z_]+\d*|patron_[a-z_áéíóúñ]+\d*|trama_[a-z_áéíóúñ]+\d*|"
    r"body\d*|leftarm\d*|rightarm\d*|shorts\d*|socks\d*|cuerpo\d*|brazoizq\d*|brazoder\d*|"
    r"braçoesquerdo|braçodireito|pantalon|pantalón|calcetines|calcetines\d*|"
    r"kit_image|kitimage|tenue|maillot|maglia|camiseta|trikot|uniforme|equipacion|equipación|"
    r"изображениеформы|изображение|imagen|imagem|immagine|image|bild|foto|bilde|afbeelding|photo|"
    r"geldig|valid|saison|season|sesong|stagione|temporada|disbanded|opgeheven|aufgeloest|"
    r"dissoute|dismessa|распалась|status)[ \t]*=[ \t]*([^\r\n]*)$",
    re.I | re.M,
)
YEAR = re.compile(r"(19|20)\d{2}")
JERSEY_WORDS = re.compile(r"(jersey|maillot|tenue|shirt|tricot|trikot|camiseta|maglia|camisola|\bkit\b)", re.I)
KIT_IMAGE_PARAMS = ("kit_image", "kitimage", "tenue", "изображениеформы", "trikot")
PAGE_IMAGE_PARAMS = (
    "image", "imagen", "imagem", "immagine", "foto", "bild", "bilde", "afbeelding",
    "изображение", "photo",
)
TEAM_EVIDENCE = re.compile(
    r"(?:Infobox\s+(?:Équipe cycliste|cycling team|Radsportteam|Squadra di ciclismo)|"
    r"Ficha de equipo ciclista|Info/Equipa de ciclismo|Squadra di ciclismo|Cykelsportlag|"
    r"Infoboks sykkellag|Велосипедная команда|équipe cycliste|radsportteam|squadra di ciclismo|"
    r"equipo ciclista|equipa de ciclismo|equipe de ciclismo|cykellag|sykkellag|велокоманда|"
    r"txirrindularitza taldea|clubs ciclistes|wielerploeg)",
    re.I,
)
SUBCAT_SKIP = re.compile(
    r"(?:\b(?:19|20)\d{2}\b|\b(?:by year|naar jaar|per anno|por a[nñ]o|par ann[eé]e|nach Saison|"
    r"saison|season|seizoen|stagione|temporada|s[eä]song|сезон|по годам|stub|manager|coach|directeur|"
    r"ploegleider|nazional[ei]|riders?|cyclists?|coureurs?|ciclisti|wielrenners?|radrennfahrer|"
    r"corredores?|kolarze|велогонщики|plantilla|list|lista|lijst|listes)\b|plantilles|"
    r"wielerploegleider|futbol|futbolistes|football|futebol|calcio|fussball|baloncesto|basket|"
    r"handbal|atletes|entrenadors|jugadors|esportistes|sportistes|nadadors|tenistes|rugby|hockey|"
    r"beisbol|voleibol)",
    re.I,
)
SEASON_TITLE = re.compile(
    r"^(?:(?:19|20)\d{2}\s+.+\sseason|Saison\s+\d{4}\b.*|Season\s+\d{4}\b.*|"
    r"\d{4}\s+[^:]+\s(?:saison|season))$",
    re.I,
)
NON_KIT = re.compile(
    r"(champion|maillot.*(belg|fran|ital|esp|neder|wereld|europ)|logo|car\b|bus\b|flag|map\b)", re.I
)

RESULT_FIELDS = [
    "wiki", "page", "team", "season", "sex", "level", "provenance", "pattern",
    "colour", "share", "colour2", "family", "file", "file_date", "licence",
    "artist", "disbanded", "page_url", "confidence", "stored", "image_kind",
]
MANIFEST_FIELDS = [
    "file", "wiki", "page", "team", "season", "provenance", "scope", "licence",
    "stored", "image_kind", "source_page", "image_url", "local_path", "sha1",
    "bytes", "width", "height", "mime", "retrieved",
]
PALETTE_FIELDS = ["file", "rank", "hex", "share", "sat", "light", "image_kind"]
LOG_FIELDS = [
    "wiki", "page", "scope", "provenance", "team", "season", "file",
    "decision", "reason", "licence", "stored", "image_kind", "page_url",
]
IMAGE_EXT = {"JPEG": "jpg", "PNG": "png", "GIF": "gif", "WEBP": "webp"}
KIT_PARAMS_KIND = "kit_params"
SWATCH_RE = re.compile(
    r"\b(swatch|colour swatch|color swatch|flag icon|flags?|colour combination|"
    r"color combination|colour icon|color icon)\b", re.I,
)
PHOTO_RE = re.compile(
    r"\b(photo|photograph|picture|team photo|group photo|in action|riding|"
    r"wearing|podium|training|portrait|squad|line[- ]up|in the peloton|"
    r"race photo|stage photo|at the (?:race|tour|stage)|during (?:the|a) (?:race|tour|stage))\b",
    re.I,
)
DRAWING_RE = re.compile(
    r"\b(jerseys?|kits?|teamkits?|tenues?|shirts?|tricots?|trikots?|camisetas?|camisolas?|"
    r"maglias?|drawings?|illustrations?|graphics?)\b|maillots?", re.I,
)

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


def api_search_url(host: str, query: str, limit: int = 500, offset: int = 0) -> str:
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "0",
        "srlimit": str(min(500, max(1, limit))),
        "format": "json",
        "formatversion": "2",
    }
    if offset:
        params["sroffset"] = str(offset)
    return f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)


FETCH_LOCK = threading.Lock()
FETCH_NEXT = [0.0]
FETCH_SPACING = 0.25


def http_get(url: str, binary: bool = False, attempts: int = 6):
    """Page endpoints only: these answer where api.php is throttled."""
    key = hashlib.sha1(url.encode()).hexdigest()
    cache_path = HTTP / key
    if cache_path.exists():
        return cache_path.read_bytes() if binary else cache_path.read_text(encoding="utf-8", errors="replace")
    delay = 3.0
    for _ in range(attempts):
        with FETCH_LOCK:
            wait = FETCH_NEXT[0] - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            FETCH_NEXT[0] = time.monotonic() + FETCH_SPACING
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            HTTP.mkdir(parents=True, exist_ok=True)
            try:
                cache_path.write_bytes(data)
            except OSError:
                pass
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 503):
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                pause = max(delay, float(retry_after)) if retry_after else delay
            except ValueError:
                pause = delay
            time.sleep(pause)
            delay *= 2
        except (urllib.error.URLError, TimeoutError):
            time.sleep(delay)
            delay *= 1.8
    raise RuntimeError(f"failed: {url}")


def page_cache_path(host: str, title: str) -> Path:
    key = hashlib.sha1(f"{host}|{title}".encode()).hexdigest()
    return PAGE_CACHE / f"{key}.json"


def raw(host: str, title: str) -> str:
    cache = page_cache_path(host, title)
    if cache.exists():
        try:
            return json.loads(cache.read_text(encoding="utf-8")).get("text", "")
        except (ValueError, OSError):
            pass
    url = f"https://{host}/w/index.php?title={urllib.parse.quote(title.replace(' ', '_'))}&action=raw"
    try:
        text = http_get(url)
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(
            json.dumps({"text": text, "pageimage": ""}, ensure_ascii=False), encoding="utf-8"
        )
        return text
    except Exception as exc:  # noqa: BLE001
        print(f"  raw {host} {title}: {exc}", file=sys.stderr)
        return ""


def page_image(host: str, title: str) -> str:
    cache = page_cache_path(host, title)
    if not cache.exists():
        return ""
    try:
        return json.loads(cache.read_text(encoding="utf-8")).get("pageimage", "") or ""
    except (ValueError, OSError):
        return ""


def prefetch_pages(host: str, titles: list[str], chunk_size: int = 25) -> None:
    """Cache article text and lead-image names through the batch API."""
    pending = [t for t in dict.fromkeys(titles) if t and not page_cache_path(host, t).exists()]
    for start in range(0, len(pending), chunk_size):
        chunk = pending[start : start + chunk_size]
        params = {
            "action": "query", "prop": "revisions|pageimages", "rvprop": "content",
            "rvslots": "main", "piprop": "name", "titles": "|".join(chunk),
            "format": "json", "formatversion": "2", "redirects": "1",
        }
        url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
        try:
            doc = json.loads(http_get(url))
        except Exception as exc:  # noqa: BLE001
            print(f"  prefetch {host} batch {start // chunk_size + 1}: {exc}", file=sys.stderr)
            continue
        query = doc.get("query") or {}
        norm = {n.get("from"): n.get("to") for n in query.get("normalized", [])}
        redir = {r.get("from"): r.get("to") for r in query.get("redirects", [])}
        pages = {p.get("title"): p for p in query.get("pages", [])}
        for title in chunk:
            final = norm.get(title, title)
            final = redir.get(final, final)
            page = pages.get(final) or pages.get(title)
            if not page or page.get("missing"):
                continue
            revs = page.get("revisions") or []
            text = ""
            if revs:
                text = revs[0].get("slots", {}).get("main", {}).get("content", "") or ""
            entry = {"text": text, "pageimage": page.get("pageimage", "") or ""}
            for key_title in dict.fromkeys((title, final)):
                path = page_cache_path(host, key_title)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
        print(f"  prefetch {host}: +{len(chunk)} pages ({start + len(chunk)}/{len(pending)})", flush=True)


def _mw_blocks(html: str) -> tuple[str, str]:
    sub_block = ""
    if 'id="mw-subcategories"' in html:
        rest = html.split('id="mw-subcategories"', 1)[1]
        if 'id="mw-pages"' in rest:
            sub_block = rest.split('id="mw-pages"', 1)[0]
        else:
            sub_block = rest.split('id="catlinks"', 1)[0]
    page_block = ""
    if 'id="mw-pages"' in html:
        page_block = html.split('id="mw-pages"', 1)[1].split('id="catlinks"', 1)[0]
    return sub_block, page_block


def _extract_links(blocks: str) -> tuple[list[str], list[str]]:
    articles: list[str] = []
    subcats: list[str] = []
    for href in re.findall(r'href="/wiki/([^"#?]+)"', blocks):
        title = urllib.parse.unquote(href).replace("_", " ")
        if ":" in title:
            ns, rest = title.split(":", 1)
            if ns in ("Category", "Categorie", "Catégorie", "Categoría", "Kategorie"):
                subcats.append(f"{ns}:{rest}")
            continue
        if title.startswith((
            "Special", "Help", "File", "Template", "Portal", "Wikipedia",
            "Bestand", "Sjabloon", "Overleg", "Gebruiker", "Speciaal", "Portaal",
        )):
            continue
        articles.append(title)
    return list(dict.fromkeys(articles)), list(dict.fromkeys(subcats))


def page_links(host: str, page: str) -> tuple[list[str], list[str]]:
    """Return (article titles, subcategory titles) from a rendered category page."""
    url = f"https://{host}/wiki/{urllib.parse.quote(page.replace(' ', '_'))}"
    try:
        html = http_get(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  page {host} {page}: {exc}", file=sys.stderr)
        return [], []
    sub_block, page_block = _mw_blocks(html)
    return _extract_links(sub_block + page_block)


def category_files(host: str, category: str) -> list[str]:
    """File: titles listed on a category page (Commons kit patterns live here)."""
    url = f"https://{host}/wiki/{urllib.parse.quote(category.replace(' ', '_'))}"
    try:
        html = http_get(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  files {host} {category}: {exc}", file=sys.stderr)
        return []
    _, page_block = _mw_blocks(html)
    out: list[str] = []
    for href in re.findall(r'href="/wiki/([^"#?]+)"', page_block):
        title = urllib.parse.unquote(href).replace("_", " ")
        if title.startswith("File:") and title.lower().endswith((".png", ".svg", ".jpg", ".jpeg")):
            out.append(title)
    return list(dict.fromkeys(out))


def category_members(host: str, category: str) -> list[dict]:
    out: list[dict] = []
    cont: dict[str, str] = {}
    for _ in range(20):
        params = {
            "action": "query", "list": "categorymembers", "cmtitle": category,
            "cmtype": "page|subcat", "cmlimit": "500", "format": "json",
            "formatversion": "2", **cont,
        }
        url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
        doc = json.loads(http_get(url))
        out.extend(doc.get("query", {}).get("categorymembers", []))
        if "continue" in doc:
            cont = doc["continue"]
        else:
            break
    return out


def category_tree(host: str, category: str, depth: int = 3, cap: int = 2500) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    queue = [(category, 0)]
    while queue and len(out) < cap:
        cat, level = queue.pop(0)
        if cat in seen or level > depth:
            continue
        if cat != category and SUBCAT_SKIP.search(cat.split(":", 1)[-1]):
            continue
        seen.add(cat)
        members = category_members(host, cat)
        arts = [m["title"] for m in members if m.get("ns") == 0]
        subs = [m["title"] for m in members if m.get("ns") == 14]
        out.extend(arts)
        for sub in subs:
            if sub not in seen:
                queue.append((sub, level + 1))
        print(f"  {host} {cat}: {len(arts)} articles, {len(subs)} subcats", flush=True)
    return list(dict.fromkeys(out))[:cap]


def search_pages(host: str, query: str, limit: int = 500) -> list[str]:
    out: list[str] = []
    offset = 0
    while len(out) < limit:
        url = api_search_url(host, query, min(500, limit - len(out)), offset)
        doc = json.loads(http_get(url))
        hits = doc.get("query", {}).get("search", [])
        out.extend(h["title"] for h in hits if h.get("title"))
        cont = doc.get("continue") or {}
        if not cont.get("sroffset") or not hits:
            break
        offset = int(cont["sroffset"])
    return list(dict.fromkeys(out))[:limit]


def search_kitimage_pages(
    host: str = "en.wikipedia.org", query: str = KITIMAGE_QUERY, limit: int = 500
) -> list[str]:
    return search_pages(host, query, limit)


def is_season_title(title: str) -> bool:
    return bool(SEASON_TITLE.match(title.strip()))


def keep_team_article(title: str) -> bool:
    if is_season_title(title) or re.search(r"/\d{4}$", title):
        return False
    if re.search(r"^(List of|Lists of|Liste|Lista|Llista|Lijst van|Lijsten van|Список|Участники)\b", title, re.I):
        return False
    if re.match(r"^(UCI|Hoofdpagina|Alles|Wielrennen|Kenmerk|Onderwerp|Portaal|Wikipedia|Catégorie|Categoria|Categoría|Kategorie)\b", title):
        return False
    if title.strip() in ("Wielerploeg", "Radsportteam", "Squadre ciclistiche"):
        return False
    return True


def discover_team_articles(wikis: list[str], team_limit: int = 0) -> list[tuple[str, str]]:
    """Find team articles: en kit_image search + nl category tree (plus search)."""
    found: list[tuple[str, str]] = []
    for wiki in wikis:
        host = f"{wiki}.wikipedia.org"
        if wiki == "en":
            titles = search_pages(host, KIT_IMAGE_QUERY, 1000)
        elif wiki == "nl":
            raw_titles: list[str] = []
            for cat in CATEGORIES.get(wiki, []):
                raw_titles.extend(category_tree(host, cat, depth=3, cap=3000))
            try:
                raw_titles.extend(search_pages(host, KITIMAGE_NONEMPTY_QUERY, 500))
            except Exception as exc:  # noqa: BLE001
                print(f"  search {host}: {exc}", file=sys.stderr)
            titles = []
            seen: set[str] = set()
            for title in raw_titles:
                key = title.lower()
                if key in seen or not keep_team_article(title):
                    continue
                seen.add(key)
                titles.append(title)
        else:
            raw_titles = []
            for cat in CATEGORIES.get(wiki, []):
                raw_titles.extend(category_tree(host, cat, depth=3, cap=3000))
            titles = []
            seen = set()
            for title in raw_titles:
                key = title.lower()
                if key in seen or not keep_team_article(title):
                    continue
                seen.add(key)
                titles.append(title)
        titles = [t for t in titles if keep_team_article(t)]
        if team_limit:
            titles = titles[:team_limit]
        print(f"{wiki}: {len(titles)} team articles", flush=True)
        found.extend((host, t) for t in titles)
    return found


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
        (r"\bcc[- ]?zero\b|\bcc0\b", "CC0"),
        (r"cc[- ]by[- ]sa", "CC BY-SA"),
        (r"cc[- ]by", "CC BY"),
        (r"\bpd[- ]|public domain", "Public domain"),
        (r"gfdl|gnu free documentation", "GFDL"),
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


def classify_image(
    file_title: str, page_text: str, ph: list[tuple[str, float]] | None = None,
    field_hint: str = "",
) -> str:
    """Classify an image from file-page evidence, then a measured fallback."""
    title = file_title.lower()
    text = page_text or ""
    desc = _field(text, ("description", "desc")) .lower()
    cats = " ".join(
        re.findall(
            r"\[\[(?:Category|Categorie|Catégorie|Categoría|Categoria|Kategorie|Категория):([^\]|]+)",
            text, re.I,
        )
    ).lower()
    evidence = f"{title} {desc} {cats}"

    if SWATCH_RE.search(evidence) or title.split(":", 1)[-1].startswith("600px"):
        return "colour_swatch"
    if PHOTO_RE.search(evidence):
        return "photograph"
    if DRAWING_RE.search(evidence):
        return "flat_jersey_drawing"
    if ph:
        top = ph[0][1]
        strong = sum(1 for _, share in ph if share >= 0.05)
        if top >= 0.75 and strong <= 2:
            return "colour_swatch"
    if field_hint in (("page-photo", "pageimage", *PAGE_IMAGE_PARAMS)):
        return "photograph"
    return "other"


def stored_status(licence: str) -> str:
    low = (licence or "").lower()
    if "fair" in low or "non-free" in low:
        return "fair-use-analysis-only"
    if FREE.search(licence or ""):
        return "free"
    return "private-analysis-only"


def manifest_key(row: dict) -> tuple:
    return (row.get("page", ""), row.get("provenance", ""), row.get("sha1", ""))


def upsert_rows(rows: list[dict], row: dict, fields: list[str], key_fn) -> list[dict]:
    clean = {k: row.get(k, "") for k in fields}
    key = key_fn(clean)
    for i, existing in enumerate(rows):
        if key_fn(existing) == key:
            rows[i] = clean
            return rows
    rows.append(clean)
    return rows


def store_image(
    data: bytes,
    file_title: str,
    *,
    wiki: str,
    page: str,
    team: str,
    season: str,
    provenance: str,
    scope: str,
    licence: str,
    image_url: str,
    source_page: str,
    image_kind: str,
) -> dict:
    """Save one image in the gitignored private store and return its manifest row."""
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
    return {
        "file": file_title, "wiki": wiki, "page": page, "team": team, "season": season,
        "provenance": provenance, "scope": scope, "licence": licence or "unknown",
        "stored": stored_status(licence), "image_kind": image_kind,
        "source_page": source_page, "image_url": image_url,
        "local_path": str(path.relative_to(ROOT)), "sha1": digest, "bytes": len(data),
        "width": width, "height": height, "mime": mime, "retrieved": date.today().isoformat(),
    }


def palette_rows_for(file_title: str, ph: list[tuple[str, float]], image_kind: str) -> list[dict]:
    rows: list[dict] = []
    for rank, (hexv, share) in enumerate(ph, 1):
        sat, light = hsl(hexv)
        rows.append({
            "file": file_title, "rank": rank, "hex": hexv, "share": share,
            "sat": sat, "light": light, "image_kind": image_kind,
        })
    return rows


def process_candidate(job: dict) -> dict:
    """Fetch, measure and store one image candidate (runs in a worker thread)."""
    host = job["host"]
    fname = job["fname"]
    provenance = job["provenance"]
    field = job["field"]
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
    try:
        data = http_get(image_url, binary=True)
        ph = palette(data, max_colours=8)
        if not ph:
            raise ValueError("palette empty")
        hint = "pageimage" if field == "pageimage" else (provenance if provenance == "page-photo" else "")
        image_kind = classify_image(resolved_title, pinfo.get("text", ""), ph, field_hint=hint)
        stored = store_image(
            data, resolved_title, wiki=job["wiki"], page=job["title"], team=job["team"],
            season=job["season"], provenance=provenance, scope=job["scope"], licence=licence,
            image_url=image_url, source_page=source_page, image_kind=image_kind,
        )
        return {
            "ok": True, "photo": photo, "resolved_title": resolved_title, "stored": stored,
            "ph": ph, "pinfo": pinfo, "licence": licence, "image_kind": image_kind,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False, "photo": photo, "licence": licence,
            "err": f"{type(exc).__name__}: {exc}"[:240],
        }


def team_from_title(title: str) -> str:
    team = re.sub(r"^\d{4}\s+", "", title).strip()
    team = re.sub(r"\s+season$", "", team, flags=re.I).strip()
    team = re.sub(r"\s*\((?:men's|women's) team\)\s*$", "", team, flags=re.I).strip()
    return team or title


def first_param(params: dict[str, str], names: tuple[str, ...]) -> tuple[str, str]:
    for name in names:
        value = (params.get(name) or "").strip()
        if value:
            return name, value
    return "", ""


NS_IMAGE = (
    r"(?:File|Image|Fichier|Archivo|Datei|Bestand|Immagine|Imagem|Imatge|Irudi|Afbeelding|"
    r"Bild|Bilde|Файл|Изображение|Ficheiro|Fitxategi|Fitxer)"
)


def kitimage_name(value: str) -> str:
    value = value or ""
    pattern = (
        r"(?:\[\[\s*" + NS_IMAGE + r"\s*:\s*|" + NS_IMAGE + r"\s*:\s*)?"
        r"([^|\[\]\n{}:]+?\.(?:jpg|jpeg|png|webp|gif|svg|tif|tiff))"
    )
    m = re.search(pattern, value, re.I)
    if not m:
        return ""
    name = urllib.parse.unquote(m.group(1).strip()).replace("_", " ")
    return re.sub(
        r"^" + NS_IMAGE + r"\s*:\s*", "", name, flags=re.I,
    ).strip()


def parse(text: str, title: str) -> dict:
    params: dict[str, str] = {}
    for m in KIT_KEYS.finditer(text):
        key = m.group(1).lower()
        value = m.group(2).strip()
        if key not in params or (not params[key] and value):
            params[key] = value
    if "kitimage" in params and "kit_image" not in params:
        params["kit_image"] = params["kitimage"]
    if "изображениеформы" in params and "kit_image" not in params:
        params["kit_image"] = params["изображениеформы"]
    cats = [
        c[1] for c in re.findall(
            r"\[\[(Category|Categorie|Catégorie|Categoría|Categoria|Kategorie|Категория):([^\]|]+)",
            text, re.I,
        )
    ]
    blob = (" ".join(cats) + " " + title).lower()
    if not cats:
        blob += " " + text[:1200].lower()
    status = (params.get("status", "") + " " + " ".join(cats[:6])).lower()
    sex = "women" if re.search(
        r"women|vrouw|vrouwen|f[ée]min|femme|frau|femminile|femenin|femenino|feminina|женск|emakume",
        blob + " " + status,
    ) else "men"
    if re.search(r"worldteam|world tour|worldtour|uci worldteam|world team", blob + " " + status):
        level = "world"
    elif re.search(r"proteam|pro team|professional continental|pro series|proseries|continentale pro", blob + " " + status):
        level = "pro"
    elif re.search(r"continental|continentale|continente|континент", blob + " " + status):
        level = "continental"
    else:
        level = "unknown"
    return {"params": params, "sex": sex, "level": level}


def roster_and_results(text: str) -> dict:
    """Count linked names in roster and palmarès/victory sections (heuristic)."""
    roster_heading = re.compile(
        r"\b(effectif|kader|squad|team roster|roster|rosa|formazione|organico|plantilla|plantel|"
        r"elenco|equipa|equipe|sk[łl]ad|tropp|laguppställning|состав|sestava|team|joueurs|"
        r"fahrer|rider|cyclistes?|renners|rytter(?:e|ne)?|mannschaft|taldea?k?|txirrindulariak|"
        r"stallet|stall|composici[oó] de l'equip)\b",
        re.I,
    )
    results_heading = re.compile(
        r"(palmar[eèé]s|palmaresa|victoires?|victorias?|vict[oò]ries?|victories?|vittori[ae]|"
        r"triomfs?|erfolge|segrar|побед|wyniki|overwinningen|seire|seiere|resultados|resultats|"
        r"results|resultater|principales?|principais?|principals?|ema[itz]a nagusiak|"
        r"major wins?)",
        re.I,
    )
    roster_section = False
    results_section = False
    roster_links: set[str] = set()
    results_links: set[str] = set()
    heading = re.compile(r"^(={1,6})\s*(.*?)\s*\1\s*$", re.M)
    text = text or ""
    matches = list(heading.finditer(text))
    for idx, m in enumerate(matches):
        title = m.group(2).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end]
        links = set()
        for target in re.findall(r"\[\[([^\]#|]+)(?:\|[^\]]*)?\]\]", body):
            target = target.strip()
            if not target or ":" in target:
                continue
            links.add(target.replace("_", " "))
        if roster_heading.search(title):
            roster_section = True
            roster_links |= links
        if results_heading.search(title):
            results_section = True
            results_links |= links
    for m in re.finditer(r"\{\{[^{}]*rytter[^{}]*navn\s*=\s*\[\[([^\]|#]+)", text, re.I):
        roster_section = True
        roster_links.add(m.group(1).strip().replace("_", " "))
    return {
        "roster_section": "yes" if roster_section else "no",
        "roster_links": len(roster_links),
        "results_section": "yes" if results_section else "no",
        "results_links": len(results_links),
    }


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
    ap.add_argument("--wikis", default="en,nl,fr,de,it,es,pt,no,sv,ru,eu,ca")
    ap.add_argument("--max-articles", type=int, default=500)
    ap.add_argument("--team-limit", type=int, default=0, help="cap team articles per wiki (0 = all)")
    ap.add_argument("--out", default=str(IMG_OUT.relative_to(ROOT)))
    ap.add_argument("--palettes-out", default=str(PAL_OUT.relative_to(ROOT)))
    ap.add_argument("--log-out", default=str(LOG_OUT.relative_to(ROOT)))
    ap.add_argument("--pages-out", default=str(PAGES_OUT.relative_to(ROOT)))
    ap.add_argument("--seasons", action="store_true", help="include en.wikipedia team-season pages that set kitimage")
    ap.add_argument("--teams", action="store_true", help="include team articles on every wiki in --wikis (kit images, photos and kit parameters)")
    ap.add_argument("--fresh", action="store_true", help="replace existing outputs instead of merging")
    ap.add_argument("--season-query", default=KITIMAGE_QUERY)
    ap.add_argument("--pages", nargs="*", default=None, help="specific article titles to crawl")
    ap.add_argument("--wiki-host", default="en.wikipedia.org", help="wiki host for --pages")
    args = ap.parse_args()

    HTTP.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)

    articles: list[tuple[str, str, str]] = []
    seen_articles: set[tuple[str, str]] = set()

    def add_article(host: str, title: str, scope: str) -> None:
        key = (host.lower(), title.lower())
        if key in seen_articles:
            return
        seen_articles.add(key)
        articles.append((host, title, scope))

    if args.pages:
        host = args.wiki_host
        for title in args.pages:
            add_article(host, title, "team-season" if is_season_title(title) else "team")
    elif args.seasons or args.teams:
        if args.seasons:
            titles = search_kitimage_pages("en.wikipedia.org", args.season_query, args.max_articles)
            print(f"search {args.season_query!r}: {len(titles)} team-season articles", flush=True)
            for title in titles:
                add_article("en.wikipedia.org", title, "team-season")
        if args.teams:
            for host, title in discover_team_articles(args.wikis.split(","), args.team_limit):
                add_article(host, title, "team")
    else:
        wikis = args.wikis.split(",")
        per_wiki = max(1, args.max_articles // len(wikis))
        for wiki in wikis:
            host = f"{wiki}.wikipedia.org"
            found: list[str] = []
            seen: set[str] = set()
            for cat in CATEGORIES.get(wiki, []):
                for title in category_tree(host, cat):
                    key = title.lower()
                    if key in seen:
                        continue
                    seen.add(key)
                    found.append(title)
            print(f"{wiki}: {len(found)} articles, taking {min(per_wiki, len(found))}", flush=True)
            for title in found[:per_wiki]:
                add_article(host, title, "team-season" if is_season_title(title) else "team")

    articles.sort(key=lambda item: (item[0], item[1].lower()))
    print(f"articles to crawl: {len(articles)}", flush=True)
    by_host: dict[str, list[str]] = {}
    for host, title, _ in articles:
        by_host.setdefault(host, []).append(title)
    for host, titles in sorted(by_host.items()):
        print(f"prefetch {host}: {len(titles)} page texts", flush=True)
        prefetch_pages(host, titles)
    file_titles: dict[str, set[str]] = defaultdict(set)
    for host, title, scope in articles:
        text = raw(host, title)
        if not text:
            continue
        wiki = host.split(".")[0]
        if scope == "team" and wiki not in ("en", "nl") and not TEAM_EVIDENCE.search(text[:8000]):
            continue
        params = parse(text, title)["params"]
        kit_field, kit_value = first_param(params, KIT_IMAGE_PARAMS)
        vals = [kit_value] + [params.get(f, "") for f in PAGE_IMAGE_PARAMS if f != kit_field]
        if not any((v or "").strip() for v in vals):
            pi = page_image(host, title)
            if pi:
                vals.append(pi)
        for val in vals:
            fname = kitimage_name(val)
            if fname:
                file_titles[host].add(f"File:{fname}")
                file_titles["commons.wikimedia.org"].add(f"File:{fname}")
    for host, titles in sorted(file_titles.items()):
        print(f"prefetch files {host}: {len(titles)}", flush=True)
        prefetch_pages(host, sorted(titles), chunk_size=30)

    results: list[dict] = []
    palette_rows: list[dict] = []
    log_rows: list[dict] = []
    manifest_rows: list[dict] = []
    team_page_rows: list[dict] = []
    failures: list[str] = []
    skipped: list[str] = []
    page_failures: list[str] = []
    article_errors = 0
    filtered_nonteam = 0
    executor = ThreadPoolExecutor(max_workers=4)
    pending: list[tuple] = []
    candidate_total = len(articles)

    for i, (host, title, scope) in enumerate(articles, 1):
        wiki = host.split(".")[0]
        season_page = scope == "team-season" or is_season_title(title)
        team = team_from_title(title) if season_page else title
        page_url = f"https://{host}/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        text = raw(host, title)
        if not text:
            article_errors += 1
            msg = "article fetch failed (empty response or HTTP error)"
            page_failures.append(f"{host} {title}: {msg}")
            log_rows.append({
                "wiki": wiki, "page": title, "scope": scope, "provenance": "article",
                "team": team, "season": "", "file": "", "decision": "failed",
                "reason": msg, "licence": "", "stored": "", "image_kind": "", "page_url": page_url,
            })
            print(f"  [{i}/{len(articles)}] {title}: article fetch failed", flush=True)
            continue
        if scope == "team" and wiki not in ("en", "nl") and not TEAM_EVIDENCE.search(text[:8000]):
            filtered_nonteam += 1
            continue
        p = parse(text, title)
        params = p["params"]

        pattern, _ = first_param(
            params, ("pattern_b1", "pattern_b", "patron_c", "patron_cuerpo", "trama_cuerpo")
        )
        body = first_param(params, ("body1", "body", "cuerpo", "color_cuerpo"))[1].lstrip("#")
        arms = [
            first_param(params, ("leftarm1", "leftarm", "brazoizq", "braçoesquerdo"))[1].lstrip("#"),
            first_param(params, ("rightarm1", "rightarm", "brazoder", "braçodireito"))[1].lstrip("#"),
        ]
        shorts = first_param(params, ("shorts1", "shorts", "pantalon", "pantalón"))[1].lstrip("#")
        season = ""
        season_conf = "low"
        for candidate in (
            pattern, params.get("geldig", ""), params.get("valid", ""), params.get("saison", ""),
            params.get("season", ""), params.get("sesong", ""), params.get("stagione", ""),
            params.get("temporada", ""), title,
        ):
            yr = YEAR.search(candidate or "")
            if yr:
                season = yr.group(0)
                if season_page and candidate == title:
                    season_conf = "medium"
                else:
                    season_conf = "high" if (pattern and candidate == pattern) else "medium"
                break
        tri = (params.get("disbanded") or params.get("opgeheven") or params.get("aufgeloest")
               or params.get("dissoute") or params.get("dismessa") or params.get("распалась") or "")
        disbanded = YEAR.search(tri).group(0) if YEAR.search(tri) else ""

        # ---- kit parameters (template hex values only) ----
        hexes: list[tuple[str, float]] = []
        for h in (body, *arms, shorts):
            if re.fullmatch(r"[0-9a-fA-F]{3,6}", h or ""):
                hexes.append((f"#{h}", 0.08))
        has_kit_params = bool(hexes and not season_page)
        if has_kit_params:
            total = sum(s for _, s in hexes) or 1
            hexes = [(h, s / total) for h, s in hexes]
            top = max(hexes, key=lambda q: q[1])
            results.append({
                "wiki": wiki, "page": title, "team": team, "season": season,
                "sex": p["sex"], "level": p["level"], "provenance": "kit-params",
                "pattern": pattern, "colour": top[0], "share": round(top[1], 3),
                "colour2": hexes[1][0] if len(hexes) > 1 else "",
                "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
                "file": "", "file_date": "", "licence": "", "artist": "",
                "disbanded": disbanded, "page_url": page_url,
                "confidence": "medium", "stored": "", "image_kind": KIT_PARAMS_KIND,
            })

        # ---- image candidates: kit image, infobox photos, and lead page image ----
        kit_field, kit_value = first_param(params, KIT_IMAGE_PARAMS)
        candidate_specs: list[dict] = []
        if kit_value.strip():
            fname = kitimage_name(kit_value)
            if not fname:
                err = "unparseable kit image file name"
                failures.append(f"{title}: {kit_value[:80]} ({err})")
                log_rows.append({
                    "wiki": wiki, "page": title, "scope": scope, "provenance": "jersey-photo",
                    "team": team, "season": season, "file": kit_value.strip()[:160],
                    "decision": "failed", "reason": err, "licence": "", "stored": "",
                    "image_kind": "", "page_url": page_url,
                })
                print(f"  [{i}/{len(articles)}] {title}: failed ({err})", flush=True)
            else:
                candidate_specs.append({
                    "fname": fname, "provenance": "jersey-photo", "field": kit_field,
                })
        for field in PAGE_IMAGE_PARAMS:
            val = (params.get(field) or "").strip()
            if not val or field == kit_field:
                continue
            fname = kitimage_name(val)
            if not fname:
                continue
            if any(c["fname"].lower() == fname.lower() for c in candidate_specs):
                continue
            candidate_specs.append({"fname": fname, "provenance": "page-photo", "field": field})
        if not candidate_specs and not kit_value.strip():
            pi = page_image(host, title)
            if pi:
                fname = kitimage_name(pi)
                if fname:
                    candidate_specs.append({
                        "fname": fname, "provenance": "page-photo", "field": "pageimage",
                    })
        if not candidate_specs:
            if kit_value.strip():
                pass
            else:
                commented = re.search(r"<!--(.*?)-->", text, re.S)
                cfile = ""
                if commented and re.search(r"kit_?image\s*=", commented.group(1), re.I):
                    cval = re.search(r"kit_?image\s*=\s*([^|\n]+)", commented.group(1), re.I)
                    cfile = kitimage_name(cval.group(1)) if cval else ""
                if cfile:
                    reason = "commented out in wikitext; not an active kit_image"
                    skipped.append(f"{title}: {cfile} ({reason})")
                    log_rows.append({
                        "wiki": wiki, "page": title, "scope": scope, "provenance": "jersey-photo",
                        "team": team, "season": season, "file": cfile, "decision": "skipped",
                        "reason": reason, "licence": "", "stored": "", "image_kind": "", "page_url": page_url,
                    })
                    print(f"  [{i}/{len(articles)}] {title}: skipped ({reason})", flush=True)
                else:
                    print(f"  [{i}/{len(articles)}] {title}: no photo", flush=True)

        for spec in candidate_specs:
            job = {
                "host": host, "wiki": wiki, "title": title, "scope": scope, "team": team,
                "season": season, "disbanded": disbanded, "page_url": page_url,
                "sex": p["sex"], "level": p["level"], "season_page": season_page,
                "fname": spec["fname"], "provenance": spec["provenance"], "field": spec["field"],
                "index": i, "total": len(articles),
            }
            pending.append((executor.submit(process_candidate, job), job))

        rr = roster_and_results(text)
        team_page_rows.append({
            "wiki": wiki, "page": title, "scope": scope, "team": title,
            "has_kit_image": "yes" if any(c["provenance"] == "jersey-photo" for c in candidate_specs) else "no",
            "has_photo": "yes" if any(c["provenance"] == "page-photo" for c in candidate_specs) else "no",
            "has_kit_params": "yes" if has_kit_params else "no",
            **rr, "page_url": page_url,
        })

    executor.shutdown(wait=True)
    for fut, job in pending:
        outcome = fut.result()
        wiki = job["wiki"]
        title = job["title"]
        host = job["host"]
        scope = job["scope"]
        team = job["team"]
        season = job["season"]
        disbanded = job["disbanded"]
        page_url = job["page_url"]
        provenance = job["provenance"]
        if not outcome["ok"]:
            err = outcome["err"]
            photo = outcome["photo"]
            licence = outcome["licence"]
            failures.append(f"{photo} ({title}): {err}")
            log_rows.append({
                "wiki": wiki, "page": title, "scope": scope, "provenance": provenance,
                "team": team, "season": season, "file": photo, "decision": "failed",
                "reason": err, "licence": licence, "stored": "", "image_kind": "", "page_url": page_url,
            })
            print(f"  [{job['index']}/{job['total']}] {title}: failed ({err})", flush=True)
            continue
        stored = outcome["stored"]
        ph = outcome["ph"]
        pinfo = outcome["pinfo"]
        licence = outcome["licence"]
        image_kind = outcome["image_kind"]
        resolved_title = outcome["resolved_title"]
        manifest_rows = upsert_rows(manifest_rows, stored, MANIFEST_FIELDS, manifest_key)
        palette_rows.extend(palette_rows_for(resolved_title, ph, image_kind))
        top = ph[0]
        results.append({
            "wiki": wiki, "page": title, "team": team, "season": season, "sex": job["sex"],
            "level": job["level"], "provenance": provenance, "pattern": "",
            "colour": top[0], "share": round(top[1], 3),
            "colour2": ph[1][0] if len(ph) > 1 else "",
            "family": "mixed" if top[1] < 0.35 else family_of(top[0]),
            "file": resolved_title, "file_date": pinfo.get("file_date", ""),
            "licence": licence, "artist": pinfo.get("author", ""), "disbanded": disbanded,
            "page_url": page_url, "confidence": "medium" if job["season_page"] else "low",
            "stored": stored["stored"], "image_kind": image_kind,
        })
        log_rows.append({
            "wiki": wiki, "page": title, "scope": scope, "provenance": provenance,
            "team": team, "season": season, "file": resolved_title, "decision": "stored",
            "reason": "", "licence": licence, "stored": stored["stored"],
            "image_kind": image_kind, "page_url": page_url,
        })
        print(
            f"  [{job['index']}/{job['total']}] {title}: {stored['stored']} | {image_kind} | {licence or 'unknown'}",
            flush=True,
        )

    # ---- merge or rebuild outputs ----
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.fresh or not out.exists():
        merged: list[dict] = []
    else:
        with out.open(encoding="utf-8", newline="") as fh:
            merged = [
                {k: r.get(k, "") for k in RESULT_FIELDS}
                for r in csv.DictReader(fh)
            ]
    new_keys = {(r["wiki"], r["page"], r["provenance"]) for r in results}
    merged = [
        r for r in merged
        if (r.get("wiki", ""), r.get("page", ""), r.get("provenance", "")) not in new_keys
    ]
    merged.extend({k: r.get(k, "") for k in RESULT_FIELDS} for r in results)
    merged.sort(key=lambda r: (r["team"].lower(), r["season"], r["provenance"], r["page"].lower()))
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RESULT_FIELDS)
        w.writeheader()
        w.writerows(merged)

    pal_out = ROOT / args.palettes_out
    pal_out.parent.mkdir(parents=True, exist_ok=True)
    if args.fresh or not pal_out.exists():
        merged_pal: list[dict] = []
    else:
        with pal_out.open(encoding="utf-8", newline="") as fh:
            merged_pal = [{k: r.get(k, "") for k in PALETTE_FIELDS} for r in csv.DictReader(fh)]
    pal_files = {r["file"] for r in palette_rows}
    merged_pal = [r for r in merged_pal if r.get("file", "") not in pal_files]
    merged_pal.extend({k: r.get(k, "") for k in PALETTE_FIELDS} for r in palette_rows)
    dedup_pal: dict[tuple[str, str], dict] = {}
    for row in merged_pal:
        dedup_pal[(row.get("file", ""), row.get("rank", ""))] = row
    merged_pal = list(dedup_pal.values())
    merged_pal.sort(key=lambda r: (r["file"].lower(), int(r["rank"] or 0)))
    with pal_out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=PALETTE_FIELDS)
        w.writeheader()
        w.writerows(merged_pal)

    log_out = ROOT / args.log_out
    log_out.parent.mkdir(parents=True, exist_ok=True)
    if args.fresh or not log_out.exists():
        merged_log: list[dict] = []
    else:
        with log_out.open(encoding="utf-8", newline="") as fh:
            merged_log = [{k: r.get(k, "") for k in LOG_FIELDS} for r in csv.DictReader(fh)]
    log_keys = {(r["wiki"], r["page"], r["scope"], r["file"], r["decision"]) for r in log_rows}
    merged_log = [
        r for r in merged_log
        if (r.get("wiki", ""), r.get("page", ""), r.get("scope", ""), r.get("file", ""), r.get("decision", ""))
        not in log_keys
    ]
    merged_log.extend({k: r.get(k, "") for k in LOG_FIELDS} for r in log_rows)
    merged_log.sort(key=lambda r: (r["page"].lower(), r["file"].lower(), r["decision"]))
    with log_out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        w.writeheader()
        w.writerows(merged_log)

    is_default = (
        out.resolve() == IMG_OUT.resolve() and pal_out.resolve() == PAL_OUT.resolve()
        and log_out.resolve() == LOG_OUT.resolve()
    )
    if args.fresh or not MANIFEST.exists():
        merged_manifest: list[dict] = []
    else:
        with MANIFEST.open(encoding="utf-8", newline="") as fh:
            merged_manifest = [{k: r.get(k, "") for k in MANIFEST_FIELDS} for r in csv.DictReader(fh)]
    for row in manifest_rows:
        merged_manifest = upsert_rows(merged_manifest, row, MANIFEST_FIELDS, manifest_key)
    merged_manifest.sort(key=lambda r: (r["scope"], r["page"].lower(), r["file"].lower(), r["sha1"]))
    if is_default:
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        with MANIFEST.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS)
            w.writeheader()
            w.writerows(merged_manifest)

    if args.fresh and is_default:
        # Keep the private store to exactly the files the fresh manifest references.
        referenced = {(ROOT / r["local_path"]).resolve() for r in merged_manifest if r.get("local_path")}
        for path in IMAGES.glob("*"):
            if path.is_file() and path.resolve() not in referenced:
                path.unlink()

    # ---- multilingual team-page inventory ----
    pages_out = ROOT / args.pages_out
    pages_out.parent.mkdir(parents=True, exist_ok=True)
    if args.fresh or not pages_out.exists():
        merged_pages: list[dict] = []
    else:
        with pages_out.open(encoding="utf-8", newline="") as fh:
            merged_pages = [{k: r.get(k, "") for k in TEAM_PAGE_FIELDS} for r in csv.DictReader(fh)]
    page_keys = {(r["wiki"], r["page"]) for r in team_page_rows}
    merged_pages = [
        r for r in merged_pages if (r.get("wiki", ""), r.get("page", "")) not in page_keys
    ]
    merged_pages.extend({k: r.get(k, "") for k in TEAM_PAGE_FIELDS} for r in team_page_rows)
    merged_pages.sort(key=lambda r: (r["wiki"], r["page"].lower()))
    with pages_out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TEAM_PAGE_FIELDS)
        w.writeheader()
        w.writerows(merged_pages)

    # ---- metadata ----
    stored_manifest = [r for r in merged_manifest if r.get("sha1")]
    scope_counts = Counter(r.get("scope", "") for r in stored_manifest)
    photo_provenance = ("jersey-photo", "page-photo")
    photo_rows = [r for r in results if r.get("provenance") in photo_provenance]
    kind_counts = Counter(r.get("image_kind", "") for r in photo_rows)
    pal_kind_counts = Counter(r.get("image_kind", "") for r in merged_pal)
    decision_counts = Counter(r.get("decision", "") for r in merged_log)
    fail_count = decision_counts.get("failed", 0)
    unresolved_errors = len(page_failures) + sum(
        1 for r in merged_log
        if not r.get("decision") or (r.get("decision") in ("failed", "skipped") and not r.get("reason"))
    )
    season_rows = [r for r in photo_rows if is_season_title(r.get("page", ""))]
    team_rows = [r for r in photo_rows if not is_season_title(r.get("page", ""))]
    param_rows = [r for r in results if r.get("provenance") == "kit-params"]
    wiki_letters = sorted({h.split(".")[0] for h, _, _ in articles})
    inputs = [
        {"id": "SRC-055", "path": api_search_url("en.wikipedia.org", KITIMAGE_QUERY, 500)},
        {"id": "SRC-056", "path": api_search_url("en.wikipedia.org", KIT_IMAGE_QUERY, 500)},
    ]
    for wiki in wiki_letters:
        for cat in CATEGORIES.get(wiki, []):
            inputs.append({
                "id": "SRC-057",
                "path": f"https://{wiki}.wikipedia.org/wiki/" + urllib.parse.quote(cat.replace(" ", "_")),
            })
    articles_by_wiki = dict(sorted(Counter(h.split(".")[0] for h, _, _ in articles).items()))
    team_by_wiki = dict(sorted(Counter(h.split(".")[0] for h, _, s in articles if s == "team").items()))
    coverage = {
        "articles": len(articles),
        "team_season_articles": sum(1 for _, _, s in articles if s == "team-season"),
        "team_articles": sum(1 for _, _, s in articles if s == "team"),
        "wikis": wiki_letters,
        "articles_by_wiki": articles_by_wiki,
        "team_articles_by_wiki": team_by_wiki,
        "filtered_nonteam_articles": filtered_nonteam,
        "stored_images": len(stored_manifest),
        "stored_files": len({r.get("sha1", "") for r in stored_manifest}),
        "season_images": scope_counts.get("team-season", 0),
        "team_images": scope_counts.get("team", 0),
        "failed_candidates": fail_count,
        "skipped_candidates": decision_counts.get("skipped", 0),
        "unresolved_errors": unresolved_errors,
        "article_errors": len(page_failures),
        "season_image_rows": len(season_rows),
        "team_image_rows": len(team_rows),
        "kit_param_rows": len(param_rows),
        "image_kinds": dict(kind_counts),
        "provenance": dict(Counter(r.get("provenance", "") for r in photo_rows)),
        "team_page_rows": len(merged_pages),
    }
    if is_default:
        write_meta(
            out, out.with_name("wiki-kit-images.meta.json"),
            {
                "id": "DT-113",
                "name": "Wikipedia team kit colours (measurements only)",
                "path": args.out,
                "recipe": "scripts/wiki_kit_crawl.py",
                "inputs": inputs,
                "generated": date.today().isoformat(),
                "licence": "Measurements only; source article text CC BY-SA 4.0; images per file (free or fair-use, not redistributed)",
                "rules": [
                    "images, including photographs and non-CC/fair-use files, are saved only in a gitignored private store and never published",
                    "fair-use images are marked fair-use-analysis-only; other non-free or unread licences are private-analysis-only",
                    "jersey-photo covers explicit kit image fields; page-photo covers localized infobox photos and lead page images",
                    "image_kind is one of flat_jersey_drawing, photograph, colour_swatch or other; kit_params marks template-only rows",
                    "a colour is the largest area share of the image after border removal; white is kept",
                    "season comes from the team-season article title or the pattern name; a photo is evidence for that page, not a complete timeline",
                    "only derived measurements (hex, share, family, kind, citation) are committed; no image hash or private path is published",
                ],
                "coverage": coverage,
                "retrieved": date.today().isoformat(),
            },
        )
        write_meta(
            pal_out, pal_out.with_name("wiki-kit-palettes.meta.json"),
            {
                "id": "DT-114",
                "name": "Wikipedia team kit palettes",
                "path": args.palettes_out,
                "recipe": "scripts/wiki_kit_crawl.py",
                "inputs": inputs,
                "generated": date.today().isoformat(),
                "licence": "Measurements only; source article text CC BY-SA 4.0; images per file (free or fair-use, not redistributed)",
                "rules": [
                    "one row per ranked colour, up to 8 per image",
                    "share is the area share of kept pixels after border removal",
                    "sat and light are HSL saturation and lightness of the quantised colour",
                    "image_kind is repeated on every palette row",
                    "images stay private; only these measurements are committed",
                ],
                "coverage": {
                    "images": len({r["file"] for r in merged_pal}),
                    "palette_rows": len(merged_pal),
                    "image_kinds": dict(pal_kind_counts),
                },
                "retrieved": date.today().isoformat(),
            },
        )
        write_meta(
            log_out, log_out.with_name("wiki-kit-crawl-log.meta.json"),
            {
                "id": "DT-115",
                "name": "Wikipedia kit image crawl log",
                "path": args.log_out,
                "recipe": "scripts/wiki_kit_crawl.py",
                "inputs": inputs,
                "generated": date.today().isoformat(),
                "licence": "Crawl decisions only; source article text CC BY-SA 4.0",
                "rules": [
                    "one row per image candidate (kit image, page photo or lead image) or article fetch failure",
                    "decision is stored, failed or skipped; failed and skipped rows carry a reason",
                    "unresolved_errors counts articles that failed to fetch plus failed or skipped rows without a reason; recorded failures are resolved decisions",
                    "file titles and public page URLs only; no image bytes, hashes or local paths",
                ],
                "coverage": {
                    "rows": len(merged_log),
                    "decisions": dict(decision_counts),
                    "unresolved_errors": unresolved_errors,
                    "scopes": dict(Counter(r.get("scope", "") for r in merged_log)),
                },
                "retrieved": date.today().isoformat(),
            },
        )
        write_meta(
            pages_out, pages_out.with_name("wiki-team-pages.meta.json"),
            {
                "id": "DT-116",
                "name": "Wikipedia team pages: multilingual names, images, rosters and results links",
                "path": args.pages_out,
                "recipe": "scripts/wiki_kit_crawl.py",
                "inputs": inputs,
                "generated": date.today().isoformat(),
                "licence": "Public page titles, links and counts only; article text CC BY-SA 4.0",
                "rules": [
                    "one row per crawled team or team-season article on each Wikipedia language edition",
                    "team is the local-language page title; this records local team names, not an English translation",
                    "has_kit_image, has_photo and has_kit_params record which template/source fields exist on the page",
                    "roster_links counts unique linked article titles inside roster/squad sections and rytter templates (heuristic)",
                    "results_links counts unique linked article titles inside palmares/victory sections (heuristic; races, riders and teams can be mixed)",
                    "no private image bytes, image hashes or local paths are published",
                ],
                "coverage": {
                    "rows": len(merged_pages),
                    "wikis": wiki_letters,
                    "pages_by_wiki": dict(sorted(Counter(r.get("wiki", "") for r in merged_pages).items())),
                    "with_kit_image": sum(1 for r in merged_pages if r.get("has_kit_image") == "yes"),
                    "with_photo": sum(1 for r in merged_pages if r.get("has_photo") == "yes"),
                    "with_kit_params": sum(1 for r in merged_pages if r.get("has_kit_params") == "yes"),
                    "roster_sections": sum(1 for r in merged_pages if r.get("roster_section") == "yes"),
                    "results_sections": sum(1 for r in merged_pages if r.get("results_section") == "yes"),
                },
                "retrieved": date.today().isoformat(),
            },
        )

    print(f"private images stored: {len(stored_manifest)}")
    print(f"wrote {len(merged)} rows -> {out}")
    print(f"wrote {len(merged_pal)} palette rows -> {pal_out}")
    print(f"wrote {len(merged_log)} log rows -> {log_out}")
    print(f"wrote {len(merged_pages)} team-page rows -> {pages_out}")
    print(f"  decisions: {dict(decision_counts.most_common())}")
    print(f"  image_kind (photo rows): {dict(kind_counts.most_common())}")
    print(f"  scopes (stored images): {dict(scope_counts.most_common())}")
    print(f"  failed candidates: {len(failures)}, skipped candidates: {len(skipped)}, article errors: {len(page_failures)}, filtered non-team: {filtered_nonteam}")
    for item in failures[:10]:
        print("   failed:", item)
    for item in page_failures[:10]:
        print("   page failed:", item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
