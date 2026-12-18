#!/usr/bin/env python3
"""Turn the UCI Competition API placements into a result-list table (B4 DNF).

The UCI API results file carries several classifications for each race (stage,
points, mountain, youth, ...). This recipe keeps one list per race: the Stage
Classification (`ST`) for each stage of a stage race, and the General
Classification (`FNGE`) for a one-day race. Time trials and team time trials are
left out; the chart is about mass-start individual road races.

For each result list, 2024-2026:

  starters        listed riders minus those marked DNS (did not start)
  finishers       rows with a place and no failure mark
  non_finishers   starters minus finishers
  failure marks   DNF, OTL, ABD, DSQ, LAP, OVL (counted separately)
  no_place        starters with no place and no failure mark (kept, not hidden)

Lists with fewer than 10 starters are dropped because one withdrawal is 10% or
more of the field; the count dropped is recorded in the meta coverage.

Input  data/raw/uci/api/placements_2024_2026.csv.gz   (gitignored; DS-031)
Output data/derived/uci-road-dnf.csv                 (DT-110)
       data/derived/uci-road-dnf.meta.json

Run: python3 scripts/uci_dnf.py
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/uci/api/placements_2024_2026.csv.gz"
OUT = ROOT / "data/derived/uci-road-dnf.csv"
META = ROOT / "data/derived/uci-road-dnf.meta.json"
MIN_STARTERS = 10
FAIL_MARKS = ("DNF", "OTL", "ABD", "DSQ", "LAP", "OVL")
COLUMNS = [
    "season", "list_type", "competition_id", "competition_name", "class_name",
    "category_name", "country_code", "race_id", "race_name", "event_date",
    "starters", "finishers", "non_finishers", "non_finish_pct",
    "dnf", "otl", "abd", "dsq", "lap", "ovl", "no_place", "dns",
]


def clean(text: str | None) -> str:
    return " ".join((text or "").split())


def main() -> int:
    if not RAW.exists():
        raise SystemExit(f"missing {RAW}; run scripts/uci_api_fetch.py and scripts/uci_api_ingest.py first")

    # Pass 1: which competitions are stage races (they carry ST rows).
    has_stage: set[tuple[str, str]] = set()
    with gzip.open(RAW, "rt", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["classification_code"] == "ST":
                has_stage.add((row["season"], row["competition_id"]))

    # Pass 2: one accumulator per main result list (stage or one-day race).
    lists: dict[tuple[str, str, str], dict] = {}
    with gzip.open(RAW, "rt", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            key = (row["season"], row["competition_id"])
            is_stage = key in has_stage
            if is_stage:
                if row["classification_code"] != "ST":
                    continue
            elif row["classification_code"] != "FNGE":
                continue
            if row["race_type_name"] != "Individual Road Race":
                continue
            lk = (row["season"], row["competition_id"], row["race_id"])
            item = lists.get(lk)
            if item is None:
                item = {
                    "season": row["season"],
                    "list_type": "stage" if is_stage else "one-day",
                    "competition_id": row["competition_id"],
                    "competition_name": clean(row["competition_name"]),
                    "class_name": clean(row["class_name"]),
                    "category_name": clean(row["category_name"]),
                    "country_code": row["country_code"],
                    "race_id": row["race_id"],
                    "race_name": clean(row["race_name"]),
                    "event_date": row["event_date"],
                    "rows": 0, "dns": 0, "finishers": 0,
                    "marks": Counter(),
                }
                lists[lk] = item
            rank = (row["rank"] or "").strip()
            mark = (row["mark"] or "").strip()
            item["rows"] += 1
            item["marks"][mark] += 1
            if mark == "DNS":
                item["dns"] += 1
            elif rank.isdigit() and mark not in FAIL_MARKS:
                item["finishers"] += 1

    out_rows: list[dict] = []
    dropped = 0
    for item in lists.values():
        starters = item["rows"] - item["dns"]
        if starters < MIN_STARTERS:
            dropped += 1
            continue
        finishers = item["finishers"]
        non_finishers = starters - finishers
        marks = item["marks"]
        fail_total = sum(marks[m] for m in FAIL_MARKS)
        no_place = non_finishers - fail_total
        if no_place < 0:
            raise SystemExit(f"negative no_place for {item['competition_name']} {item['race_name']}")
        out_rows.append({
            "season": int(item["season"]),
            "list_type": item["list_type"],
            "competition_id": item["competition_id"],
            "competition_name": item["competition_name"],
            "class_name": item["class_name"],
            "category_name": item["category_name"],
            "country_code": item["country_code"],
            "race_id": item["race_id"],
            "race_name": item["race_name"],
            "event_date": item["event_date"],
            "starters": starters,
            "finishers": finishers,
            "non_finishers": non_finishers,
            "non_finish_pct": f"{100 * non_finishers / starters:.2f}",
            "dnf": marks["DNF"],
            "otl": marks["OTL"],
            "abd": marks["ABD"],
            "dsq": marks["DSQ"],
            "lap": marks["LAP"],
            "ovl": marks["OVL"],
            "no_place": no_place,
            "dns": item["dns"],
        })

    out_rows.sort(key=lambda r: (r["season"], r["list_type"], r["competition_name"], r["event_date"], r["race_id"]))
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    by_type: dict[str, dict[str, int]] = {}
    for r in out_rows:
        b = by_type.setdefault(r["list_type"], {"lists": 0, "starters": 0, "finishers": 0, "non_finishers": 0})
        b["lists"] += 1
        b["starters"] += r["starters"]
        b["finishers"] += r["finishers"]
        b["non_finishers"] += r["non_finishers"]
    totals = {k: sum(v[k] for v in by_type.values()) for k in ("lists", "starters", "finishers", "non_finishers")}
    seasons: Counter = Counter()
    for r in out_rows:
        seasons[r["season"]] += 1

    meta = {
        "id": "DT-110",
        "path": "data/derived/uci-road-dnf.csv",
        "recipe": "scripts/uci_dnf.py",
        "inputs": [
            {"id": "SRC-054", "path": "https://uci-competition.tech.uci.ch/api"},
            {"id": "DS-031", "path": "data/raw/uci/api/placements_2024_2026.csv.gz"},
        ],
        "output_sha256": digest,
        "rows": len(out_rows),
        "licence": "official-facts (UCI Competition API)",
        "generated": "2026-12-18",
        "rules": [
            "one row per UCI individual road race result list, seasons 2024-2026",
            "stage races use each stage's Stage Classification (ST); one-day races use General Classification (FNGE)",
            "time trials and team time trials are excluded; only Individual Road Race lists are kept",
            "starters = listed result rows minus DNS rows; finishers = rows with a numeric place and no failure mark",
            "failure marks are DNF, OTL, ABD, DSQ, LAP and OVL; non_finishers = starters minus finishers",
            "lists with fewer than 10 starters are dropped; dropped count is in coverage",
            "no value is imputed; a row with no place and no mark is counted as a non-finisher and shown as no_place",
        ],
        "coverage": {
            "lists": totals["lists"],
            "lists_dropped_small": dropped,
            "one_day_lists": by_type.get("one-day", {}).get("lists", 0),
            "stage_lists": by_type.get("stage", {}).get("lists", 0),
            "starters": totals["starters"],
            "finishers": totals["finishers"],
            "non_finishers": totals["non_finishers"],
            "seasons": len(seasons),
            "placements_rows": sum(1 for _ in gzip.open(RAW, "rt", encoding="utf-8")) - 1,
        },
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for typ in ("one-day", "stage"):
        b = by_type.get(typ, {"lists": 0, "starters": 0, "finishers": 0, "non_finishers": 0})
        rate = 100 * b["non_finishers"] / b["starters"] if b["starters"] else 0
        print(f"{typ:8s} lists {b['lists']:5d} starters {b['starters']:7d} finishers {b['finishers']:7d} non-finishers {b['non_finishers']:6d} rate {rate:.2f}%")
    print(f"all      lists {totals['lists']:5d} starters {totals['starters']:7d} finishers {totals['finishers']:7d} non-finishers {totals['non_finishers']:6d} rate {100 * totals['non_finishers'] / totals['starters']:.2f}%")
    print(f"dropped {dropped} lists with fewer than {MIN_STARTERS} starters")
    print(f"wrote {len(out_rows)} rows to {OUT.relative_to(ROOT)}; sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
