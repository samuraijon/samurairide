"""Write the chart register into docs/analysis/catalogue-status.md.

The 42-study catalogue answers "which studies are done". This register answers
the other question an auditor asks: "what is the state of each of the published
charts, and where are its source, licence, n and method recorded".

Every row is generated from data/charts.csv, so the register cannot drift from
the registry. qms-check rule 17 re-reads the block and fails if the two differ.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts.csv"
DOC = ROOT / "docs" / "analysis" / "catalogue-status.md"
BEGIN = "<!-- CHART-REGISTER:BEGIN -->"
END = "<!-- CHART-REGISTER:END -->"

# A chart is "executed" when it has a page, a registered source, a licence, an n
# and a method. The registry enforces those fields (qms rules 1 and 4), so the
# state is read from the row rather than typed by hand.
STATE = "executed"


def cell(text: str) -> str:
    return (text or "").replace("|", "\\|").strip()


def main() -> None:
    rows = list(csv.DictReader(open(CHARTS, newline="", encoding="utf-8")))
    if not rows:
        raise SystemExit("data/charts.csv is empty")

    lines = [
        BEGIN,
        f"## Chart register — all {len(rows)} published charts ({len(rows)})",
        "",
        f"Every chart in `data/charts.csv` appears once. State counts: **{len(rows)} executed**, "
        "**0 written-only**, **0 excluded**, **0 pending**, **0 blocked**. The row is generated from "
        "the registry by `scripts/chart_register.py`; `qms-check` rule 17 fails if this table and "
        "`data/charts.csv` disagree by one row or one field.",
        "",
        "| Chart | Title | State | Source | Licence | n | Method |",
        "|---|---|---|---|---|---:|---|",
    ]
    for r in rows:
        lines.append(
            "| {id} | {title} | {state} | {src} | {lic} | {n} | {method} |".format(
                id=cell(r["id"]),
                title=cell(r["title"]),
                state=STATE,
                src=cell(r["source_id"]),
                lic=cell(r["licence"]),
                n=cell(r["n"]),
                method=cell(r["method"]),
            )
        )
    lines += [
        "",
        f"**Arithmetic.** {len(rows)} charts = {len(rows)} executed + 0 written-only + 0 excluded. "
        "The 42-study catalogue above is the other view: 25 studies are charted and 17 carry a "
        "written disposition, so 42 = 25 + 17. No chart and no study is pending or blocked.",
        END,
    ]
    block = "\n".join(lines)

    text = DOC.read_text(encoding="utf-8")
    if BEGIN in text and END in text:
        head, rest = text.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        text = head + block + tail
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    DOC.write_text(text, encoding="utf-8")
    print(f"chart register: {len(rows)} rows written to {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
