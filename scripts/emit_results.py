"""Write analysis/<slug>/results.json for every chart, from data/charts.csv.

MAJ-1 asked for every page number to come from code. The first step is the
register record: each chart's source, licence, n, method and editorial note is
computed here and written once, then the page attributes and the register are
checked against it by qms-check rule 24. A page may not disagree with its own
results.json.

What is still hand-written on a page is the prose and the plotted numbers inside
it. `figures` stays empty until each page is wired to read it; the field exists so
the next step has somewhere to land, and qms-check fails if a page's register
attributes drift from this file.

Run: python3 scripts/emit_results.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts.csv"
OUT = ROOT / "analysis"


def split(value: str) -> list[str]:
    return [v.strip() for v in re.split(r"[;,]", value or "") if v.strip()]


def main() -> None:
    charts = list(csv.DictReader(open(CHARTS, newline="", encoding="utf-8")))
    OUT.mkdir(exist_ok=True)
    written = 0
    missing = []
    for c in charts:
        page = c["page"].strip()
        slug = page.strip("/").split("/")[-1]
        if not slug:
            missing.append(c["id"])
            continue
        record = {
            "chart": c["id"],
            "title": c["title"],
            "page": page,
            "datasets": split(c["dt_id"]),
            "sources": split(c["source_id"]),
            "licence": c["licence"],
            "n": int(c["n"]) if c["n"].strip().isdigit() else c["n"],
            "method": c["method"],
            "editorial_data": c["editorial_data"],
            "figures": {},
            "generated_by": "scripts/emit_results.py",
            "generated_from": "data/charts.csv",
        }
        d = OUT / slug
        d.mkdir(exist_ok=True)
        (d / "results.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1
    (OUT / "README.md").write_text(
        "# analysis/\n\n"
        "One directory per chart page. `results.json` is generated from `data/charts.csv` by\n"
        "`scripts/emit_results.py`; never edit it by hand. `qms-check` rule 24 fails when a chart\n"
        "page disagrees with its record, or when a chart has no record.\n\n"
        "`figures` is the slot for the numbers a page prints. It is empty for now: the prose and\n"
        "plot values are still written inside the `.astro` files, and closing that part of MAJ-1\n"
        "means moving each printed number into `figures` and reading it from there.\n",
        encoding="utf-8",
    )
    print(f"wrote {written} results.json; charts without a page: {missing or 'none'}")


if __name__ == "__main__":
    main()
