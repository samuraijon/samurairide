#!/usr/bin/env python3
"""Join UCI road results to the UGent corpus and the team registry.

PLAN §25 recorded one unfinished join: UCI race names are organiser strings,
so the link to ``data/derived/corpus.csv`` (DT-003) and
``data/derived/team-registry.csv`` (DT-031 / team universe) was still open.
This script performs that join as two public crosswalk tables:

DT-117  data/derived/uci-race-corpus-matches.csv
        One row per UCI race unit (Competition API competition-season 2024-2026
        or UCI 2010-2020 deposit race-year).  It matches the UCI race name to
        a canonical UGent corpus race base name with explicit method and score.

DT-118  data/derived/uci-team-registry-matches.csv
        One row per distinct UCI team string per source (API placements and
        2010-2020 road deposit).  It matches team names to the team registry
        with explicit method and status; unmatched and ambiguous names stay
        blank instead of being guessed.

Inputs  data/derived/corpus.csv                    (DT-003)
        data/derived/uci-road-race-years.csv       (DT-007)
        data/derived/uci-road-2024-2026.csv        (DT-109)
        data/raw/uci/api/placements_2024_2026.csv.gz (DS-031, gitignored)
        data/raw/uci/results_2021_10_08.csv        (DS-006, gitignored)
        data/derived/team-registry.csv             (team universe)

Outputs DT-117 and DT-118 CSV + .meta.json, then refreshes their rows in
data/register.csv.  The API placement file is not copied; the join is
name-level and reproducible from the inputs and the two crosswalks.

Run: python3 scripts/uci_join.py
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data/derived/corpus.csv"
DEPOSIT_RACE = ROOT / "data/derived/uci-road-race-years.csv"
API_EVENTS = ROOT / "data/derived/uci-road-2024-2026.csv"
API_PLACEMENTS = ROOT / "data/raw/uci/api/placements_2024_2026.csv.gz"
DEPOSIT_RAW = ROOT / "data/raw/uci/results_2021_10_08.csv"
TEAM_REGISTRY = ROOT / "data/derived/team-registry.csv"
RACE_OUT = ROOT / "data/derived/uci-race-corpus-matches.csv"
RACE_META = ROOT / "data/derived/uci-race-corpus-matches.meta.json"
TEAM_OUT = ROOT / "data/derived/uci-team-registry-matches.csv"
TEAM_META = ROOT / "data/derived/uci-team-registry-matches.meta.json"
REGISTER = ROOT / "data/register.csv"

RACE_COLUMNS = [
    "source_id", "source_table", "unit", "season", "uci_join_key", "uci_race",
    "country_code", "class_code", "class_name", "gender", "category",
    "discipline", "match_status", "match_method", "match_score",
    "candidate_count", "corpus_canonical", "corpus_race", "corpus_seasons",
    "corpus_rows", "corpus_stage_rows", "corpus_same_season",
]
TEAM_COLUMNS = [
    "source_id", "source_table", "team_name", "team_rows", "gender_scope",
    "match_status", "match_method", "team_id", "display_name", "match_score",
    "candidate_count", "reason",
]

YEAR = re.compile(r"\b(19|20)\d{2}\b")
ORDINAL = re.compile(r"\b(?:\d+(?:st|nd|rd|th)|[0-9]+[ao])\b", re.I)
STAGE = re.compile(
    r"\b(?:stage|stages|prologue|prolog|étape|etape|etappe|tappa|etapa)\b.*$", re.I
)
WOMEN_RACE = re.compile(
    r"\b(?:women|womens|women's|femmes?|femenina|feminina|femminile|frauen|damen|vrouwen|femme)\b",
    re.I,
)
JUNIOR_RACE = re.compile(r"\b(?:junior|juniors|junioren|u19)\b", re.I)
U23_RACE = re.compile(r"\b(?:u23|under\s*23|under23|espoirs?)\b", re.I)
TEAM_WOMEN = re.compile(
    r"\b(?:women|womans|womens|women s|femmes?|femenina|feminina|femminile|frauen|damen|vrouwen|femme)\b"
)
TEAM_DEV = re.compile(
    r"\b(?:development|devo|u23|under 23|under23|u19|junior|juniors|future racing|academy|rookies|continentale|continental|conti)\b"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_meta(path: Path, meta_path: Path, meta: dict) -> None:
    data = path.read_bytes()
    with path.open(encoding="utf-8", newline="") as fh:
        rows = sum(1 for _ in csv.DictReader(fh))
    meta["output_sha256"] = hashlib.sha256(data).hexdigest()
    meta["rows"] = rows
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def clean(text: str | None) -> str:
    return " ".join((text or "").split())


def norm_race(text: str | None) -> str:
    s = unicodedata.normalize("NFKD", text or "")
    s = s.encode("ascii", "ignore").decode("ascii").lower()
    s = s.replace("&", " and ").replace("–", "-").replace("—", "-")
    s = re.sub(r"\((?:[a-z]{2,3})\)", " ", s)
    s = YEAR.sub(" ", s)
    s = ORDINAL.sub(" ", s)
    s = STAGE.sub(" ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def race_flags(text: str | None) -> tuple[bool, bool, bool]:
    return (
        bool(WOMEN_RACE.search(text or "")),
        bool(JUNIOR_RACE.search(text or "")),
        bool(U23_RACE.search(text or "")),
    )


def strip_stage_text(text: str) -> str:
    s = re.sub(
        r"\b(?:stage|stages|prologue|prolog|étape|etape|etappe|tappa|etapa)\b.*$",
        "",
        text or "",
        flags=re.I,
    )
    return re.sub(r"\s+", " ", s).strip(" -–—")


def build_corpus_index():
    corpus = list(csv.DictReader(CORPUS.open(encoding="utf-8", newline="")))
    bases: dict[str, dict] = {}
    for row in corpus:
        base = re.sub(r"^\s*(19|20)\d{2}\s+", "", row["race_name"]).strip()
        key = norm_race(base)
        if not key:
            continue
        entry = bases.setdefault(
            key, {"rows": 0, "seasons": set(), "names": Counter(), "stages": 0}
        )
        entry["rows"] += 1
        entry["seasons"].add(row["season"])
        entry["names"][base] += 1
        entry["stages"] += int(row["is_stage"] == "1")
    out = {}
    for key, entry in bases.items():
        name, _ = sorted(entry["names"].items(), key=lambda kv: (-kv[1], len(kv[0]), kv[0]))[0]
        display = strip_stage_text(name) or name
        out[key] = {
            "canonical": key,
            "race": display,
            "seasons": sorted(entry["seasons"]),
            "rows": entry["rows"],
            "stage_rows": entry["stages"],
            "flags": race_flags(display),
        }
    return out


def match_race(name: str, extra_flags: set[str], bases: dict[str, dict], cache: dict) -> dict:
    cache_key = (name, tuple(sorted(extra_flags)))
    if cache_key in cache:
        return cache[cache_key]
    n = norm_race(name)
    flags = set(extra_flags)
    if race_flags(name)[0]:
        flags.add("women")
    if race_flags(name)[1]:
        flags.add("junior")
    if race_flags(name)[2]:
        flags.add("u23")

    def compatible(base: dict) -> bool:
        bf = base["flags"]
        return (
            ("women" in flags) == bf[0]
            and ("junior" in flags) == bf[1]
            and ("u23" in flags) == bf[2]
        )

    if n and n in bases and compatible(bases[n]):
        b = bases[n]
        result = {
            "match_status": "matched", "match_method": "canonical",
            "match_score": "1.000", "candidate_count": 1, **b,
        }
        cache[cache_key] = result
        return result

    parts = [norm_race(p) for p in re.split(r"\s+/\s+", name or "") if norm_race(p)]
    if len(parts) > 1:
        hits = [p for p in parts if p in bases and compatible(bases[p])]
        if len(set(hits)) == 1:
            b = bases[hits[0]]
            result = {
                "match_status": "matched", "match_method": "part_exact",
                "match_score": "1.000", "candidate_count": 1, **b,
            }
            cache[cache_key] = result
            return result

    a_tokens = set(n.split())
    scored: list[tuple[float, str]] = []
    if a_tokens:
        for key, base in bases.items():
            if not compatible(base):
                continue
            b_tokens = set(key.split())
            inter = len(a_tokens & b_tokens)
            if not inter:
                continue
            score = inter / len(a_tokens | b_tokens)
            if score >= 0.8:
                scored.append((round(score, 3), key))
    if not scored:
        result = {
            "match_status": "unmatched", "match_method": "", "match_score": "0.000",
            "candidate_count": 0, "canonical": "", "race": "", "seasons": [],
            "rows": 0, "stage_rows": 0,
        }
        cache[cache_key] = result
        return result
    scored.sort(reverse=True)
    top = scored[0][0]
    tied = [key for score, key in scored if score == top]
    if len(tied) > 1:
        result = {
            "match_status": "ambiguous", "match_method": "", "match_score": f"{top:.3f}",
            "candidate_count": len(tied), "canonical": "", "race": "", "seasons": [],
            "rows": 0, "stage_rows": 0,
        }
        cache[cache_key] = result
        return result
    b = bases[tied[0]]
    result = {
        "match_status": "matched", "match_method": "token_match",
        "match_score": f"{top:.3f}", "candidate_count": len(scored), **b,
    }
    cache[cache_key] = result
    return result


def team_norm(text: str | None) -> str:
    s = unicodedata.normalize("NFKD", text or "")
    s = s.encode("ascii", "ignore").decode("ascii").lower()
    s = s.replace("&", " and ").replace("//", " ").replace("–", "-").replace("—", "-")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def strip_team_word(normalized: str) -> str:
    toks = normalized.split()
    if toks and toks[0] == "team":
        toks = toks[1:]
    if toks and toks[-1] == "team":
        toks = toks[:-1]
    return " ".join(toks)


def build_registry_index():
    registry = list(csv.DictReader(TEAM_REGISTRY.open(encoding="utf-8", newline="")))
    index: dict[str, list[tuple[str, str, tuple[bool, bool]]]] = defaultdict(list)
    for row in registry:
        base = team_norm(row["display_name"])
        core = strip_team_word(base)
        flags = (bool(TEAM_WOMEN.search(base)), bool(TEAM_DEV.search(base)))
        record = (row["team_id"], row["display_name"], flags)
        for key in {base, core}:
            if record not in index[key]:
                index[key].append(record)
    return registry, index


def match_team(
    name: str,
    women_rows: int,
    men_rows: int,
    mixed_rows: int,
    index: dict[str, list[tuple[str, str, tuple[bool, bool]]]],
) -> dict:
    base = team_norm(name)
    core = strip_team_word(base)
    dev_flag = bool(TEAM_DEV.search(base))
    if women_rows > 0 and men_rows == 0 and mixed_rows == 0:
        gender_scope = "women"
    elif men_rows > 0 and women_rows == 0 and mixed_rows == 0:
        gender_scope = "men"
    elif women_rows == 0 and men_rows == 0 and mixed_rows == 0:
        gender_scope = "unknown"
    else:
        gender_scope = "mixed"
    women_flag = gender_scope == "women"
    mixed_gender = gender_scope == "mixed"
    keys_to_check = {base, core, core + " women", base + " women"}

    if mixed_gender and any(index.get(k) for k in keys_to_check):
        return {
            "gender_scope": gender_scope, "match_status": "ambiguous_gender",
            "match_method": "ambiguous_gender", "team_id": "", "display_name": "",
            "match_score": "0.000", "candidate_count": len(
                {x[0] for k in keys_to_check for x in index.get(k, [])}
            ),
            "reason": "mixed men's and women's rows; registry has matching name entry/entries",
        }

    keys = [base, core]
    if women_flag:
        keys = [core + " women", base + " women", base, core]
    candidates = []
    for key in keys:
        for team_id, display_name, flags in index.get(key, []):
            reg_women, reg_dev = flags
            if dev_flag != reg_dev:
                continue
            candidates.append((team_id, display_name, key, reg_women))
    if women_flag:
        women_candidates = [c for c in candidates if c[3]]
        if women_candidates:
            candidates = women_candidates
    unique = {c[0]: c for c in candidates}
    if len(unique) == 1:
        team_id, display_name, key, reg_women = next(iter(unique.values()))
        if women_flag and reg_women:
            method = "gender_resolved"
        elif key == core and base != core:
            method = "exact_core"
        else:
            method = "exact_normalized"
        return {
            "gender_scope": gender_scope, "match_status": "matched",
            "match_method": method, "team_id": team_id, "display_name": display_name,
            "match_score": "1.000", "candidate_count": 1, "reason": "",
        }
    if len(unique) > 1:
        return {
            "gender_scope": gender_scope, "match_status": "ambiguous",
            "match_method": "ambiguous", "team_id": "", "display_name": "",
            "match_score": "0.000", "candidate_count": len(unique),
            "reason": "multiple registry team_ids match the normalised name",
        }
    return {
        "gender_scope": gender_scope, "match_status": "unmatched",
        "match_method": "unmatched", "team_id": "", "display_name": "",
        "match_score": "0.000", "candidate_count": 0,
        "reason": "no exact-normalised or core-name registry match; no fuzzy guess",
    }


def main() -> int:
    for path in (CORPUS, DEPOSIT_RACE, API_EVENTS, API_PLACEMENTS, DEPOSIT_RAW, TEAM_REGISTRY):
        if not path.exists():
            raise SystemExit(f"missing input: {path.relative_to(ROOT)}")
    day = date.today().isoformat()
    bases = build_corpus_index()
    race_cache: dict = {}
    race_rows: list[dict] = []

    # ---- DT-117: UCI 2010-2020 deposit race-year rows (DT-007) ----
    deposit = list(csv.DictReader(DEPOSIT_RACE.open(encoding="utf-8", newline="")))
    for row in deposit:
        extra = set()
        if row.get("gender") == "F":
            extra.add("women")
        if "Junior" in row.get("category", ""):
            extra.add("junior")
        if "Under 23" in row.get("category", "") or "U23" in row.get("category", ""):
            extra.add("u23")
        m = match_race(row["competition"], extra, bases, race_cache)
        key = "|".join(
            row.get(k, "") for k in ("year", "competition", "class_code", "gender", "category", "discipline")
        )
        race_rows.append({
            "source_id": "DS-006", "source_table": "DT-007", "unit": "race-year",
            "season": row["year"], "uci_join_key": key, "uci_race": row["competition"],
            "country_code": row.get("location", ""), "class_code": row.get("class_code", ""),
            "class_name": row.get("classification", ""), "gender": row.get("gender", ""),
            "category": row.get("category", ""), "discipline": row.get("discipline", ""),
            "match_status": m["match_status"], "match_method": m["match_method"],
            "match_score": m["match_score"], "candidate_count": m["candidate_count"],
            "corpus_canonical": m["canonical"], "corpus_race": m["race"],
            "corpus_seasons": ";".join(m["seasons"]), "corpus_rows": m["rows"],
            "corpus_stage_rows": m["stage_rows"],
            "corpus_same_season": "yes" if m["canonical"] and row["year"] in m["seasons"] else "no",
        })

    # ---- DT-117: UCI API 2024-2026 competition-season rows (DT-109) ----
    api_events = list(csv.DictReader(API_EVENTS.open(encoding="utf-8", newline="")))
    comps: dict[tuple[str, str], dict] = {}
    comp_categories: dict[tuple[str, str], Counter] = defaultdict(Counter)
    comp_classes: dict[tuple[str, str], Counter] = defaultdict(Counter)
    for row in api_events:
        key = (row["season"], row["competition_id"])
        comps.setdefault(key, row)
        comp_categories[key][row.get("category_name", "")] += 1
        comp_classes[key][(row.get("class_code", ""), row.get("class_name", ""))] += 1
    for key in sorted(comps, key=lambda k: (k[0], comps[k]["competition_name"], k[1])):
        row = comps[key]
        cats = comp_categories[key]
        total = sum(cats.values())
        women_rows = sum(v for c, v in cats.items() if c.startswith("Women"))
        men_rows = sum(v for c, v in cats.items() if c.startswith("Men"))
        mixed_rows = sum(v for c, v in cats.items() if not c.startswith(("Men", "Women")))
        if women_rows > total / 2:
            gender = "Women"
            extra = {"women"}
        elif men_rows > total / 2:
            gender = "Men"
            extra = set()
        else:
            gender = "Mixed"
            extra = set()
        if sum(v for c, v in cats.items() if "Junior" in c) > total / 2:
            extra.add("junior")
            category = "Junior"
        elif sum(v for c, v in cats.items() if "Under 23" in c) > total / 2:
            extra.add("u23")
            category = "Under 23"
        else:
            category = "Elite" if sum(v for c, v in cats.items() if c.endswith("Elite")) > total / 2 else "Mixed"
        m = match_race(row["competition_name"], extra, bases, race_cache)
        class_code, class_name = comp_classes[key].most_common(1)[0][0]
        race_rows.append({
            "source_id": "SRC-054", "source_table": "DT-109", "unit": "competition-season",
            "season": row["season"], "uci_join_key": row["competition_id"],
            "uci_race": row["competition_name"], "country_code": row.get("country_code", ""),
            "class_code": class_code, "class_name": class_name, "gender": gender,
            "category": category, "discipline": "Road",
            "match_status": m["match_status"], "match_method": m["match_method"],
            "match_score": m["match_score"], "candidate_count": m["candidate_count"],
            "corpus_canonical": m["canonical"], "corpus_race": m["race"],
            "corpus_seasons": ";".join(m["seasons"]), "corpus_rows": m["rows"],
            "corpus_stage_rows": m["stage_rows"],
            "corpus_same_season": "yes" if m["canonical"] and row["season"] in m["seasons"] else "no",
        })

    race_rows.sort(key=lambda r: (r["source_id"], r["season"], r["uci_race"], r["uci_join_key"]))
    with RACE_OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=RACE_COLUMNS, lineterminator="\r\n")
        w.writeheader()
        w.writerows(race_rows)

    def race_summary(rows: list[dict]) -> dict:
        status = Counter(r["match_status"] for r in rows)
        methods = Counter(r["match_method"] for r in rows if r["match_method"])
        return {
            "rows": len(rows),
            "matched": status.get("matched", 0),
            "unmatched": status.get("unmatched", 0),
            "ambiguous": status.get("ambiguous", 0),
            "methods": dict(sorted(methods.items())),
            "matched_share_pct": round(100 * status.get("matched", 0) / len(rows), 1) if rows else 0.0,
            "same_season_matches": sum(1 for r in rows if r["corpus_same_season"] == "yes"),
            "same_season_eligible": sum(
                1 for r in rows if r["source_id"] == "DS-006" and 2017 <= int(r["season"]) <= 2023
            ),
        }

    deposit_rows = [r for r in race_rows if r["source_id"] == "DS-006"]
    api_rows = [r for r in race_rows if r["source_id"] == "SRC-054"]
    race_summary_all = {
        "units": len(race_rows),
        "corpus_canonical_races": len(bases),
        "api_2024_2026": race_summary(api_rows),
        "deposit_2010_2020": race_summary(deposit_rows),
        "note": "API seasons 2024-2026 postdate the corpus (2017-2023); API matches are name-only crosswalks, not edition joins.",
    }
    race_meta = {
        "id": "DT-117",
        "path": "data/derived/uci-race-corpus-matches.csv",
        "recipe": "scripts/uci_join.py",
        "inputs": [
            {"id": "DT-003", "path": "data/derived/corpus.csv"},
            {"id": "DT-007", "path": "data/derived/uci-road-race-years.csv"},
            {"id": "DT-109", "path": "data/derived/uci-road-2024-2026.csv"},
            {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
            {"id": "DS-031", "path": "data/raw/uci/api/placements_2024_2026.csv.gz"},
        ],
        "licence": "CC BY 4.0 (UGent corpus and UCI deposit); official-facts (UCI Competition API)",
        "generated": day,
        "rules": [
            "one row per UCI race unit: API competition-season 2024-2026 (key season+competition_id) or deposit race-year 2010-2020 (key year+competition+class_code+gender+category+discipline)",
            "case/accent/punctuation-normalised canonical race names; leading years, edition ordinals and stage/prologue suffixes removed",
            "gender and junior/U23 flags must agree between the UCI unit and the corpus race",
            "match methods: canonical exact, part exact (slash-separated race names), token Jaccard >= 0.80; ties become ambiguous and stay blank",
            "corpus_seasons, corpus_rows and corpus_stage_rows describe the matched corpus base name; no edition is invented where the corpus has no season",
            "unmatched and ambiguous rows keep empty corpus fields; no fuzzy guess is forced",
        ],
        "coverage": race_summary_all,
    }
    write_meta(RACE_OUT, RACE_META, race_meta)

    # ---- DT-118: team names to team registry ----
    registry, reg_index = build_registry_index()
    team_rows: list[dict] = []
    api_total_rows = 0
    api_empty_rows = 0
    api_team_rows: Counter = Counter()
    api_team_cats: dict[str, Counter] = defaultdict(Counter)
    with gzip.open(API_PLACEMENTS, "rt", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            api_total_rows += 1
            name = clean(row.get("team_name"))
            if not name:
                api_empty_rows += 1
                continue
            api_team_rows[name] += 1
            api_team_cats[name][row.get("category_name", "")] += 1
    for name in sorted(api_team_rows):
        cats = api_team_cats[name]
        w = sum(v for c, v in cats.items() if c.startswith("Women"))
        m = sum(v for c, v in cats.items() if c.startswith("Men"))
        x = sum(v for c, v in cats.items() if not c.startswith(("Men", "Women")))
        mm = match_team(name, w, m, x, reg_index)
        team_rows.append({
            "source_id": "DS-031", "source_table": "placements_2024_2026", "team_name": name,
            "team_rows": api_team_rows[name], **{
                k: mm[k] for k in ("gender_scope", "match_status", "match_method", "team_id",
                                   "display_name", "match_score", "candidate_count", "reason")
            },
        })

    dep_total_rows = 0
    dep_missing_rows = 0
    dep_team_rows: Counter = Counter()
    dep_team_gender: dict[str, Counter] = defaultdict(Counter)
    with DEPOSIT_RAW.open(encoding="utf-8", errors="replace", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            if clean(row.get("sport")).lower() != "road":
                continue
            year = clean(row.get("year"))
            if not year.isdigit() or not (2010 <= int(year) <= 2020):
                continue
            dep_total_rows += 1
            name = clean(row.get("team"))
            if not name or name.upper() in ("NA", "N/A", "NAN", "-"):
                dep_missing_rows += 1
                continue
            dep_team_rows[name] += 1
            g = clean(row.get("gender")).upper()
            dep_team_gender[name]["women" if g in ("F", "W", "FEMALE", "WOMEN") else "men" if g in ("M", "H", "MALE", "MEN") else "other"] += 1
    for name in sorted(dep_team_rows):
        g = dep_team_gender[name]
        mm = match_team(name, g["women"], g["men"], g["other"], reg_index)
        team_rows.append({
            "source_id": "DS-006", "source_table": "results_2021_10_08", "team_name": name,
            "team_rows": dep_team_rows[name], **{
                k: mm[k] for k in ("gender_scope", "match_status", "match_method", "team_id",
                                   "display_name", "match_score", "candidate_count", "reason")
            },
        })
    team_rows.sort(key=lambda r: (r["source_id"], r["team_name"]))
    with TEAM_OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=TEAM_COLUMNS, lineterminator="\r\n")
        w.writeheader()
        w.writerows(team_rows)

    def team_summary(rows: list[dict], total_rows: int, missing_rows: int, nonempty_rows: int) -> dict:
        status = Counter(r["match_status"] for r in rows)
        methods = Counter(r["match_method"] for r in rows if r["match_method"])
        return {
            "distinct_team_strings": len(rows),
            "team_rows_nonempty": nonempty_rows,
            "missing_or_empty_team_rows": missing_rows,
            "total_rows_scanned": total_rows,
            "matched_distinct": status.get("matched", 0),
            "matched_rows": sum(int(r["team_rows"]) for r in rows if r["match_status"] == "matched"),
            "ambiguous_gender_distinct": status.get("ambiguous_gender", 0),
            "ambiguous_gender_rows": sum(int(r["team_rows"]) for r in rows if r["match_status"] == "ambiguous_gender"),
            "ambiguous_distinct": status.get("ambiguous", 0),
            "unmatched_distinct": status.get("unmatched", 0),
            "methods": dict(sorted(methods.items())),
        }

    api_team_summary = team_summary(
        [r for r in team_rows if r["source_id"] == "DS-031"],
        api_total_rows, api_empty_rows, sum(api_team_rows.values()),
    )
    dep_team_summary = team_summary(
        [r for r in team_rows if r["source_id"] == "DS-006"],
        dep_total_rows, dep_missing_rows, sum(dep_team_rows.values()),
    )
    team_meta = {
        "id": "DT-118",
        "path": "data/derived/uci-team-registry-matches.csv",
        "recipe": "scripts/uci_join.py",
        "inputs": [
            {"id": "DS-031", "path": "data/raw/uci/api/placements_2024_2026.csv.gz"},
            {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
            {"id": "team-registry", "path": "data/derived/team-registry.csv"},
        ],
        "licence": "CC BY 4.0 (UCI deposit); official-facts (UCI Competition API); owner-authored (team registry)",
        "generated": day,
        "rules": [
            "one row per distinct UCI team string per source: Competition API placements 2024-2026 (DS-031) and 2010-2020 road deposit rows (DS-006)",
            "team names are case/accent/punctuation-normalised; a leading/trailing TEAM word is ignored for core matching",
            "development/continental/U23/junior and women flags must agree with the registry name; a mixed men's/women's string is left ambiguous_gender when the registry has a matching name",
            "matched, ambiguous and unmatched rows are all kept; blank team_id means no guessed match",
            "name-level join only: team-registry has 72 Kit Index entries with no season or gender attribute and includes some federations/non-team entries; match rate reflects that scope",
        ],
        "coverage": {
            "registry_entries": len(registry),
            "team_strings": len(team_rows),
            "api_placements_2024_2026": api_team_summary,
            "deposit_road_2010_2020": dep_team_summary,
        },
    }
    write_meta(TEAM_OUT, TEAM_META, team_meta)

    # ---- refresh register rows ----
    with REGISTER.open(encoding="utf-8", newline="") as fh:
        register = list(csv.DictReader(fh))
        fields = list(register[0].keys())
    by_id = {r["id"]: r for r in register}

    def upsert(row: dict) -> None:
        full = {k: row.get(k, "") for k in fields}
        if row["id"] in by_id:
            by_id[row["id"]].update(full)
        else:
            register.append(full)
            by_id[row["id"]] = full

    api_r = race_summary_all["api_2024_2026"]
    dep_r = race_summary_all["deposit_2010_2020"]
    upsert({
        "id": "DT-117", "kind": "derived",
        "name": "UCI race-name crosswalk to the UGent corpus (2010-2026)",
        "url": "data/derived/uci-race-corpus-matches.csv",
        "licence": "CC BY 4.0 (UGent corpus and UCI deposit); official-facts (UCI Competition API)",
        "class": "B", "retrieved": day, "sha256": race_meta["output_sha256"],
        "coverage": (
            f"{len(race_rows)} UCI race units: API 2024-2026 {api_r['matched']}/{api_r['rows']} matched "
            f"({api_r['unmatched']} unmatched, {api_r['ambiguous']} ambiguous); deposit 2010-2020 "
            f"{dep_r['matched']}/{dep_r['rows']} matched ({dep_r['unmatched']} unmatched, {dep_r['ambiguous']} ambiguous); "
            f"{dep_r['same_season_matches']} deposit matches share a corpus season; API same-season 0 (corpus ends 2023)"
        ),
        "notes": (
            "Produced by scripts/uci_join.py from DT-003, DT-007 and DT-109. Name-level crosswalk: "
            "leading years/ordinals/stage suffixes removed, gender and junior/U23 flags must agree; "
            "match methods canonical, part_exact and token Jaccard >= 0.80; ambiguous/unmatched stay blank. "
            "Closes the §25 join task for corpus.csv; no edition or winner is invented."
        ),
        "refresh_grade": "R4", "last_verified": day, "next_due": "", "usage_basis": "open-licence",
    })
    upsert({
        "id": "DT-118", "kind": "derived",
        "name": "UCI team-name matches to the team registry (2010-2026)",
        "url": "data/derived/uci-team-registry-matches.csv",
        "licence": "CC BY 4.0 (UCI deposit); official-facts (UCI Competition API); owner-authored (team registry)",
        "class": "B", "retrieved": day, "sha256": team_meta["output_sha256"],
        "coverage": (
            f"{len(team_rows)} distinct team strings: API {api_team_summary['matched_distinct']}/{api_team_summary['distinct_team_strings']} "
            f"matched ({api_team_summary['matched_rows']}/{api_team_summary['team_rows_nonempty']} non-empty team rows; "
            f"{api_team_summary['ambiguous_gender_distinct']} ambiguous_gender, {api_team_summary['unmatched_distinct']} unmatched); "
            f"deposit {dep_team_summary['matched_distinct']}/{dep_team_summary['distinct_team_strings']} matched "
            f"({dep_team_summary['matched_rows']}/{dep_team_summary['team_rows_nonempty']} non-empty team rows; "
            f"{dep_team_summary['ambiguous_gender_distinct']} ambiguous_gender, {dep_team_summary['unmatched_distinct']} unmatched)"
        ),
        "notes": (
            "Produced by scripts/uci_join.py from DS-031, DS-006 and team-registry.csv. Name-level "
            "join with exact-normalised/core-name/gender-resolved matches only; no fuzzy guesses; "
            "mixed men's/women's rows and unmatched names keep blank team_id. Team registry has 72 "
            "Kit Index entries with no season or gender attribute and includes non-team entries; "
            "match rates reflect that scope and are not season-resolved entity resolution. "
            "Closes the §25 join task for team-registry.csv."
        ),
        "refresh_grade": "R4", "last_verified": day, "next_due": "", "usage_basis": "open-licence",
    })
    with REGISTER.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(register)

    print(f"DT-117 {len(race_rows)} rows: API {api_r['matched']}/{api_r['rows']} matched; "
          f"deposit {dep_r['matched']}/{dep_r['rows']} matched ({dep_r['same_season_matches']} same-season)")
    print(f"DT-118 {len(team_rows)} rows: API {api_team_summary['matched_distinct']}/"
          f"{api_team_summary['distinct_team_strings']} strings, "
          f"{api_team_summary['matched_rows']}/{api_team_summary['team_rows_nonempty']} rows; "
          f"deposit {dep_team_summary['matched_distinct']}/{dep_team_summary['distinct_team_strings']} strings, "
          f"{dep_team_summary['matched_rows']}/{dep_team_summary['team_rows_nonempty']} rows")
    print(f"register: {len(register)} rows; DT-117 and DT-118 refreshed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
