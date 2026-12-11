#!/usr/bin/env python3
"""DT-066: riders per million people, by country.

Input  data/raw/uci/results_2021_10_08.csv   (727 MB, CC BY 4.0, DS-006/SRC-012)
       data/raw/worldbank/population.json    (World Bank SP.POP.TOTL, CC BY 4.0, SRC-033/DS-008)
Output data/derived/riders-per-million.csv

The rider count is the number of distinct road riders, identified by
(fullname, country), who took a ranked finish in 2019 — the last full season
before the COVID year. The population is the World Bank's 2019 total for the
same country. So both sides of the ratio describe 2019.

Country codes in the deposit are IOC codes (NED, GER, SUI); the World Bank uses
ISO 3166-1 alpha-3 (NLD, DEU, CHE). The map below is explicit, and a code with no
map is counted and left out, never guessed. The eleven-year rider pool is written
too, as a robustness column, but it is not the chart's numerator.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import urllib.request
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/uci/results_2021_10_08.csv"
WB = ROOT / "data/raw/worldbank/population.json"
OUT = ROOT / "data/derived/riders-per-million.csv"
META = ROOT / "data/derived/riders-per-million.meta.json"
WB_URL = ("https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"
          "?date=2019:2023&format=json&per_page=2000")
YEAR = 2019
LICENCE = "CC BY 4.0 (inherited: UCI deposit + World Bank)"

IOC = {
    "ALB": "ALB", "ALG": "DZA", "ANG": "AGO", "ARG": "ARG", "AUS": "AUS",
    "AUT": "AUT", "AZE": "AZE", "BAH": "BHS", "BEL": "BEL", "BER": "BMU",
    "BIH": "BIH", "BIZ": "BLZ", "BLR": "BLR", "BOL": "BOL", "BRA": "BRA",
    "BUL": "BGR", "BUR": "BDI", "CAN": "CAN", "CHI": "CHL", "CHN": "CHN",
    "COL": "COL", "CRC": "CRI", "CRO": "HRV", "CUB": "CUB", "CUR": "CUW", "CIV": "CIV", "CYP": "CYP",
    "CZE": "CZE", "DEN": "DNK", "DOM": "DOM", "ECU": "ECU", "EGY": "EGY",
    "ERI": "ERI", "ESA": "SLV", "ESP": "ESP", "EST": "EST", "ETH": "ETH", "FIN": "FIN", "FRA": "FRA",
    "GBR": "GBR", "GEO": "GEO", "GER": "DEU", "GRE": "GRC", "GUA": "GTM",
    "GUY": "GUY", "HKG": "HKG", "HUN": "HUN", "INA": "IDN", "IRI": "IRN",
    "IRL": "IRL", "ISL": "ISL", "ISR": "ISR", "ITA": "ITA", "JPN": "JPN",
    "KAZ": "KAZ", "KOR": "KOR", "KOS": "XKX", "KSA": "SAU", "KUW": "KWT",
    "KGZ": "KGZ", "LAT": "LVA", "LBN": "LBN", "LTU": "LTU", "LUX": "LUX",
    "MAC": "MAC", "MAR": "MAR", "MRI": "MUS", "MAS": "MYS", "MEX": "MEX", "MDA": "MDA",
    "MGL": "MNG", "MKD": "MKD", "MNE": "MNE", "NAM": "NAM", "NCA": "NIC", "NED": "NLD",
    "NOR": "NOR", "NZL": "NZL", "PAN": "PAN", "PAR": "PRY", "PER": "PER",
    "PHI": "PHL", "POL": "POL", "POR": "PRT", "PUR": "PRI", "QAT": "QAT",
    "ROU": "ROU", "RSA": "ZAF", "RUS": "RUS", "RWA": "RWA", "SIN": "SGP",
    "SLO": "SVN", "SRI": "LKA", "SRB": "SRB", "SUI": "CHE", "SVK": "SVK", "SWE": "SWE",
    "SYR": "SYR", "THA": "THA", "TPE": "TWN", "TTO": "TTO", "TUN": "TUN",
    "TUR": "TUR", "UAE": "ARE", "UGA": "UGA", "UKR": "UKR", "URU": "URY",
    "USA": "USA", "UZB": "UZB", "VEN": "VEN", "VIE": "VNM", "ZIM": "ZWE",
}


def population() -> dict[str, int]:
    if not WB.exists():
        WB.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(WB_URL, WB)
    payload = json.loads(WB.read_text(encoding="utf-8"))
    out: dict[str, int] = {}
    for row in payload[1]:
        if row["date"] == str(YEAR) and row["value"]:
            out[row["countryiso3code"]] = int(row["value"])
    return out


def main() -> int:
    pop = population()
    roster: dict[str, set[str]] = {}
    window: Counter[str] = Counter()
    seen_window: set[tuple[str, str]] = set()
    rows_read = in_year = 0

    with RAW.open(encoding="utf-8", errors="replace", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            rows_read += 1
            if (row.get("sport") or "").strip().lower() != "road":
                continue
            year = (row.get("year") or "").strip()
            if not year.isdigit() or not (2010 <= int(year) <= 2020):
                continue
            name = (row.get("fullname") or "").strip()
            country = (row.get("country") or "").strip()
            if not name or not country or country == "NA":
                continue
            if year == str(YEAR):
                roster.setdefault(country, set()).add(name)
                in_year += 1
            key = (name, country)
            if key not in seen_window:
                seen_window.add(key)
                window[country] += 1

    table = []
    unmapped: Counter[str] = Counter()
    for code, names in roster.items():
        iso = IOC.get(code)
        if not iso or iso not in pop:
            unmapped[code] = len(names)
            continue
        riders = len(names)
        table.append(
            {
                "country_code": code,
                "country": iso,
                "iso3": iso,
                "population": pop[iso],
                "riders_2019": riders,
                "riders_per_million": round(riders / (pop[iso] / 1_000_000), 2),
                "riders_window": window.get(code, 0),
                "window_per_million": round(window.get(code, 0) / (pop[iso] / 1_000_000), 2),
            }
        )
    table.sort(key=lambda r: -r["riders_per_million"])

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-066",
        "path": "data/derived/riders-per-million.csv",
        "recipe": "scripts/riders_per_million.py",
        "inputs": [
            {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
            {"id": "DS-008", "path": "data/raw/worldbank/population.json"},
        ],
        "output_sha256": digest,
        "rows": len(table),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "rider = distinct (fullname, country) with a road row in 2019; no stage, no rank filter beyond the deposit",
            "population = World Bank SP.POP.TOTL, 2019 total, same country",
            "IOC code -> ISO3 is an explicit map; a code with no map or no population is excluded and counted",
            "riders_window is every 2010-2020 rider seen, written as a robustness column, not the chart numerator",
        ],
        "coverage": {
            "rows_read": rows_read,
            "road_rows_2019": in_year,
            "countries_with_riders": len(roster),
            "countries_charted": len(table),
            "unmapped_codes": dict(unmapped.most_common()),
            "world_rider_total_2019": sum(r["riders_2019"] for r in table),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"rows read {rows_read:,}; 2019 road rows {in_year:,}; "
          f"{len(roster)} countries, {len(table)} charted, {len(unmapped)} unmapped")
    for row in table[:15]:
        print(f"  {row['country_code']:<4} {row['riders_2019']:>4} riders  "
              f"{row['population'] / 1e6:>7.1f} m  {row['riders_per_million']:>7.2f} per million")
    print("unmapped:", dict(unmapped.most_common(8)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
