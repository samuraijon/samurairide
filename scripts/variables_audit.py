#!/usr/bin/env python3
"""Phase 2 — the variable audit (variables.csv).

Brief ground rule 7: every analysis lists its banned predictors, and no model
uses a circular variable. This recipe reads every committed derived table and
records, for each column: its type, missingness, range and role. It then adds
the join keys and the banned predictor list that the brief asks for.

  data/variables.csv          one row per variable in every derived table
  docs/data/variable-audit.md a summary that cannot drift from the CSV

Roles are deliberately simple: key (an identifier or join column), outcome (a
published quantity), or descriptive. A banned predictor is a definitional
partner of the outcome, not a statistical judgement.

Run: python3 scripts/variables_audit.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
OUT = ROOT / "data" / "variables.csv"
DOC = ROOT / "docs" / "data" / "variable-audit.md"

KEYS = {
    "year", "season", "date", "race_name", "team_id", "rider", "country", "id",
    "item", "competition", "slug", "name", "team", "edition", "gender",
}
OUTCOME = (
    "speed", "time_s", "seconds", "prize", "eur", "pct", "share", "casualt",
    "finishers", "starters", "ranked_rows", "margin", "weight", "price",
    "rate", "survival", "median", "mean", "score", "count",
)
BANNED = [
    (r"^speed", ["distance_km", "time_s", "winner_time_s", "total_seconds"]),
    (r"(time_s|seconds|_s)$", ["distance_km", "speed_kmh", "average_speed"]),
    (r"margin", ["winner_time_s", "runner_up_seconds", "time_s", "total_seconds"]),
    (r"^ranked_rows$", ["all_rows", "rows"]),
    (r"^finishers$", ["starters", "ranked_rows"]),
    (r"(pct_|share|percent)", ["total", "all_rows", "n"]),
    (r"^price|price_", ["weight", "mass"]),
]
JOIN = {
    "year": "year", "season": "season", "race_name": "race name (normalised)",
    "team_id": "team id", "rider": "rider name", "country": "ISO country",
    "item": "Wikidata QID", "competition": "organiser string",
}


def to_number(text: str) -> float | None:
    text = (text or "").strip().replace(",", "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def col_profile(values: list[str]) -> tuple[str, int, int, str, str]:
    non_null = 0
    distinct: set[str] = set()
    numbers: list[float] = []
    date_like = True
    for v in values:
        t = (v or "").strip()
        if not t:
            continue
        non_null += 1
        if len(distinct) < 5000:
            distinct.add(t)
        n = to_number(t)
        if n is not None:
            numbers.append(n)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
            date_like = False
    if non_null == 0:
        return "empty", 0, 0, "", ""
    if date_like and len(distinct) > 1:
        return "date", non_null, len(distinct), min(distinct), max(distinct)
    if numbers and len(numbers) >= max(1, int(non_null * 0.9)):
        if all(float(n).is_integer() for n in numbers):
            return "int", non_null, len(distinct), f"{min(numbers):.0f}", f"{max(numbers):.0f}"
        return "float", non_null, len(distinct), f"{min(numbers):.4g}", f"{max(numbers):.4g}"
    return "text", non_null, len(distinct), "", ""


def main() -> int:
    rows: list[dict] = []
    tables: list[str] = []
    for path in sorted(DER.glob("*.csv")):
        if path.name in ("variables.csv", "tier0-inventory.csv"):
            continue
        meta_path = path.with_suffix(".meta.json")
        table_id = ""
        licence = ""
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                table_id = meta.get("id", "")
                licence = meta.get("licence", "")
            except Exception:
                pass
        try:
            with open(path, encoding="utf-8", errors="replace", newline="") as fh:
                reader = csv.DictReader(fh)
                headers = reader.fieldnames or []
                data = list(reader)
        except Exception as exc:
            print(f"  skip {path.name}: {exc}")
            continue
        tables.append(path.name)
        for header in headers:
            values = [r.get(header, "") for r in data]
            kind, non_null, distinct, low, high = col_profile(values)
            name = header.strip()
            role = "descriptive"
            if name in KEYS or name.endswith("_id"):
                role = "key"
            elif any(word in name.lower() for word in OUTCOME):
                role = "outcome"
            banned = []
            for pattern, predictors in BANNED:
                if re.search(pattern, name.lower()) and role == "outcome":
                    banned = predictors
                    break
            rows.append({
                "table": path.name,
                "dataset_id": table_id,
                "variable": name,
                "role": role,
                "type": kind,
                "rows": len(data),
                "non_null": non_null,
                "missing_pct": f"{(len(data) - non_null) / len(data) * 100:.1f}" if data else "",
                "distinct": distinct,
                "min": low,
                "max": high,
                "join_key": JOIN.get(name, ""),
                "banned_predictors": ";".join(banned),
                "licence": licence,
            })

    fields = ["table", "dataset_id", "variable", "role", "type", "rows", "non_null",
              "missing_pct", "distinct", "min", "max", "join_key", "banned_predictors", "licence"]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    (DER / "variables.meta.json").write_text(json.dumps({
        "id": "DT-091",
        "path": "data/variables.csv",
        "recipe": "scripts/variables_audit.py",
        "inputs": [{"id": "DT-derived", "path": f"data/derived/{t}"} for t in tables],
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "Mixed; the licence column repeats each table's own licence",
        "rules": [
            "one row per column in every committed derived table",
            "role is key, outcome or descriptive; only outcomes carry banned predictors",
            "a banned predictor is a definitional partner, not a statistical test",
            "empty and missing are counted, never imputed",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    by_role = {}
    for r in rows:
        by_role[r["role"]] = by_role.get(r["role"], 0) + 1
    banned_rows = [r for r in rows if r["banned_predictors"]]
    join_rows = [r for r in rows if r["join_key"]]
    biggest = sorted(tables)[:0]
    table_counts: dict[str, int] = {}
    for r in rows:
        table_counts[r["table"]] = table_counts.get(r["table"], 0) + 1
    biggest = sorted(table_counts.items(), key=lambda kv: kv[1], reverse=True)[:10]

    lines = [
        "# Variable audit (Phase 2)",
        "",
        "> Generated by `scripts/variables_audit.py`. The table is `data/variables.csv`;",
        "> this page summarises it and is rewritten by the same recipe.",
        "",
        "## What it covers",
        "",
        f"- **{len(tables)}** committed derived tables.",
        f"- **{len(rows)}** variables: {by_role.get('key', 0)} keys, "
        f"{by_role.get('outcome', 0)} outcomes, {by_role.get('descriptive', 0)} descriptive.",
        f"- **{len(banned_rows)}** outcome columns carry a banned predictor list.",
        f"- **{len(join_rows)}** columns are documented join keys.",
        "",
        "## Join keys",
        "",
        "| Variable | Means |",
        "|---|---|",
    ]
    for name, meaning in JOIN.items():
        lines.append(f"| `{name}` | {meaning} |")
    lines += [
        "",
        "A key is not a predictor. `year` is a control, never a mechanism; `race_name` is an",
        "organiser string, so a join on it is a normalised name join and its failure rate must be stated.",
        "",
        "## Banned predictors",
        "",
        "| Outcome pattern | Never a predictor | Why |",
        "|---|---|---|",
    ]
    why = {
        "^speed": "speed is distance over time",
        "(time_s|seconds|_s)$": "time is distance over speed",
        "margin": "the margin is the difference of the two times",
        "^ranked_rows$": "ranked rows are a subset of all rows",
        "^finishers$": "finishers and starters are the same denominator",
        "(pct_|share|percent)": "a share already contains its total",
        "^price|price_": "price and mass are the two sides of the same ratio",
    }
    for pattern, predictors in BANNED:
        lines.append(f"| `{pattern}` | {', '.join('`' + p + '`' for p in predictors)} | {why.get(pattern, 'definitional')} |")
    lines += [
        "",
        "## Largest tables",
        "",
        "| Table | Variables |",
        "|---|---|",
    ]
    for table, count in biggest:
        lines.append(f"| `{table}` | {count} |")
    lines += [
        "",
        "## Rules this audit applies",
        "",
        "1. Every derived table is read; a table that cannot be parsed is skipped with a printed reason.",
        "2. A column is `key`, `outcome` or `descriptive`. Only outcomes get banned predictors.",
        "3. Missing values are counted. Nothing is imputed, and no row is dropped here.",
        "4. The bubble chart and the Soup must use this list; a predictor marked banned is a gate failure.",
        "",
        "Phase 2 is complete when this table is read by every model recipe. The Soup dictionary",
        "(`docs/analysis/soup-dictionary.md`) is the first consumer.",
        "",
    ]
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines), encoding="utf-8")

    print(f"{len(tables)} tables, {len(rows)} variables, {len(banned_rows)} with banned predictors")
    print(f"roles: {by_role}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
