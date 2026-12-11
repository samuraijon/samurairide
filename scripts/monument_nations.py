#!/usr/bin/env python3
"""DT-079: who takes the monument top-ten places, by decade (study A6).

Input   data/derived/pre2010-top10.csv   (DT-020, 4,868 top-ten placings)
Output  data/derived/monument-nations.csv
        data/derived/monument-nations.meta.json
        verification/monument-nations.txt

A6 was blocked because DT-020 was described as contaminated. It is not: every
row has a numeric rank and a rider. What it does have is a top-ten ceiling, 576
rows with no nationality, and 13 editions whose source table stopped below five
places. This recipe applies one written cleaning rule and stops if the rule no
longer holds, so the chart cannot quietly widen its own sample.
"""

from __future__ import annotations

import collections
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/derived/pre2010-top10.csv"
OUT = ROOT / "data/derived/monument-nations.csv"
META = ROOT / "data/derived/monument-nations.meta.json"
VERIFY = ROOT / "verification/monument-nations.txt"

MONUMENTS = [
    "Milan–San Remo",
    "Tour of Flanders",
    "Paris–Roubaix",
    "Liège–Bastogne–Liège",
    "Giro di Lombardia",
]
GROUPS = {
    "be": "BEL",
    "it": "ITA",
    "fr": "FRA",
    "nl": "NED",
    "ch": "SUI",
}
MIN_PLACINGS = 5


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    held = list(csv.DictReader(SRC.open(encoding="utf-8")))
    monuments = [r for r in held if r["race"] in MONUMENTS]
    if {r["race"] for r in monuments} != set(MONUMENTS):
        raise SystemExit("DT-020 no longer holds all five men's monuments")

    per_edition = collections.Counter((r["race"], r["year"]) for r in monuments)
    keep_editions = {k for k, n in per_edition.items() if n >= MIN_PLACINGS}
    dropped_editions = len(per_edition) - len(keep_editions)

    clean = []
    for r in monuments:
        if (r["race"], r["year"]) not in keep_editions:
            continue
        rank = r["rank"].strip()
        if not rank.isdigit() or not 1 <= int(rank) <= 10:
            raise SystemExit(f"non top-ten rank in a kept edition: {r['race']} {r['year']}")
        if r["rider"].strip() in ("", "–", "-"):
            continue
        clean.append(r)

    for key in keep_editions:
        winners = [r for r in clean if (r["race"], r["year"]) == key and r["rank"].strip() == "1"]
        if len(winners) != 1:
            raise SystemExit(f"edition without exactly one winner: {key}")

    by_decade: dict[int, list[dict]] = collections.defaultdict(list)
    for r in clean:
        by_decade[(int(r["year"]) // 10) * 10].append(r)

    rows = []
    for decade in sorted(by_decade):
        held_rows = by_decade[decade]
        known = [r for r in held_rows if r["nationality"].strip()]
        counts = collections.Counter(r["nationality"] for r in known)
        total = len(known)
        if not total:
            continue
        row = {
            "decade": decade,
            "decade_label": f"{decade}s",
            "editions": len({(r["race"], r["year"]) for r in held_rows}),
            "placings": len(held_rows),
            "with_nationality": total,
            "nations": len(counts),
        }
        grouped = 0
        for key, code in GROUPS.items():
            row[key] = counts.get(code, 0)
            grouped += row[key]
        row["other"] = total - grouped
        for key in (*GROUPS, "other"):
            row[f"{key}_pct"] = round(100 * row[key] / total, 1)
        rows.append(row)

    fields = [
        "decade", "decade_label", "editions", "placings", "with_nationality", "nations",
        "be", "it", "fr", "nl", "ch", "other",
        "be_pct", "it_pct", "fr_pct", "nl_pct", "ch_pct", "other_pct",
    ]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "id": "DT-079",
        "path": "data/derived/monument-nations.csv",
        "recipe": "scripts/monument_nations.py",
        "inputs": [{"id": "DT-020", "path": "data/derived/pre2010-top10.csv"}],
        "output_sha256": sha(OUT),
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "CC BY-SA 4.0 (inherited from SRC-014)",
        "chart_payload": None,
        "rules": [
            "the five men's monuments only; women's races and the World Championships are excluded",
            f"a race-year is kept when its source table holds at least {MIN_PLACINGS} ranked placings",
            "ranks 1-10 only; a row with no rider is dropped",
            "a row with no nationality is excluded from the shares, not guessed",
            "each kept edition must still have exactly one rank-1 row",
            "group shares are percentages of placings with a recorded nationality, rounded to 0.1",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    first, last = rows[0], rows[-1]
    lines = [
        f"editions kept: {len(keep_editions)} of {len(per_edition)} ({dropped_editions} below {MIN_PLACINGS} placings)",
        f"placings kept: {len(clean)} of {len(monuments)} monument rows",
        f"placings with a nationality: {sum(r['with_nationality'] for r in rows)}",
        f"decades: {len(rows)}, {first['decade']}s to {last['decade']}s",
    ]
    for r in rows:
        lines.append(
            f"{r['decade_label']}: {r['editions']} editions, n={r['with_nationality']}, "
            f"BEL {r['be_pct']}% ITA {r['it_pct']}% FRA {r['fr_pct']}% NED {r['nl_pct']}% "
            f"SUI {r['ch_pct']}% other {r['other_pct']}%, {r['nations']} nations"
        )
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
