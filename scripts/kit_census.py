#!/usr/bin/env python3
"""Census of team kits from Wikimedia: jersey templates, palettes and team facts.

Two Wikimedia sources, both read through the MediaWiki API in batches of 50:

  1. Commons ``Category:Cycling kit templates`` — flat-colour jersey graphics,
     usually named ``Kit body <Team> <year>.png``. The file name carries the team
     and the season; the palette measures the jersey, not a photograph.
  2. The UCI team categories of en, nl, de, fr, it and es Wikipedia — the infobox
     gives the bicycle manufacturer, the country, the status and, where a wiki
     states it as template hex, the kit colour itself. Every team page with a kit
     contributes one row, so a team whose jersey was never drawn still appears.

Only what a source states is recorded. A colour comes from the file's own pixels
or from a template hex; a manufacturer comes from the infobox field; the naming
partners are the words of the team name, labelled as name parts and never as a
sponsor statement. Rows that cannot be joined keep their Commons facts and an
empty manufacturer.

Usage:
    python3 scripts/kit_census.py --crawl       # fetch and measure, write the raw CSV
    python3 scripts/kit_census.py --write       # build the registered table
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from wiki_kit_crawl import family_of, http_get, palette  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW_OUT = ROOT / "data/derived/kit-census-raw.csv"
OUT_CSV = ROOT / "data/derived/kit-atlas.csv"
OUT_META = ROOT / "data/derived/kit-atlas.meta.json"
RETRIEVED = "2026-12-09"
UA = "SamuraiRideDataBot/0.4 (https://github.com/samuraijon; samuraijon@users.noreply.github.com)"
COMMONS = "commons.wikimedia.org"

TEAM_CATS = {
    "en.wikipedia.org": [
        "Category:UCI WorldTeams",
        "Category:UCI ProTeams",
        "Category:UCI Continental Teams (Europe)",
        "Category:UCI Continental Teams (America)",
        "Category:UCI Continental Teams (Asia)",
        "Category:UCI Continental Teams (Oceania)",
        "Category:UCI Continental Teams (Africa)",
        "Category:UCI Women's Teams",
    ],
    "nl.wikipedia.org": ["Categorie:Wielerploeg"],
    "de.wikipedia.org": ["Kategorie:Radsportteam"],
    "fr.wikipedia.org": ["Catégorie:Équipe cycliste"],
    "it.wikipedia.org": ["Categoria:Squadre ciclistiche"],
    "es.wikipedia.org": ["Categoría:Equipos ciclistas"],
}

MAKER_FIELDS = ("bicycles", "fiets", "radhersteller", "bicicleta", "bicicletta", "vélo", "velo", "materiel")
COUNTRY_FIELDS = ("registered", "land", "pays", "país", "pais", "nazione")
STATUS_FIELDS = ("status", "classificatie", "klasse", "catégorie", "categoria")
SEX_WORDS = re.compile(r"women|vrouw|f[ée]min|femme|frau|femminile|femenin", re.I)
YEAR = re.compile(r"\b(19[5-9]\d|20[0-2]\d)\b")
GENERIC = re.compile(r"^(600px|kit|body|sleeve|shorts|socks|pattern|template)", re.I)
NON_KIT = re.compile(r"(champion|kampioen|meisterschaft|logo|flag|vlag|drapeau|map|karte)", re.I)
REF = re.compile(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", re.S)
LINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")


# --------------------------------------------------------------------------- API
def api(host: str, params: dict, attempts: int = 4) -> dict:
    params = {**params, "format": "json", "formatversion": "2"}
    url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
    delay = 4.0
    for _ in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                doc = json.load(r)
            if "error" in doc and doc["error"].get("code") == "maxlag":
                raise RuntimeError("maxlag")
            time.sleep(0.15)
            return doc
        except Exception:  # noqa: BLE001
            time.sleep(delay)
            delay *= 2
    return {}


THUMBS = ROOT / ".cache" / "kit-thumbs"


def fetch_bytes(url: str, attempts: int = 6) -> bytes:
    """upload.wikimedia.org answers 429 to a contact-less user agent; this one is not."""
    THUMBS.mkdir(parents=True, exist_ok=True)
    cached = THUMBS / hashlib.sha1(url.encode()).hexdigest()
    if cached.exists():
        return cached.read_bytes()
    delay = 2.0
    for _ in range(attempts):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "image/png,image/jpeg,image/svg+xml,image/*;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            cached.write_bytes(data)
            time.sleep(0.25)
            return data
        except Exception:  # noqa: BLE001
            time.sleep(delay)
            delay *= 1.8
    raise RuntimeError(f"failed: {url}")


def category_pages(host: str, category: str, kind: str = "page") -> list[str]:
    out: list[str] = []
    cont: dict = {}
    while True:
        doc = api(host, {
            "action": "query", "list": "categorymembers", "cmtitle": category,
            "cmtype": kind, "cmlimit": "500", **cont,
        })
        out.extend(m["title"] for m in doc.get("query", {}).get("categorymembers", []))
        if "continue" not in doc:
            break
        cont = doc["continue"]
        if len(out) >= 6000:
            break
    return out


SKIP_CAT = re.compile(r"(staff|ploegleider|manager|coach|directeur|seizoen|saison|season|\b(in|per|de|saison)\s+\d{4}\b)", re.I)
SKIP_PAGE = re.compile(r"^(UCI |Wielerploeg$|Radsportteam$|Équipe cycliste$|Equipo ciclista$|Squadra ciclistica$|Categoria:)", re.I)


def category_tree(host: str, category: str, depth: int = 2, cap: int = 3000) -> list[tuple[str, str]]:
    """(page, category it came from) for a category and its subcategories."""
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    queue = [(category, 0)]
    while queue and len(out) < cap:
        cat, level = queue.pop(0)
        if cat in seen or level > depth:
            continue
        seen.add(cat)
        pages = category_pages(host, cat, "page")
        out.extend((p, cat) for p in pages if not SKIP_PAGE.match(p) and not p.startswith("Category:"))
        for sub in category_pages(host, cat, "subcat"):
            if SKIP_CAT.search(sub) or sub in seen:
                continue
            queue.append((sub, level + 1))
    return out


def wikitexts(host: str, titles: list[str]) -> dict[str, str]:
    """Wikitext for up to 50 titles per request, redirects followed."""
    out: dict[str, str] = {}
    for i in range(0, len(titles), 50):
        batch = titles[i : i + 50]
        doc = api(host, {
            "action": "query", "prop": "revisions", "rvprop": "content",
            "rvslots": "main", "titles": "|".join(batch), "redirects": "1",
        })
        for page in doc.get("query", {}).get("pages", []):
            revs = page.get("revisions") or []
            if revs:
                out[page["title"]] = revs[0]["slots"]["main"]["content"]
    return out


def file_info(titles: list[str]) -> dict[str, dict]:
    """Licence and a 200 px thumbnail URL for up to 50 files per request."""
    out: dict[str, dict] = {}
    for i in range(0, len(titles), 50):
        batch = titles[i : i + 50]
        doc = api(COMMONS, {
            "action": "query", "prop": "imageinfo", "iiprop": "url|extmetadata",
            "iiurlwidth": "200", "titles": "|".join(batch),
        })
        for page in doc.get("query", {}).get("pages", []):
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata") or {}
            out[page["title"]] = {
                "thumb": info.get("thumburl") or "",
                "page": info.get("descriptionurl") or "",
                "licence": (meta.get("LicenseShortName") or {}).get("value", ""),
                "artist": re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")),
            }
    return out


# ----------------------------------------------------------------------- parsing
def clean(value: str) -> str:
    text = REF.sub("", value or "")
    text = LINK.sub(lambda m: (m.group(2) or m.group(1)), text)
    for _ in range(3):
        text = TEMPLATE.sub("", text)
    text = re.sub(r"<br\s*/?>", "; ", text, flags=re.I)
    text = re.sub(r"'''?|<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip(" ;,")


TEMPLATE_NAMES = (
    r"Infobox\s+(?:cycling team|wielerploeg|radsportteam|équipe cycliste|squadra ciclistica|equipo ciclista)"
    r"|Squadra di ciclismo|Infobox Équipe cycliste|Ficha de equipo ciclista"
)


def infobox(text: str) -> dict[str, str]:
    m = re.search(r"\{\{\s*(?:" + TEMPLATE_NAMES + r")", text, re.I)
    if not m:
        return {}
    block = text[m.start():]
    end = block.find("\n}}")
    block = block[: end + 3] if end != -1 else block[:6000]
    # `\s*` around `=` used to eat the newline and swallow the next field.
    return {k.lower(): v.strip() for k, v in re.findall(
        r"^[ \t]*\|[ \t]*([a-z_0-9]+)[ \t]*=[ \t]*([^\n]*)$", block, re.I | re.M)}


def team_facts(text: str, title: str, host: str, cat: str) -> dict:
    box = infobox(text)
    team = clean(
        box.get("name") or box.get("teamname") or box.get("naam") or box.get("nomesquadra")
        or box.get("nom") or box.get("equipo") or box.get("équipe") or ""
    ) or title
    country_raw = next((box[f] for f in COUNTRY_FIELDS if box.get(f)), "")
    m = re.fullmatch(r"\{\{\s*([A-Za-z]{2,3})\s*\}\}", (country_raw or "").strip())
    country = m.group(1).upper() if m else clean(country_raw)
    status = next((clean(box[f]) for f in STATUS_FIELDS if box.get(f)), "")
    maker = next((clean(box[f]) for f in MAKER_FIELDS if box.get(f)), "")
    maker = re.sub(r"\s*\(.*?\)\s*$", "", maker)
    blob = f"{cat} {title} {status}".lower()
    if SEX_WORDS.search(f"{cat} {title}"):
        sex = "women"
    else:
        sex = "men"
    if re.search(r"worldteam|world tour|worldtour", blob):
        level = "world"
    elif re.search(r"proteam|professional continental|pro series", blob):
        level = "pro"
    elif re.search(r"continental", blob):
        level = "continental"
    else:
        level = "unknown"
    kits = {k: v for k, v in box.items() if re.match(r"(pattern|body|leftarm|rightarm|shorts|socks)\d*$", k)}
    return {
        "team": team, "host": host, "title": title, "country": country,
        "status": status, "manufacturer": maker, "sex": sex, "level": level,
        "kits": kits, "season_field": clean(box.get("season") or box.get("seizoen") or ""),
    }


def kit_hexes(kits: dict[str, str]) -> list[tuple[str, float]]:
    """Template hex values: the body counts double, arms and shorts once."""
    out: list[tuple[str, float]] = []
    body = clean(kits.get("body1", "")).lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{3,6}", body or ""):
        if len(body) == 3:
            body = "".join(c * 2 for c in body)
        out.append((f"#{body.upper()}", 2.0))
    for key in ("leftarm1", "rightarm1", "shorts1"):
        hexv = clean(kits.get(key, "")).lstrip("#")
        if re.fullmatch(r"[0-9a-fA-F]{3,6}", hexv or ""):
            if len(hexv) == 3:
                hexv = "".join(c * 2 for c in hexv)
            out.append((f"#{hexv.upper()}", 0.5))
    return out


def file_team(title: str) -> tuple[str, str]:
    name = title.split(":", 1)[-1]
    name = re.sub(r"\.(png|svg|jpg|jpeg)$", "", name, flags=re.I)
    name = re.sub(
        r"^(kit[ _]?(?:body|sleeve|shorts|socks)|kit|body|left[ _]?arm|right[ _]?arm|left[ _]?sleeve|right[ _]?sleeve)[ _]+",
        "", name, flags=re.I,
    )
    name = name.replace("_", " ").strip()
    year = ""
    years = YEAR.findall(name)
    if years:
        year = years[-1]
    else:
        tail = re.search(r"(19[5-9]\d|20[0-2]\d)$", name)
        if tail:
            year = tail.group(1)
    name = YEAR.sub(" ", name)
    name = re.sub(r"\s+", " ", name).strip(" -–_")
    if len(name) < 3 or GENERIC.match(name) or NON_KIT.search(name):
        return "", ""
    return name, year


def name_parts(team: str) -> str:
    parts = [p.strip() for p in re.split(r"\s+[–—-]\s+", team) if p.strip()]
    return "; ".join(parts[:3]) if len(parts) > 1 else ""


def fold(text: str) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def norm(text: str) -> set[str]:
    text = re.sub(r"\b(team|cycling|pro|professional|continental|women|men|wereldploeg)\b", " ", text.lower())
    return {t for t in re.split(r"[^a-z0-9]+", text) if len(t) > 1}


def match_score(a: str, b: str) -> float:
    """Name similarity: token overlap, or one folded name inside the other."""
    fa, fb = fold(a), fold(b)
    if len(fa) > 3 and len(fb) > 3 and (fa in fb or fb in fa):
        return 1.0
    ta, tb = norm(a), norm(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


# ------------------------------------------------------------------------- crawls
def crawl_teams(max_teams: int) -> dict[str, dict]:
    teams: dict[str, dict] = {}
    for host, cats in TEAM_CATS.items():
        found: list[tuple[str, str]] = []
        for cat in cats:
            found.extend(category_tree(host, cat))
        seen: set[str] = set()
        found = [f for f in found if not (f[0].lower() in seen or seen.add(f[0].lower()))]
        allowed = max(1, max_teams // len(TEAM_CATS))
        found = found[:allowed]
        titles = [t for t, _ in found]
        cat_of = dict(found)
        print(f"{host}: {len(titles)} pages", flush=True)
        texts = wikitexts(host, titles)
        for title, text in texts.items():
            cat = cat_of.get(title, cats[0])
            facts = team_facts(text, title, host, cat)
            facts["page_url"] = f"https://{host}/wiki/" + title.replace(" ", "_")
            teams[f"{host}|{title}"] = facts
            if len(teams) % 25 == 0:
                print(f"  {host}: {len(teams)} teams read", flush=True)
    return teams


def crawl_patterns(cap: int) -> list[dict]:
    titles = category_pages(COMMONS, "Category:Cycling kit templates", kind="file")
    print(f"kit template files: {len(titles)}", flush=True)
    titles = [t for t in dict.fromkeys(titles) if t.startswith("File:")]
    if cap and len(titles) > cap:
        titles = titles[:cap]
    info = file_info(titles)
    rows: list[dict] = []
    for i, title in enumerate(titles, 1):
        team, season = file_team(title)
        meta = info.get(title) or {}
        if not team or not meta.get("thumb"):
            continue
        licence = meta.get("licence", "")
        if not re.search(r"cc[ -]by|cc0|public domain|pd", licence, re.I):
            continue
        try:
            data = fetch_bytes(meta["thumb"])
            colours = palette(data, max_colours=3)
        except Exception as exc:  # noqa: BLE001
            print(f"  {title}: {exc}", file=sys.stderr)
            continue
        if not colours:
            continue
        total = sum(s for _, s in colours) or 1
        top, second = colours[0], (colours[1] if len(colours) > 1 else None)
        rows.append({
            "team": team, "season": season,
            "colour": top[0], "share": round(top[1] / total, 3),
            "colour2": second[0] if second else "",
            "family": "mixed" if top[1] / total < 0.35 else family_of(top[0]),
            "colour_source": "kit-pattern",
            "kit_file": title,
            "licence": licence,
            "file_url": meta.get("page", ""),
            "confidence": "high" if season else "medium",
        })
        if i % 100 == 0:
            print(f"  [{i}/{len(titles)}] {len(rows)} patterns", flush=True)
    return rows


def join(patterns: list[dict], teams: dict[str, dict]) -> list[dict]:
    index = [(key, norm(t["team"])) for key, t in teams.items() if norm(t["team"])]
    rows: list[dict] = []
    for p in patterns:
        best, score = "", 0.0
        for key, other in index:
            if not other:
                continue
            overlap = match_score(p["team"], teams[key]["team"])
            if overlap > score:
                best, score = key, overlap
        team = teams.get(best, {}) if score >= 0.7 else {}
        rows.append({**p, "team": team.get("team") or p["team"],
                     "manufacturer": team.get("manufacturer", ""),
                     "country": team.get("country", ""),
                     "sex": team.get("sex", ""),
                     "level": team.get("level", ""),
                     "team_page": team.get("page_url", ""),
                     "name_parts": name_parts(team.get("team") or p["team"])})
    return rows


def crawl(max_teams: int, cap: int) -> None:
    teams = crawl_teams(max_teams)
    patterns = crawl_patterns(cap)
    rows = join(patterns, teams)
    # Where a team page states its kit as template hex values, that is a second
    # free-licensed reading of the same fact. It adds coverage the Commons category
    # does not have: the current kit of teams whose jersey file was never drawn.
    for team in teams.values():
        hexes = kit_hexes(team.get("kits") or {})
        if not hexes:
            continue
        total = sum(s for _, s in hexes) or 1
        top = max(hexes, key=lambda q: q[1])
        second = max((h for h in hexes if h[0] != top[0]), key=lambda q: q[1], default=None)
        season = YEAR.search(team.get("season_field") or "")
        rows.append({
            "team": team["team"],
            "season": season.group(1) if season else "",
            "colour": top[0],
            "share": round(top[1] / total, 3),
            "colour2": second[0] if second else "",
            "family": "mixed" if top[1] / total < 0.35 else family_of(top[0]),
            "colour_source": "infobox-hex",
            "kit_file": "",
            "licence": "CC BY-SA 4.0",
            "file_url": team.get("page_url", ""),
            "confidence": "medium" if season else "low",
            "manufacturer": team.get("manufacturer", ""),
            "country": team.get("country", ""),
            "sex": team.get("sex", ""),
            "level": team.get("level", ""),
            "team_page": team.get("page_url", ""),
            "name_parts": name_parts(team["team"]),
        })
    best: dict[tuple[str, str], dict] = {}
    for row in rows:
        key = (row["team"].lower(), row["season"])
        old = best.get(key)
        if old is None or row["share"] > old["share"]:
            best[key] = row
    out = sorted(best.values(), key=lambda r: (r["family"], r["team"], r["season"]))
    if not out:
        raise SystemExit("no rows")
    with RAW_OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} rows -> {RAW_OUT}")
    for key in ("sex", "level", "family", "confidence"):
        print(f"  {key}: {dict(Counter(r[key] for r in out).most_common(12))}")
    print(f"  teams: {len({r['team'] for r in out})}, makers: {sum(1 for r in out if r['manufacturer'])}")


def write() -> None:
    raw = list(csv.DictReader(RAW_OUT.open(encoding="utf-8")))
    rows: dict[tuple[str, str], dict] = {}
    rank = {"high": 3, "medium": 2, "low": 1}
    for r in raw:
        team = r["team"]
        season = r["season"]
        # "Kit left arm X 2019" leaves a prefix and a year in the name; move both.
        team = re.sub(r"^(?:kit[ _]+)?(?:left|right)[ _]+(?:arm|sleeve)[ _]+", "", team, flags=re.I)
        team = re.sub(r"^(?:kit[ _]+)?(?:body|shorts|socks)[ _]+", "", team, flags=re.I)
        tail = re.search(r"[ _-]?(19[5-9]\d|20[0-2]\d)$", team)
        if tail:
            season = season or tail.group(1)
            team = team[: tail.start()].strip()
        r["team"], r["season"] = team, season
        key = (team.lower(), season)
        if key not in rows or rank[r["confidence"]] > rank[rows[key]["confidence"]]:
            rows[key] = r
    rows = sorted(rows.values(), key=lambda r: (r["family"], r["team"], r["season"]))
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    digest = hashlib.sha256(OUT_CSV.read_bytes()).hexdigest()
    meta = {
        "id": "DT-032",
        "name": "Team kit atlas",
        "path": "data/derived/kit-atlas.csv",
        "source_id": "SRC-021",
        "licence": "CC BY-SA 4.0 (inherited from SRC-021); each Commons file under its own free licence",
        "recipe": "scripts/kit_census.py",
        "inputs": [
            {"id": "SRC-021", "path": "https://commons.wikimedia.org/wiki/Category:Cycling_kit_templates"},
            {"id": "SRC-021", "path": "https://en.wikipedia.org/wiki/Category:UCI_WorldTeams"},
            {"id": "SRC-021", "path": "https://nl.wikipedia.org/wiki/Categorie:Wielerploeg"},
            {"id": "SRC-021", "path": "https://de.wikipedia.org/wiki/Kategorie:Radsportteam"},
            {"id": "SRC-021", "path": "https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:%C3%89quipe_cycliste"},
            {"id": "SRC-021", "path": "https://it.wikipedia.org/wiki/Categoria:Squadre_ciclistiche"},
            {"id": "SRC-021", "path": "https://es.wikipedia.org/wiki/Categor%C3%ADa:Equipos_ciclistas"},
        ],
        "generated": RETRIEVED,
        "rules": [
            "a colour is the largest area of a free-licensed jersey graphic, or a template hex, never both added together",
            "a manufacturer is recorded only where a team infobox states it, and is left blank otherwise",
            "naming partners are the words of the team name, not a sponsor statement",
            "one row per team and season",
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "teams": len({r["team"] for r in rows}),
        "seasons": len({r["season"] for r in rows if r["season"]}),
        "with_manufacturer": sum(1 for r in rows if r["manufacturer"]),
        "with_season": sum(1 for r in rows if r["season"]),
        "retrieved": RETRIEVED,
        "note": "Colour is the largest area of the free-licensed jersey graphic, measured on the file itself, or the body hex stated by a team infobox; the two are never added together. Team and season come from the file name or the infobox season field. Manufacturer, country and status come from the team infobox and are left blank when no page matched. Name parts are the words of the team name, not a sponsor statement. No colour, maker or sponsor is inferred.",
    }
    OUT_META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} rows, {meta['teams']} teams, {meta['seasons']} seasons, "
          f"{meta['with_manufacturer']} with a manufacturer; sha256 {digest[:12]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--crawl", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--max-teams", type=int, default=900)
    ap.add_argument("--cap", type=int, default=0)
    args = ap.parse_args()
    if args.crawl:
        crawl(args.max_teams, args.cap)
    if args.write:
        write()
