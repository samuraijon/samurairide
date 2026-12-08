#!/usr/bin/env python3
"""Pre-2010 race results from Wikipedia edition articles.

GR-015 said pre-2010 placements were out of scope. This script measures what
Wikipedia actually carries: the top ten of the five men's monuments, plus every
women's edition article that exists.

Why the page endpoint: api.php is 429-blocked from this host (see
docs/data/wiki-kit-crawl.md), but `index.php?title=...&action=raw` answers.

The output is a *top-ten* dataset, not a full finishing order. Every row keeps
its article URL, and the coverage column says how many rows that article's
Results table carried. A page with no Results table is recorded as attempted,
not silently dropped.

Usage:
    python3 scripts/wiki_pre2010.py --pilot
    python3 scripts/wiki_pre2010.py --full
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "wiki-pre2010"
OUT = ROOT / "data" / "derived" / "pre2010-top10.csv"
COVERAGE = ROOT / "docs" / "analysis" / "pre2010-coverage.json"
UA = "CyclingMeasuredDataBot/0.1 (pre-2010 results research; contact via repository)"

MONUMENTS = [
    ("Milan–San Remo", ["{y} Milan–San Remo"]),
    ("Tour of Flanders", ["{y} Tour of Flanders"]),
    ("Paris–Roubaix", ["{y} Paris–Roubaix"]),
    ("Liège–Bastogne–Liège", ["{y} Liège–Bastogne–Liège"]),
    ("Giro di Lombardia", ["{y} Giro di Lombardia"]),
]

# Women's races: probe a few years per pattern, then scan only patterns that hit.
WOMEN_PATTERNS = [
    ("Tour of Flanders (women)", [
        "{y} Tour of Flanders for Women",
        "{y} Tour of Flanders (women)",
        "{y} Women's Tour of Flanders",
    ]),
    ("Paris–Roubaix Femmes", ["{y} Paris–Roubaix Femmes", "{y} Paris–Roubaix (women)"]),
    ("Liège–Bastogne–Liège Femmes", [
        "{y} Liège–Bastogne–Liège Femmes",
        "{y} Liège–Bastogne–Liège (women)",
    ]),
    ("Milan–San Remo Women", ["{y} Milan–San Remo Women", "{y} Milan–San Remo (women)"]),
    ("Giro di Lombardia Femminile", [
        "{y} Giro di Lombardia Femminile",
        "{y} Giro di Lombardia (women)",
    ]),
    ("World Championships – Women's road race", [
        "{y} UCI Road World Championships – Women's road race",
    ]),
    ("Tour de France Féminin", ["{y} Tour de France Féminin"]),
    ("Giro d'Italia Femminile", ["{y} Giro d'Italia Femminile"]),
    ("Women's Challenge", ["{y} Women's Challenge"]),
]

PROBE_YEARS = [1980, 1990, 2000, 2005, 2009]
FULL_YEARS = list(range(1900, 2010))
WOMEN_YEARS = list(range(1950, 2010))

_last_request = 0.0


def fetch(title: str) -> tuple[str | None, str]:
    """Return (wikitext or None on 404, url). Cached by URL, 1 req/sec."""
    global _last_request
    url = (
        "https://en.wikipedia.org/w/index.php?title="
        + urllib.parse.quote(title.replace(" ", "_"))
        + "&action=raw"
    )
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE / f"{key}.txt"
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace"), url
    wait = 1.05 - (time.time() - _last_request)
    if wait > 0:
        time.sleep(wait)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read().decode("utf-8", "replace")
        _last_request = time.time()
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return body, url
    except urllib.error.HTTPError as exc:
        _last_request = time.time()
        if exc.code == 404:
            CACHE.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
            return None, url
        if exc.code in (429, 503):
            time.sleep(8)
            return fetch(title)
        raise
    except (urllib.error.URLError, TimeoutError):
        _last_request = time.time()
        time.sleep(4)
        return fetch(title)


def strip_links(text: str) -> str:
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*/>", "", text)
    return text


def clean_cell(cell: str) -> str:
    cell = strip_links(cell)
    cell = re.sub(r"\{\{\s*(?:nowrap|nobr)\s*\|([^}]*)\}\}", r"\1", cell, flags=re.I)
    cell = re.sub(r"\{\{[^{}]*\}\}", "", cell)
    cell = cell.replace("&nbsp;", " ").replace("–", "–")
    return re.sub(r"\s+", " ", cell).strip(" |")


HEADINGS = (
    "results?",
    "result",
    "final classification",
    "general classification",
    "general standings",
    "classification standings",
    "race results?",
)


def results_section(wikitext: str) -> str:
    """The article's results block, under any of the headings Wikipedia uses."""
    pattern = r"^==+\s*(?:" + "|".join(HEADINGS) + r")\s*==+\s*$"
    match = re.search(pattern, wikitext, re.I | re.M)
    if not match:
        return ""
    rest = wikitext[match.end():]
    nxt = re.search(r"^==+\s*[^=]+\s*==+\s*$", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def split_template_args(body: str) -> list[str]:
    """Split a template body on | at brace depth 0."""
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
    return [p.strip() for p in parts]


def parse_templates(section: str) -> list[dict[str, str]]:
    """Women's editions often use {{Cyclingresult|rank|rider|nat|team|time}}."""
    out: list[dict[str, str]] = []
    for match in re.finditer(r"\{\{\s*cyclingresult\s*\|", section, re.I):
        depth, i = 1, match.end()
        while i < len(section) and depth:
            if section.startswith("{{", i):
                depth += 1
                i += 2
            elif section.startswith("}}", i):
                depth -= 1
                i += 2
            else:
                i += 1
        args = split_template_args(section[match.end(): i - 2])
        if len(args) < 4:
            continue
        rank = re.sub(r"[^0-9]", "", args[0])
        if not rank:
            continue
        rider = clean_cell(args[1])
        nat = clean_cell(args[2]) if len(args) > 2 else ""
        team_raw = args[3] if len(args) > 3 else ""
        code = re.search(r"\{\{\s*UCI team code\s*\|\s*([^|}]+)", team_raw, re.I)
        team = clean_cell(code.group(1)) if code else clean_cell(team_raw)
        tm = clean_cell(args[4]) if len(args) > 4 else ""
        if rider:
            out.append({"rank": rank, "rider": rider, "nationality": nat, "team": team, "time": tm})
    return out


def unwrap_sortname(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        parts = split_template_args(match.group(1))
        return " ".join(p for p in parts if p and not p.startswith("|"))
    return re.sub(r"\{\{\s*sortname\s*\|([^{}]*)\}\}", repl, text, flags=re.I)


def parse_table(section: str) -> list[dict[str, str]]:
    """First table in the section that actually carries ranked rows."""
    pos = 0
    while True:
        start = section.find("{|", pos)
        if start < 0:
            return []
        end = section.find("|}", start)
        if end < 0:
            return []
        parsed = parse_table_text(section[start:end])
        if len(parsed) >= 3:
            return parsed
        pos = end + 2


def parse_table_text(table: str) -> list[dict[str, str]]:
    rows = re.split(r"^\s*\|-\s*$", table, flags=re.M)[1:]
    out: list[dict[str, str]] = []
    for raw in rows:
        raw = unwrap_sortname(re.sub(r"<ref[^>]*>.*?</ref>", "", raw, flags=re.S))
        # Cells come either one per line (| or !) or on one line separated by ||.
        cells = [
            re.sub(r"^\s*(?:style|align|scope|class|rowspan|colspan)\s*=\s*\"[^\"]*\"\s*\|", "", c).strip()
            for c in re.split(r"\|\||\n\s*[|!]", raw)
            if c.strip() and not re.fullmatch(r"\s*[|!]\s*", c)
        ]
        rank = ""
        rank_at = -1
        for i, cell in enumerate(cells):
            plain = re.sub(r"'''?", "", cell).strip()
            if re.fullmatch(r"\d{1,2}", plain):
                rank, rank_at = plain, i
                break
        if not rank or int(rank) < 1 or int(rank) > 10:
            continue
        rider = team = tm = nat = ""
        rest = cells[rank_at + 1:]
        fa = re.search(r"\{\{\s*flagathlete\s*\|\s*(.*?)\s*\|\s*([A-Z]{3})\s*\}\}", raw, re.I)
        nat_match = re.search(r"\{\{\s*([A-Z]{3})\s*\}\}", raw)
        if nat_match:
            nat = nat_match.group(1)
        if fa:
            rider = clean_cell(fa.group(1))
            nat = fa.group(2)
        else:
            for cell in rest:
                if "[[" in cell or "sortname" in cell.lower():
                    link = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", cell)
                    rider = clean_cell(link.group(2) or link.group(1)) if link else clean_cell(cell)
                    break
        if not rider:
            for cell in rest:
                cleaned = clean_cell(cell)
                if cleaned and not re.fullmatch(r"[\d\s+'″\"]+", cleaned) and not re.search(r"\d+h", cleaned):
                    rider = cleaned
                    break
        code = re.search(r"\{\{\s*UCI team code\s*\|\s*([^|}]+)", raw, re.I)
        team = clean_cell(code.group(1)) if code else ""
        for cell in rest:
            plain = re.sub(r"'''?", "", cell)
            if re.search(r"\d+h\s*\d+|\d+'\s*\d+\"|s\.t\.", plain):
                tm = clean_cell(plain)
                break
        if not rider or rider.lower().startswith("rider"):
            continue
        out.append({"rank": rank, "rider": rider, "nationality": nat, "team": team, "time": tm})
    return out


def parse_infobox(wikitext: str) -> list[dict[str, str]]:
    """Podium fields, for pages whose table starts at 4th (notably the women's Worlds)."""
    out: list[dict[str, str]] = []
    for rank, key in ((1, "first"), (2, "second"), (3, "third")):
        m = re.search(rf"^\s*\|\s*{key}\s*=\s*([^\n]+)", wikitext, re.M)
        if not m:
            continue
        name = m.group(1).strip()
        if not name:
            continue
        link = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", name)
        rider = clean_cell(link.group(2) or link.group(1)) if link else clean_cell(name)
        if not rider:
            continue
        nat_m = re.search(rf"^\s*\|\s*{key}_nat\s*=\s*([A-Z]{{3}})", wikitext, re.M)
        nat = nat_m.group(1) if nat_m else ""
        if not nat:
            inline = re.search(r"\{\{\s*[^{}|]+\|[^{}]*\|\s*([A-Z]{3})\s*\}\}", name)
            if inline:
                nat = inline.group(1)
        team_m = re.search(rf"^\s*\|\s*{key}_team\s*=\s*([^\n]+)", wikitext, re.M)
        team = ""
        if team_m:
            code = re.search(r"\{\{\s*UCI team code\s*\|\s*([^|}]+)", team_m.group(1), re.I)
            team = clean_cell(code.group(1)) if code else clean_cell(team_m.group(1))
        out.append({
            "rank": str(rank),
            "rider": rider,
            "nationality": nat,
            "team": team,
            "time": "",
        })
    return out


def parse_article(wikitext: str, race: str, year: int, gender: str, url: str) -> list[dict[str, str]]:
    if wikitext.lstrip().upper().startswith("#REDIRECT"):
        return []
    section = results_section(wikitext)
    parsed = parse_table(section) or parse_templates(section)
    # Some editions put the results outside a recognised heading; try the whole page once.
    if not parsed:
        parsed = parse_table(wikitext) or parse_templates(wikitext)
    have = {row["rank"] for row in parsed}
    for row in parse_infobox(wikitext):
        if row["rank"] not in have and row["rider"]:
            parsed.append(row)
    rows = []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for row in parsed:
        try:
            rank = int(row["rank"])
        except ValueError:
            continue
        if rank < 1 or rank > 10:
            continue
        rows.append({
            "race": race,
            "year": str(year),
            "gender": gender,
            "rank": str(rank),
            "rider": row["rider"],
            "nationality": row.get("nationality", ""),
            "team": row["team"],
            "time": row["time"],
            "source_url": url,
            "fetched_at": now,
            "coverage_rows": str(len(parsed)),
        })
    return rows


def collect(candidates: list[tuple[str, int, str, str]], rows: list[dict[str, str]], stats: list[dict]) -> None:
    for race, year, gender, title in candidates:
        text, url = fetch(title)
        record = {"race": race, "year": year, "gender": gender, "title": title, "exists": text is not None}
        if text:
            parsed = parse_article(text, race, year, gender, url)
            rows.extend(parsed)
            record["rows"] = len(parsed)
            record["table_rows"] = parsed[0]["coverage_rows"] if parsed else "0"
        else:
            record["rows"] = 0
            record["table_rows"] = "0"
        stats.append(record)
        print(f"  {gender:5s} {year} {race[:38]:38s} rows={record['rows']}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    if not (args.pilot or args.full):
        ap.error("choose --pilot or --full")

    rows: list[dict[str, str]] = []
    stats: list[dict] = []

    if args.pilot:
        years = [1980, 1985, 1990, 1995, 2000, 2005, 2008, 2009]
        men = [(race, y, "men", tpl.format(y=y)) for race, tpls in MONUMENTS for y in years for tpl in tpls]
        women = [(race, y, "women", tpl.format(y=y)) for race, tpls in WOMEN_PATTERNS for y in PROBE_YEARS for tpl in tpls]
    else:
        men = [(race, y, "men", tpl.format(y=y)) for race, tpls in MONUMENTS for y in FULL_YEARS for tpl in tpls]
        women = []
        for race, tpls in WOMEN_PATTERNS:
            hit = False
            for y in PROBE_YEARS:
                for tpl in tpls:
                    text, _ = fetch(tpl.format(y=y))
                    if text:
                        hit = True
                        break
                if hit:
                    break
            if not hit:
                print(f"  women {race}: no article in probe years, skipped", flush=True)
                continue
            for y in WOMEN_YEARS:
                for tpl in tpls:
                    women.append((race, y, "women", tpl.format(y=y)))

    print(f"men candidates: {len(men)}; women candidates: {len(women)}", flush=True)
    collect(men, rows, stats)
    collect(women, rows, stats)

    unique: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for r in rows:
        unique.setdefault((r["race"], r["year"], r["gender"], r["rank"]), r)
    rows = list(unique.values())
    rows.sort(key=lambda r: (r["race"], r["gender"], int(r["year"]), int(r["rank"])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = ["race", "year", "gender", "rank", "rider", "nationality", "team", "time", "source_url", "fetched_at", "coverage_rows"]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    attempted = len(stats)
    parsed_pages = sum(1 for s in stats if s["rows"])
    summary = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "mode": "pilot" if args.pilot else "full",
        "attempted": attempted,
        "pages_with_results": parsed_pages,
        "rows": len(rows),
        "by_gender": {
            g: {
                "attempted": sum(1 for s in stats if s["gender"] == g),
                "pages_with_results": sum(1 for s in stats if s["gender"] == g and s["rows"]),
                "rows": sum(1 for r in rows if r["gender"] == g),
            }
            for g in ("men", "women")
        },
        "race_years": {
            g: len({(r["race"], r["year"]) for r in rows if r["gender"] == g})
            for g in ("men", "women")
        },
        "by_race": {},
        "articles": stats,
    }
    for race, _ in MONUMENTS + [(r, []) for r, _ in WOMEN_PATTERNS]:
        sub = [s for s in stats if s["race"] == race]
        if sub:
            summary["by_race"][race] = {
                "attempted": len(sub),
                "pages_with_results": sum(1 for s in sub if s["rows"]),
                "rows": sum(s["rows"] for s in sub),
            }
    COVERAGE.parent.mkdir(parents=True, exist_ok=True)
    COVERAGE.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps({k: v for k, v in summary.items() if k != "articles"}, indent=2, ensure_ascii=False))
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} rows) and {COVERAGE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
