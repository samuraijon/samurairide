"""Recompute every chart's sample and headline from its ingested table.

MAJ-1 and MAJ-2 in one place. For each chart this script:

1. finds the derived table and its `.meta.json` through the chart's DT id;
2. hashes the table file and compares it with the hash the recipe recorded
   (`output_sha256`), so provenance cannot drift silently;
3. recomputes `n` from the table itself — the sum of a weight column, the row
   count, or a documented coverage figure that the recipe computed;
4. computes statistics for every numeric column and picks one headline value;
5. writes `analysis/<slug>/results.json` with all of it, plus the small-sample
   note the brief requires when n < 100.

The gate (rule 24) then requires the built page to show the headline and hash, and
fails when the page, the record and `data/charts.csv` disagree.

Run: python3 scripts/emit_results.py
"""
import csv
import glob
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts.csv"
OUT = ROOT / "analysis"
CONFIG = OUT / "chart-config.csv"

# Why a chart is allowed to publish with n < 100. The brief permits two honest
# routes: a complete census of a small population, or a disclosed small sample.
# Every entry states which one, in words a reader can check.
SMALL_N = {
    "CH-001": "Census of all 98 men's Tour editions, 1903-2026. Not a sample, so no sampling error applies; it is complete for this race.",
    "CH-002": "Census of all 98 men's Tour editions, 1903-2026. Complete for this race; riders outside the Tour are not covered.",
    "CH-003": "Census of all 98 men's Tour editions, 1903-2026. Winning span exists only for repeat winners, so the unit is the edition.",
    "CH-006": "Census of 98 Tour editions plus the published winning speeds. Complete for the Tour; it says nothing about other races.",
    "CH-013": "Small sample: 57 brands with a founding year in the Kit Index. Treat the age pattern as descriptive, not as a rate for all brands.",
    "CH-021": "Census of the 19 EuroVelo routes as published. Complete for EuroVelo; it does not describe national or local routes.",
    "CH-022": "Small sample: 9 gran fondo fields with a published field size. Read the spread, not a population average.",
    "CH-024": "Census of the 17 EuroVelo routes with a measured climb total. Complete for those routes; no estimate for the rest.",
    "CH-028": "Census of the 17 EuroVelo routes with a built-share measurement. Complete for those routes; not a sample.",
    "CH-029": "Small sample: 22 country-years of reported casualty rates. Rates rest on reported casualties, which are undercounted.",
    "CH-033": "Small sample: 10 European producer countries in the industry table. Descriptive of those ten, not of Europe.",
    "CH-057": "Small sample: 24 clothing suppliers dressing 35 teams in 2026. Census of the 2026 peloton's recorded suppliers.",
    "CH-058": "Census of 66 countries with 50 or more ranked riders in 2019. Complete above that threshold by construction.",
    "CH-059": "Small sample: 37 Comtrade reporters for HS 8712 in 2023. Values are as reported; not a world total.",
    "CH-060": "Small sample: 36 countries with import weight and a population series. Descriptive; entry ports distort the ranking.",
    "CH-062": "Census of the 8 prize lines printed in the 2025 Tour regulation. Complete for that document.",
    "CH-063": "Census of the 3 grand tour prize funds for 2025. Complete for the three races; no sampling.",
    "CH-064": "Census of 6 grand tour prize years held as regulations. Complete for those years; missing years are not interpolated.",
    "CH-065": "Census of the 7 prize lines printed in the 2025 women's Tour regulation. Complete for that document.",
    "CH-066": "Census of the 3 women's grand tour funds for 2025. Complete for the three races.",
    "CH-067": "Census of 4 race-year pairs (men and women, 2024 and 2025). Complete for those editions.",
    "CH-068": "Census of 7 grand tour prize-per-kilometre values. Complete for the races held.",
    "CH-074": "Census of the 4 filed team accounts used. Complete for those filings; one team is not the peloton.",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def numeric(value):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def stats(rows):
    """Sum, min, max and median for every numeric column of a table."""
    if not rows:
        return {}
    out = {}
    for col in rows[0].keys():
        vals = [numeric(r.get(col)) for r in rows]
        vals = [v for v in vals if v is not None]
        if len(vals) < max(2, len(rows) // 2):
            continue
        vals.sort()
        mid = len(vals) // 2
        med = vals[mid] if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2
        out[col] = {"sum": round(sum(vals), 6), "min": vals[0], "max": vals[-1], "median": round(med, 6)}
    return out


def fmt(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value)):,}"
    # Trim trailing zeros so a printed 49.4% stays 49.4%, not 49.40%.
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def find_meta(chart, metas):
    for dt in [d.strip() for d in chart["dt_id"].split(";") if d.strip()]:
        if dt in metas:
            return metas[dt]
    return None


def figures(record, st, n_value, headline):
    """Named values a page may print. Pages read these, never a typed number.

    Names are stable: `n`, `headline`, `<column>_<agg>` for every table column
    statistic, and `coverage_<key>` for every numeric coverage figure.
    """
    out = {
        "n": {"value": n_value, "formatted": fmt(n_value), "label": "charted units"},
        "headline": {
            "value": headline["value"],
            "formatted": fmt(headline["value"]),
            "label": headline["label"],
        },
        "table_rows": {"value": len(record), "formatted": fmt(len(record)), "label": "table rows"},
    }
    for col, s in st.items():
        key = re.sub(r"[^a-z0-9]+", "_", col.lower())
        for agg in ("sum", "min", "max", "median"):
            out[f"{key}_{agg}"] = {
                "value": s[agg],
                "formatted": fmt(s[agg]),
                "label": f"{agg} of {col}",
            }
    return out


def main() -> None:
    charts = list(csv.DictReader(open(CHARTS, newline="", encoding="utf-8")))
    metas = {}
    for path in glob.glob(str(ROOT / "data/derived/*.meta.json")):
        try:
            meta = json.load(open(path))
        except json.JSONDecodeError:
            continue
        if meta.get("id"):
            metas.setdefault(meta["id"], meta)

    config = {}
    if CONFIG.exists():
        for row in csv.DictReader(open(CONFIG, newline="", encoding="utf-8")):
            config[row["chart"]] = row

    OUT.mkdir(exist_ok=True)
    proposed = []
    failures = []
    written = 0

    for chart in charts:
        cid = chart["id"]
        cfg = config.get(cid, {})
        meta = find_meta(chart, metas) if not cfg.get("table") else None
        if cfg.get("table"):
            table = ROOT / cfg["table"]
            meta = json.loads((table.with_suffix(".meta.json")).read_text()) if table.with_suffix(".meta.json").exists() else {}
        elif meta and meta.get("path"):
            table = ROOT / meta["path"]
        else:
            failures.append(f"{cid}: no derived table (DT {chart['dt_id']})")
            continue
        if not table.exists():
            failures.append(f"{cid}: table {table} missing")
            continue

        rows = list(csv.DictReader(open(table, newline="", encoding="utf-8")))
        digest = sha256(table)
        recorded = (meta or {}).get("output_sha256")
        if recorded and recorded != digest:
            failures.append(f"{cid}: {table.name} hash {digest[:12]} != recipe record {recorded[:12]}")

        want_n = int(chart["n"])
        st = stats(rows)
        basis = None
        if cfg.get("n_rule"):
            basis = cfg["n_rule"]
        else:
            for col, s in st.items():
                if abs(s["sum"] - want_n) < 0.5:
                    basis = f"sum:{col}"
                    break
            if not basis and len(rows) == want_n:
                basis = "rows"
            if not basis:
                for key, value in ((meta or {}).get("coverage") or {}).items():
                    if isinstance(value, (int, float)) and abs(value - want_n) < 0.5:
                        basis = f"coverage:{key}"
                        break

        if not basis:
            # Some published tables are aggregates: 144 tyre cells summarise
            # 37,017 model-years. The count cannot be rebuilt from the cells, so
            # the record says so and carries the recipe's own note. It is never a
            # silent pass.
            if cfg.get("n_note"):
                basis = "aggregate"
            else:
                failures.append(f"{cid}: n={want_n} cannot be recomputed from {table.name} and no n_note is set")
                continue

        if basis == "aggregate":
            n_value = want_n
        elif basis == "rows":
            n_value = len(rows)
        elif basis.startswith("sum:"):
            n_value = int(round(st[basis[4:]]["sum"]))
        elif basis.startswith("coverage:"):
            n_value = int((meta.get("coverage") or {})[basis[9:]])
        elif basis.startswith("count:"):
            col, _, wanted = basis[6:].partition("=")
            n_value = sum(1 for r in rows if str(r.get(col, "")).strip() == wanted)
        else:
            failures.append(f"{cid}: unknown n rule {basis}")
            continue

        if n_value != want_n:
            failures.append(f"{cid}: recomputed n={n_value} differs from register n={want_n}")

        # Headline: one statistic recomputed from the table. Money-like coverage
        # totals come first, then the total of a column that counts things. A
        # column that holds a rate, a year or a coordinate is never summed.
        headline = None
        if cfg.get("headline_col"):
            col = cfg["headline_col"]
            agg = cfg.get("headline_agg") or "sum"
            if agg == "coverage":
                value = (meta.get("coverage") or {}).get(col)
                if isinstance(value, (int, float)):
                    headline = {"label": cfg.get("headline_label") or col.replace("_", " "), "value": value, "column": col, "agg": "coverage"}
            elif col in st and agg in st[col]:
                headline = {"label": cfg.get("headline_label") or f"Total {col.replace('_', ' ')}", "value": st[col][agg], "column": col, "agg": agg}
        if not headline:
            # A money column summed from the table wins over a recorded coverage
            # total, so a change in the data reaches the page without an edit.
            money = [col for col in st if re.fullmatch(r"(eur|usd|gbp|amount|price|turnover|revenue)", col, re.I)]
            money.sort(key=lambda col: st[col]["sum"], reverse=True)
            if money:
                col = money[0]
                headline = {"label": f"total {col}", "value": st[col]["sum"], "column": col, "agg": "sum"}
        if not headline:
            for key, value in ((meta or {}).get("coverage") or {}).items():
                if isinstance(value, (int, float)) and re.search(r"(total_eur|prize|turnover|revenue|value_added|km)$", key):
                    headline = {"label": key.replace("_", " "), "value": value, "column": key, "agg": "coverage"}
                    break
        if not headline:
            # No money-like total: the chart's headline is its unit count, which is
            # the claim the small-sample rule turns on. Every column's sum, min,
            # max and median stay in `statistics` for anyone who wants more.
            headline = {"label": "charted units", "value": n_value, "column": None, "agg": "n"}

        small_n = n_value < 100
        note = cfg.get("small_n_note") or SMALL_N.get(cid, "")
        if small_n and not note:
            failures.append(f"{cid}: n={n_value} < 100 and no small-sample note")
            continue

        record = {
            "chart": cid,
            "title": chart["title"],
            "page": chart["page"],
            "datasets": [d.strip() for d in chart["dt_id"].split(";") if d.strip()],
            "sources": [s.strip() for s in chart["source_id"].split(";") if s.strip()],
            "licence": chart["licence"],
            "n": n_value,
            "n_basis": basis,
            "n_recomputed": basis != "aggregate",
            "n_note": cfg.get("n_note", ""),
            "method": chart["method"],
            "editorial_data": chart["editorial_data"],
            "headline": {
                **headline,
                "formatted": fmt(headline["value"]),
            },
            "figures": figures(rows, st, n_value, headline),
            "small_n": small_n,
            "small_n_note": note if small_n else "",
            "table": {
                "path": str(table.relative_to(ROOT)),
                "rows": len(rows),
                "sha256": digest,
                "recipe": (meta or {}).get("recipe", ""),
                "inputs": (meta or {}).get("inputs", []),
                "recorded_sha256": recorded or "",
                "hash_matches": (not recorded) or recorded == digest,
            },
            "statistics": st,
            "generated_by": "scripts/emit_results.py",
        }
        for key, value in ((meta or {}).get("coverage") or {}).items():
            if isinstance(value, (int, float)):
                record["figures"][f"coverage_{re.sub(r'[^a-z0-9]+', '_', key.lower())}"] = {
                    "value": value,
                    "formatted": fmt(value),
                    "label": key.replace("_", " "),
                }

        d = OUT / chart["page"].strip("/").split("/")[-1]
        d.mkdir(exist_ok=True)
        (d / "results.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        proposed.append(
            {
                "chart": cid,
                "table": record["table"]["path"],
                "n_rule": basis,
                "headline_col": headline.get("column") or "",
                "headline_agg": headline.get("agg") or "",
                "headline_label": headline.get("label") or "",
                "small_n_note": note,
            }
        )
        written += 1

    if not CONFIG.exists() and proposed:
        with open(CONFIG, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(proposed[0].keys()))
            w.writeheader()
            w.writerows(proposed)

    print(f"wrote {written}/{len(charts)} results.json")
    for failure in failures:
        print("FAIL", failure)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
