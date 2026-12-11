"""DT-085: one WorldTour team's filed accounts, 2022-2025.

Reads the CSV exports of the National Bank of Belgium's public annual-accounts
consultation for Captains of Cycling (enterprise 0478242662, the company behind
Soudal Quick-Step). Rubrics are the official Belgian model codes:

  70      turnover
  70/76A  total operating income
  60/66A  total operating charges
  1021    remuneration
  1022    employer social contributions
  1023    total staff costs (1021 + 1022)
  1003    average full-time equivalents
  9904    profit or loss for the year

The 2022 and 2023 filings use the abbreviated model: they file the social
balance (staff costs, FTE) but no turnover or operating income. That absence is
reported, not filled.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "manual" / "nbb"
OUT = ROOT / "data" / "derived" / "team-budgets.csv"

DEPOSITS = {
    2022: ("2023-00087938", "captains-2022.csv"),
    2023: ("2024-00128741", "captains-2023.csv"),
    2024: ("2025-00197050", "captains-2024.csv"),
    2025: ("2026-00390613", "captains-2025.csv"),
}


def num(d, key):
    v = d.get(key, "")
    return float(v) if v not in ("", None) else None


def main():
    rows = []
    for year, (ref, name) in sorted(DEPOSITS.items()):
        with open(RAW / name, newline="", encoding="utf-8") as fh:
            pairs = [r for r in csv.reader(fh) if len(r) >= 2]
        d = {r[0]: r[1] for r in pairs}
        staff = num(d, "1023")
        pay = num(d, "1021")
        social = num(d, "1022")
        fte = num(d, "1003")
        if staff is None or fte is None:
            raise SystemExit(f"{year}: no staff-cost or FTE rubric in {name}")
        if pay is not None and social is not None and abs((pay + social) - staff) > 0.01:
            raise SystemExit(f"{year}: 1021 + 1022 does not equal 1023")
        rows.append(
            {
                "year": year,
                "deposit": ref,
                "turnover_eur": num(d, "70"),
                "operating_income_eur": num(d, "70/76A"),
                "operating_charges_eur": num(d, "60/66A"),
                "staff_costs_eur": staff,
                "wages_eur": pay,
                "social_contributions_eur": social,
                "fte": fte,
                "staff_cost_per_fte_eur": round(staff / fte, 2),
                "result_eur": num(d, "9904"),
                "model": d.get("Model code", ""),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-085",
        "path": "data/derived/team-budgets.csv",
        "recipe": "scripts/team_budgets.py",
        "inputs": [
            {
                "id": "SRC-042",
                "path": "NBB Consult annual-accounts CSV exports, enterprise 0478242662",
                "url": "https://consult.cbso.nbb.be/consult-enterprise/0478242662",
            }
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "NBB public consultation; derived figures only",
        "rules": [
            "one row per filed accounting year, 2022-2025",
            "rubric 1023 is total staff costs and equals 1021 plus 1022",
            "rubric 1003 is average full-time equivalents",
            "turnover (70) and operating income (70/76A) exist only in the full model, 2024-2025",
            "no value is imputed for a rubric the deposit does not carry",
        ],
    }
    (OUT.with_suffix(".meta.json")).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"{OUT.name}: {len(rows)} years, sha256 {digest}")
    for r in rows:
        print(
            f"  {r['year']}  staff {r['staff_costs_eur']:,.0f}  fte {r['fte']:.1f}  "
            f"per FTE {r['staff_cost_per_fte_eur']:,.0f}  income {r['operating_income_eur']}  model {r['model']}"
        )


if __name__ == "__main__":
    main()
