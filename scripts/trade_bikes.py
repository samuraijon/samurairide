#!/usr/bin/env python3
"""DT-067 / DT-068: bicycle trade, 2023.

Input  data/raw/comtrade/bicycles-2023.json   (UN Comtrade public preview, SRC-034/DS-009)
       data/raw/worldbank/population.json     (World Bank SP.POP.TOTL, SRC-033/DS-008)
Output data/derived/bike-trade.csv            (DT-067) exports, imports, balance
       data/derived/bike-imports.csv          (DT-068) imports by mass per 1,000 people

Product: HS 8712, bicycles and other cycles, not motorised. Partner: the world
(partnerCode 0). Flows: exports (X) and imports (M). Values are USD as reported
by UN Comtrade; net weight is kilograms where the reporter supplies it.

UN Comtrade holds the copyright and allows re-dissemination of small extracts
(fewer than 100,000 records) and free analytics. So this project keeps the raw
JSON in gitignored data/raw, publishes only the derived country summary, and
cites "UN Comtrade" on every use. The basis is official-facts, not open-licence.

The reporter set is fixed before the fetch: the EU-27 plus the European
neighbours and the main manufacturing and consuming countries. A country that
reports no 8712 flow is absent, not zero.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/comtrade/bicycles-2023.json"
WB = ROOT / "data/raw/worldbank/population.json"
TRADE = ROOT / "data/derived/bike-trade.csv"
IMPORTS = ROOT / "data/derived/bike-imports.csv"
META = ROOT / "data/derived/bike-trade.meta.json"
META_IMPORTS = ROOT / "data/derived/bike-imports.meta.json"

YEAR = 2023
PRODUCT = "8712"
LICENCE = "UN Comtrade copyright; official-facts, derived figures only"
WB_URL = ("https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"
          "?date=2019:2023&format=json&per_page=2000")
API = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"

# M49 reporter code -> ISO3, fixed before the fetch.
REPORTERS = {
    40: "AUT", 56: "BEL", 100: "BGR", 191: "HRV", 196: "CYP", 203: "CZE",
    208: "DNK", 233: "EST", 246: "FIN", 250: "FRA", 276: "DEU", 300: "GRC",
    348: "HUN", 372: "IRL", 380: "ITA", 428: "LVA", 440: "LTU", 442: "LUX",
    470: "MLT", 528: "NLD", 616: "POL", 620: "PRT", 642: "ROU", 703: "SVK",
    705: "SVN", 724: "ESP", 752: "SWE", 826: "GBR", 757: "CHE", 579: "NOR",
    842: "USA", 156: "CHN", 490: "TWN", 392: "JPN", 792: "TUR", 699: "IND",
    704: "VNM", 116: "KHM",
}


NAMES = {
    "AUT": "Austria", "BEL": "Belgium", "BGR": "Bulgaria", "HRV": "Croatia",
    "CYP": "Cyprus", "CZE": "Czechia", "DNK": "Denmark", "EST": "Estonia",
    "FIN": "Finland", "FRA": "France", "DEU": "Germany", "GRC": "Greece",
    "HUN": "Hungary", "IRL": "Ireland", "ITA": "Italy", "LVA": "Latvia",
    "LTU": "Lithuania", "LUX": "Luxembourg", "MLT": "Malta", "NLD": "Netherlands",
    "POL": "Poland", "PRT": "Portugal", "ROU": "Romania", "SVK": "Slovakia",
    "SVN": "Slovenia", "ESP": "Spain", "SWE": "Sweden", "GBR": "United Kingdom",
    "CHE": "Switzerland", "NOR": "Norway", "USA": "United States",
    "CHN": "China", "TWN": "Taiwan", "JPN": "Japan", "TUR": "Turkiye",
    "IND": "India", "VNM": "Vietnam", "KHM": "Cambodia",
}


def fetch() -> None:
    if RAW.exists():
        return
    RAW.parent.mkdir(parents=True, exist_ok=True)
    query = urllib.parse.urlencode(
        {
            "reporterCode": ",".join(str(c) for c in REPORTERS),
            "period": str(YEAR),
            "cmdCode": PRODUCT,
            "flowCode": "M,X",
            "partnerCode": "0",
        }
    )
    with urllib.request.urlopen(f"{API}?{query}", timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("error") or not payload.get("data"):
        raise SystemExit(f"Comtrade returned no data: {payload.get('error')}")
    RAW.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    time.sleep(1)


def population() -> dict[str, int]:
    if not WB.exists():
        WB.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(WB_URL, WB)
    payload = json.loads(WB.read_text(encoding="utf-8"))
    return {
        row["countryiso3code"]: int(row["value"])
        for row in payload[1]
        if row["date"] == str(YEAR) and row["value"]
    }


def main() -> int:
    fetch()
    pop = population()
    payload = json.loads(RAW.read_text(encoding="utf-8"))

    trade: dict[str, dict] = {}
    for row in payload["data"]:
        iso = REPORTERS.get(int(row["reporterCode"]))
        if not iso or row["cmdCode"] != PRODUCT:
            continue
        rec = trade.setdefault(iso, {"exports": 0.0, "imports": 0.0,
                                     "export_kg": 0.0, "import_kg": 0.0})
        value = float(row.get("primaryValue") or 0)
        weight = float(row.get("netWgt") or 0)
        if row["flowCode"] == "X":
            rec["exports"] += value
            rec["export_kg"] += weight
        elif row["flowCode"] == "M":
            rec["imports"] += value
            rec["import_kg"] += weight

    table = []
    for iso, rec in trade.items():
        if rec["exports"] == 0 and rec["imports"] == 0:
            continue
        table.append(
            {
                "iso3": iso,
                "country": NAMES.get(iso, iso),
                "exports_usd": round(rec["exports"]),
                "imports_usd": round(rec["imports"]),
                "balance_usd": round(rec["exports"] - rec["imports"]),
                "exports_kg": round(rec["export_kg"]),
                "imports_kg": round(rec["import_kg"]),
                "export_usd_per_kg": round(rec["exports"] / rec["export_kg"], 2) if rec["export_kg"] else "",
                "import_usd_per_kg": round(rec["imports"] / rec["import_kg"], 2) if rec["import_kg"] else "",
            }
        )
    table.sort(key=lambda r: -r["balance_usd"])

    with TRADE.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    imports = []
    for row in table:
        people = pop.get(row["iso3"])
        if not people:
            continue
        imports.append(
            {
                "iso3": row["iso3"],
                "country": row["country"],
                "population": people,
                "imports_usd": row["imports_usd"],
                "imports_kg": row["imports_kg"],
                "kg_per_1000_people": round(row["imports_kg"] / (people / 1000), 1),
                "usd_per_person": round(row["imports_usd"] / people, 2),
            }
        )
    imports.sort(key=lambda r: -r["kg_per_1000_people"])

    with IMPORTS.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(imports[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(imports)

    for path, ident, rows, note in (
        (TRADE, "DT-067", table, "exports, imports and balance in USD"),
        (IMPORTS, "DT-068", imports, "import mass per 1,000 people"),
    ):
        meta = {
            "id": ident,
            "path": str(path.relative_to(ROOT)),
            "recipe": "scripts/trade_bikes.py",
            "inputs": [
                {"id": "DS-009", "path": "data/raw/comtrade/bicycles-2023.json"},
                {"id": "DS-008", "path": "data/raw/worldbank/population.json"},
            ],
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "rows": len(rows),
            "licence": LICENCE,
            "generated": "2026-12-11",
            "rules": [
                "HS 8712, partner = world (0), flows M and X, 2023, reporters fixed before the fetch",
                "values are USD as reported; net weight in kg where the reporter supplies it",
                "a reporter with no 8712 flow is absent, never set to zero",
                "population = World Bank SP.POP.TOTL 2023, same country",
            ],
            "coverage": {
                "reporters_requested": len(REPORTERS),
                "reporters_with_data": len(table),
                "records": payload.get("count"),
                "note": note,
            },
        }
        target = META if path == TRADE else META_IMPORTS
        target.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"{len(table)} reporters with data, {payload.get('count')} records")
    print("balance, USD m:")
    for row in table[:8]:
        print(f"  {row['iso3']}  {row['balance_usd'] / 1e6:>9.1f}")
    print("imports, kg per 1,000 people:")
    for row in imports[:8]:
        print(f"  {row['iso3']}  {row['kg_per_1000_people']:>9.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
