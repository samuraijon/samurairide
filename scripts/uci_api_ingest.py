#!/usr/bin/env python3
"""Turn the UCI Competition API fetch into a committed event table.

Input  data/raw/uci/api/competitions_<season>.json
       data/raw/uci/api/details_<season>.jsonl.gz
       data/raw/uci/api/results_<season>.jsonl.gz
Output data/derived/uci-road-2024-2026.csv       (DT-109) one row per event
       data/derived/uci-road-2024-2026.meta.json
       data/raw/uci/api/placements_2024_2026.csv.gz  one row per rider result

The event table carries the official competition, race and event metadata plus
the result count, ranked count and winner. The placements file keeps every
rider row (rank, mark, riderRef, name, team, age, nationality, result, points)
for later analysis; it stays gitignored because it is large.

Run: python3 scripts/uci_api_ingest.py
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/uci/api"
OUT = ROOT / "data/derived/uci-road-2024-2026.csv"
META = ROOT / "data/derived/uci-road-2024-2026.meta.json"
PLACEMENTS = RAW / "placements_2024_2026.csv.gz"
SEASONS = (2024, 2025, 2026)
SOURCE = "SRC-054"
LICENCE = "official-facts"

EVENT_COLUMNS = [
    "season", "competition_id", "competition_code", "competition_name",
    "class_code", "class_name", "country_code", "country_name",
    "competition_start_date", "competition_end_date",
    "race_id", "race_name", "category_code", "category_name",
    "race_type_code", "race_type_name",
    "event_id", "event_name", "event_date",
    "classification_code", "classification_name",
    "results_count", "ranked_count",
    "winner_name", "winner_team", "winner_nationality", "winner_result", "winner_points",
    "source_id", "licence",
]

PLACEMENT_COLUMNS = [
    "season", "competition_id", "competition_code", "competition_name",
    "class_code", "class_name", "country_code", "country_name",
    "race_id", "race_name", "category_code", "category_name",
    "race_type_code", "race_type_name",
    "event_id", "event_name", "event_date",
    "classification_code", "classification_name",
    "rank", "mark", "rider_ref", "first_name", "last_name", "team_name",
    "age", "nationality", "nationality_name", "result", "points",
]


def load_jsonl_gz(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            obj = json.loads(line)
            out[obj["competition_id"]] = obj["response"]
    return out


def load_results(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            obj = json.loads(line)
            out[obj["event_id"]] = obj
    return out


def main() -> int:
    event_rows: list[dict] = []
    placement_rows = 0
    seasons_seen: Counter = Counter()
    competitions_seen: set[str] = set()
    events_seen: set[str] = set()
    riders_seen: set[str] = set()
    results_total = ranked_total = 0
    missing_detail = 0

    summary_path = RAW / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    completed = set((summary.get("seasons") or {}).keys())
    with gzip.open(PLACEMENTS, "wt", encoding="utf-8", newline="") as pfh:
        pw = csv.DictWriter(pfh, fieldnames=PLACEMENT_COLUMNS, lineterminator="\n")
        pw.writeheader()
        for season in SEASONS:
            comp_path = RAW / f"competitions_{season}.json"
            if not comp_path.exists():
                print(f"skip {season}: {comp_path.name} missing")
                continue
            if str(season) not in completed:
                print(f"skip {season}: fetch not complete in summary.json")
                continue
            comps = json.loads(comp_path.read_text(encoding="utf-8")).get("items", [])
            details = load_jsonl_gz(RAW / f"details_{season}.jsonl.gz")
            results = load_results(RAW / f"results_{season}.jsonl.gz")
            for comp in comps:
                cid = comp["id"]
                detail = details.get(cid)
                if not detail:
                    missing_detail += 1
                    continue
                competitions_seen.add(cid)
                seasons_seen[season] += 1
                for race in detail.get("races", []) or []:
                    rid = race.get("id", "")
                    for ev in race.get("events", []) or []:
                        eid = ev.get("id", "")
                        res_obj = results.get(eid)
                        if not res_obj:
                            continue
                        rows = res_obj.get("response", {}).get("results", []) or []
                        events_seen.add(eid)
                        ranked = [r for r in rows if r.get("rank") is not None]
                        winner = next((r for r in rows if r.get("rank") == 1), None)
                        results_total += len(rows)
                        ranked_total += len(ranked)
                        for r in rows:
                            if r.get("riderRef"):
                                riders_seen.add(str(r["riderRef"]))
                        event_rows.append({
                            "season": season,
                            "competition_id": cid,
                            "competition_code": detail.get("code") or comp.get("code") or "",
                            "competition_name": detail.get("name") or comp.get("name") or "",
                            "class_code": detail.get("classCode") or comp.get("classCode") or "",
                            "class_name": detail.get("className") or comp.get("className") or "",
                            "country_code": detail.get("countryCode") or comp.get("countryCode") or "",
                            "country_name": detail.get("countryName") or comp.get("countryName") or "",
                            "competition_start_date": detail.get("startDate") or comp.get("startDate") or "",
                            "competition_end_date": detail.get("endDate") or comp.get("endDate") or "",
                            "race_id": rid,
                            "race_name": race.get("name") or "",
                            "category_code": race.get("categoryCode") or "",
                            "category_name": race.get("categoryName") or "",
                            "race_type_code": race.get("raceTypeCode") or "",
                            "race_type_name": race.get("raceTypeName") or "",
                            "event_id": eid,
                            "event_name": ev.get("name") or "",
                            "event_date": ev.get("date") or "",
                            "classification_code": ev.get("classificationCode") or "",
                            "classification_name": ev.get("classificationName") or "",
                            "results_count": len(rows),
                            "ranked_count": len(ranked),
                            "winner_name": (f"{winner.get('firstName') or ''} {winner.get('lastName') or ''}".strip() if winner else ""),
                            "winner_team": (winner.get("teamName") or "") if winner else "",
                            "winner_nationality": (winner.get("nationality") or "") if winner else "",
                            "winner_result": (winner.get("result") or "") if winner else "",
                            "winner_points": (winner.get("points") if winner and winner.get("points") is not None else ""),
                            "source_id": SOURCE,
                            "licence": LICENCE,
                        })
                        for r in rows:
                            placement_rows += 1
                            pw.writerow({
                                "season": season,
                                "competition_id": cid,
                                "competition_code": detail.get("code") or "",
                                "competition_name": detail.get("name") or "",
                                "class_code": detail.get("classCode") or "",
                                "class_name": detail.get("className") or "",
                                "country_code": detail.get("countryCode") or "",
                                "country_name": detail.get("countryName") or "",
                                "race_id": rid,
                                "race_name": race.get("name") or "",
                                "category_code": race.get("categoryCode") or "",
                                "category_name": race.get("categoryName") or "",
                                "race_type_code": race.get("raceTypeCode") or "",
                                "race_type_name": race.get("raceTypeName") or "",
                                "event_id": eid,
                                "event_name": ev.get("name") or "",
                                "event_date": ev.get("date") or "",
                                "classification_code": ev.get("classificationCode") or "",
                                "classification_name": ev.get("classificationName") or "",
                                "rank": r.get("rank") if r.get("rank") is not None else "",
                                "mark": r.get("mark") or "",
                                "rider_ref": r.get("riderRef") or "",
                                "first_name": r.get("firstName") or "",
                                "last_name": r.get("lastName") or "",
                                "team_name": r.get("teamName") or "",
                                "age": r.get("age") if r.get("age") is not None else "",
                                "nationality": r.get("nationality") or "",
                                "nationality_name": r.get("nationalityName") or "",
                                "result": r.get("result") or "",
                                "points": r.get("points") if r.get("points") is not None else "",
                            })

    event_rows.sort(key=lambda r: (r["season"], r["event_date"], r["competition_name"], r["race_name"], r["event_name"], r["event_id"]))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=EVENT_COLUMNS, lineterminator="\r\n")
        w.writeheader()
        w.writerows(event_rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    p_digest = hashlib.sha256(PLACEMENTS.read_bytes()).hexdigest()

    meta = {
        "id": "DT-109",
        "path": "data/derived/uci-road-2024-2026.csv",
        "recipe": "scripts/uci_api_ingest.py",
        "inputs": [
            {"id": "SRC-054", "path": "https://uci-competition.tech.uci.ch/api"},
            {"id": "DS-031", "path": "data/raw/uci/api/"},
        ],
        "output_sha256": digest,
        "rows": len(event_rows),
        "licence": "official-facts (UCI Competition API)",
        "generated": "2026-12-18",
        "rules": [
            "one row per UCI road event with at least one result row, seasons 2024-2026",
            "season is the UCI seasonYear; event_date is the event date from the API",
            "results_count counts every result row including DNF/DNS/DSQ marks; ranked_count counts rows with a numeric rank",
            "winner is the rank-1 row; no winner is invented when no rank-1 row exists",
            "placements file data/raw/uci/api/placements_2024_2026.csv.gz holds every rider row; it stays gitignored",
        ],
        "coverage": {
            "seasons": {str(k): v for k, v in sorted(seasons_seen.items())},
            "competitions": len(competitions_seen),
            "events": len(events_seen),
            "result_rows": results_total,
            "ranked_rows": ranked_total,
            "distinct_riders": len(riders_seen),
            "placements_file": "data/raw/uci/api/placements_2024_2026.csv.gz",
            "placements_rows": placement_rows,
            "placements_sha256": p_digest,
            "missing_detail": missing_detail,
        },
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.name}: {len(event_rows):,} events, sha256 {digest}")
    print(f"placements: {placement_rows:,} rows, sha256 {p_digest}")
    print(f"competitions {len(competitions_seen):,}, events {len(events_seen):,}, results {results_total:,}, ranked {ranked_total:,}, riders {len(riders_seen):,}")
    print(f"seasons {dict(sorted(seasons_seen.items()))}, missing detail {missing_detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
