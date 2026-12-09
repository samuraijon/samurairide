#!/usr/bin/env python3
"""Team sponsors by season, from Wikipedia + Wikidata — study F4.

Input   data/derived/kit-teams.csv   (45 held teams)
        Wikipedia API               (team article -> Wikidata item)
        Wikidata API                (sponsor P859 with start P580 / end P582)
Output  data/derived/team-sponsors.csv
        data/derived/team-sponsors.json
        data/derived/team-sponsors.meta.json
        verification/team-sponsors.txt

Why this route
--------------
Wikidata models a sponsor as a statement: sponsor (P859) with start time (P580) and
end time (P582). That gives a season without guessing, so entries and exits can be
counted instead of inferred. The Query Service was in a degraded, one-request-a-minute
state when this ran, so the same statements are read through the entity API, which is
not throttled in the same way. The query is reproducible either way.

Rules
-----
- A sponsor is active in a year when start <= year and (end empty or end >= year).
- An empty end is right-censored: still active at the last observation, no exit recorded.
- A statement with no start date cannot be placed in a season; it is counted, not guessed.
- The count is of sponsor statements, not of money, and a parent group and its brand are
  two statements. The page states this.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAMS = ROOT / "data/derived/kit-teams.csv"
OUT = ROOT / "data/derived/team-sponsors.csv"
PAYLOAD = ROOT / "data/derived/team-sponsors.json"
META = ROOT / "data/derived/team-sponsors.meta.json"
VERIFY = ROOT / "verification/team-sponsors.txt"

WP = "https://en.wikipedia.org/w/api.php"
WD = "https://www.wikidata.org/w/api.php"
UA = "SamuraiRide/1.0 (cycling handbook; contact via project repo)"
FIRST_YEAR, LAST_YEAR = 2000, 2026

FIELDS = ["team", "team_qid", "country", "sponsor", "sponsor_qid", "start_year", "end_year",
          "active_from", "active_to", "censored", "role"]


def get_json(base: str, params: dict) -> dict:
    params = dict(params)
    params["format"] = "json"
    if base == WP:
        params["formatversion"] = "2"
    url = base + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep([3, 8, 20, 40][attempt])
                continue
            raise
        except Exception:
            time.sleep(2)
    return {}


def resolve_team(team: str) -> str | None:
    """Wikipedia article -> Wikidata item id."""
    title = team.replace(" United", "").strip()
    data = get_json(WP, {"action": "query", "prop": "pageprops", "redirects": "1", "titles": title})
    pages = data.get("query", {}).get("pages", [])
    for page in pages:
        qid = page.get("pageprops", {}).get("wikibase_item")
        if qid:
            return qid
    data = get_json(WP, {"action": "query", "list": "search", "srsearch": f'intitle:"{team}"', "srlimit": "3"})
    for hit in data.get("query", {}).get("search", []):
        if "cycl" not in hit["title"].lower():
            continue
        d2 = get_json(WP, {"action": "query", "prop": "pageprops", "titles": hit["title"]})
        for page in d2.get("query", {}).get("pages", []):
            qid = page.get("pageprops", {}).get("wikibase_item")
            if qid:
                return qid
    return None


def entities(ids: list[str]) -> dict:
    out: dict = {}
    for i in range(0, len(ids), 45):
        data = get_json(WD, {"action": "wbgetentities", "ids": "|".join(ids[i : i + 45]),
                             "props": "claims|labels", "languages": "en"})
        out.update(data.get("entities", {}))
        time.sleep(0.3)
    return out


def label(entity: dict) -> str:
    return entity.get("labels", {}).get("en", {}).get("value", "")


def claim_values(entity: dict, prop: str) -> list[dict]:
    return entity.get("claims", {}).get(prop, [])


def value_of(snak: dict) -> str | None:
    if snak.get("snaktype") != "value":
        return None
    dv = snak.get("datavalue", {})
    if dv.get("type") == "wikibase-entityid":
        return dv["value"]["id"]
    if dv.get("type") == "time":
        return dv["value"]["time"]
    return None


def year_of(t: str | None) -> int | None:
    if not t:
        return None
    m = re.match(r"[+-]?(\d{4})", t.lstrip("+"))
    return int(m.group(1)) if m else None


def main() -> int:
    with TEAMS.open(encoding="utf-8") as fh:
        teams = [r["team"].strip() for r in csv.DictReader(fh) if r.get("team")]

    qids: dict[str, str] = {}
    for team in teams:
        qid = resolve_team(team)
        if qid:
            qids[team] = qid
        time.sleep(0.3)

    team_items = entities(list(qids.values()))
    sponsor_ids: set[str] = set()
    raw: list[dict] = []
    no_start = 0
    for team, qid in qids.items():
        item = team_items.get(qid, {})
        country = ""
        for c in claim_values(item, "P17"):
            country_qid = value_of(c["mainsnak"])
            if country_qid:
                country = country_qid
                break
        for claim in claim_values(item, "P859"):
            sponsor_qid = value_of(claim.get("mainsnak", {}))
            if not sponsor_qid:
                continue
            start = end = None
            for qual in claim.get("qualifiers", {}).get("P580", []):
                start = year_of(value_of(qual))
            for qual in claim.get("qualifiers", {}).get("P582", []):
                end = year_of(value_of(qual))
            if start is None:
                no_start += 1
                continue
            sponsor_ids.add(sponsor_qid)
            raw.append({"team": team, "qid": qid, "sponsor_qid": sponsor_qid,
                        "start": start, "end": end, "country": country})

    labels = {}
    for qid, item in entities(sorted(set(list(qids.values()) + list(sponsor_ids)))).items():
        labels[qid] = label(item)

    rows: list[dict[str, str]] = []
    censored = 0
    for r in raw:
        active_from = max(r["start"], FIRST_YEAR)
        active_to = LAST_YEAR if r["end"] is None else min(r["end"], LAST_YEAR)
        if active_to < FIRST_YEAR or active_from > LAST_YEAR:
            continue
        if r["end"] is None:
            censored += 1
        rows.append({
            "team": r["team"],
            "team_qid": r["qid"],
            "country": labels.get(r["country"], ""),
            "sponsor": labels.get(r["sponsor_qid"], r["sponsor_qid"]),
            "sponsor_qid": r["sponsor_qid"],
            "start_year": str(r["start"]),
            "end_year": "" if r["end"] is None else str(r["end"]),
            "active_from": str(active_from),
            "active_to": str(active_to),
            "censored": "yes" if r["end"] is None else "no",
            "role": "sponsor",
        })

    rows.sort(key=lambda r: (r["team"], int(r["active_from"]), r["sponsor"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    active: dict[int, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for r in rows:
        for y in range(int(r["active_from"]), int(r["active_to"]) + 1):
            active[y][r["team"]].add(r["sponsor"])

    seasons = []
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        counts = [len(v) for v in active[y].values()]
        if not counts:
            continue
        seasons.append({
            "season": y, "teams": len(counts), "sponsors": sum(counts),
            "mean": round(sum(counts) / len(counts), 2),
            "median": sorted(counts)[len(counts) // 2],
            "one": sum(1 for c in counts if c == 1),
            "two": sum(1 for c in counts if c == 2),
            "three_plus": sum(1 for c in counts if c >= 3),
        })

    entries = defaultdict(int)
    exits = defaultdict(int)
    for r in rows:
        entries[int(r["active_from"])] += 1
        if r["censored"] == "no":
            exits[int(r["active_to"])] += 1
    season_index = {s["season"]: s["teams"] for s in seasons}
    churn = [{"season": y, "joined": entries.get(y, 0), "left": exits.get(y, 0), "teams": season_index.get(y, 0)}
             for y in range(FIRST_YEAR, LAST_YEAR + 1) if entries.get(y) or exits.get(y)]

    team_rows = []
    for team in sorted({r["team"] for r in rows}):
        ys = sorted({int(r["active_from"]) for r in rows if r["team"] == team})
        team_rows.append({"team": team, "first": ys[0], "last": ys[-1],
                          "sponsors": sum(1 for r in rows if r["team"] == team)})
    team_rows.sort(key=lambda r: -r["sponsors"])

    payload = {
        "rows": len(rows), "teams": len(team_rows), "seasons": seasons, "churn": churn,
        "top": team_rows[:12],
        "totals": {"censored": censored, "no_start": no_start,
                   "mean_sponsors_last": seasons[-1]["mean"] if seasons else 0,
                   "last_season": seasons[-1]["season"] if seasons else None},
        "coverage": {"held_teams": len(teams), "teams_with_item": len(qids),
                     "teams_with_sponsor_statements": len(team_rows),
                     "sponsor_statements_without_start": no_start,
                     "censored_statements": censored},
    }
    PAYLOAD.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")

    sha_csv = hashlib.sha256(OUT.read_bytes()).hexdigest()
    sha_json = hashlib.sha256(PAYLOAD.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-028",
        "path": "data/derived/team-sponsors.csv",
        "recipe": "scripts/team_sponsors.py",
        "inputs": [{"id": "SRC-017", "path": "https://www.wikidata.org/wiki/Property:P859"}],
        "output_sha256": sha_csv,
        "rows": len(rows),
        "chart_payload": {"path": "data/derived/team-sponsors.json", "sha256": sha_json},
        "rules": [
            "sponsor (P859) statements on the Wikidata item of each held team (P580/P582 qualifiers)",
            "active in a year when start <= year and end is empty or >= year",
            "empty end is right-censored and counted, not filled",
            "a statement without a start date is counted, not guessed",
        ],
        "coverage": payload["coverage"],
    }, indent=2) + "\n", encoding="utf-8")

    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join([
        "Team sponsors from Wikidata (DT-028)",
        f"teams held {len(teams)} · teams with a Wikidata item {len(qids)} · teams with sponsors {len(team_rows)}",
        f"rows {len(rows)} · censored {censored} · no start date {no_start}",
        f"sha256 {sha_csv}",
        "RESULT: PASS" if rows else "RESULT: FAIL (no sponsor rows)",
    ]) + "\n", encoding="utf-8")
    print(f"teams {len(qids)}/{len(teams)} with item; rows {len(rows)}; teams with sponsors {len(team_rows)}; censored {censored}; no start {no_start}")
    if seasons:
        print("seasons:", [(s["season"], s["teams"], s["mean"]) for s in seasons[-6:]])
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
