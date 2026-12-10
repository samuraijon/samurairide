#!/usr/bin/env python3
"""Fetch Eurostat's bicycle-manufacturing table and compute two ratios.

Source: Eurostat, sbs_ovw_act (Enterprises by detailed NACE Rev. 2 activity),
NACE C30.92 "Manufacture of bicycles and invalid carriages".
API: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_ovw_act
Licence: Eurostat, free reuse with attribution.

Output: data/derived/bike-industry.csv
"""
from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "bike-industry.csv"
BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_ovw_act"
GEOS = [
    "EU27_2020", "DE", "IT", "NL", "FR", "PL", "ES", "PT", "RO", "CZ", "BE",
]
INDICATORS = ["NETTUR_MEUR", "EMP_NR", "ENT_NR", "AV_MEUR"]
YEARS = ["2021", "2022", "2023"]


def fetch() -> dict:
    query = [
        ("format", "JSON"),
        ("lang", "EN"),
        ("nace_r2", "C3092"),
    ]
    query += [("geo", g) for g in GEOS]
    query += [("time", y) for y in YEARS]
    query += [("indic_sbs", i) for i in INDICATORS]
    url = f"{BASE}?{urllib.parse.urlencode(query)}"
    req = urllib.request.Request(url, headers={"User-Agent": "cycling-measured/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def main() -> None:
    data = fetch()
    dims = data["id"]
    sizes = data["size"]
    labels = {d: data["dimension"][d]["category"]["index"] for d in dims}

    def value(**coords) -> float | None:
        flat = 0
        for d, size in zip(dims, sizes):
            flat = flat * size + labels[d][coords[d]]
        v = data["value"].get(str(flat))
        return float(v) if v is not None else None

    rows = []
    for geo in GEOS:
        for year in YEARS:
            turnover = value(freq="A", nace_r2="C3092", indic_sbs="NETTUR_MEUR", geo=geo, time=year)
            employed = value(freq="A", nace_r2="C3092", indic_sbs="EMP_NR", geo=geo, time=year)
            enterprises = value(freq="A", nace_r2="C3092", indic_sbs="ENT_NR", geo=geo, time=year)
            added = value(freq="A", nace_r2="C3092", indic_sbs="AV_MEUR", geo=geo, time=year)
            if turnover is None or employed is None or employed == 0:
                continue
            rows.append(
                {
                    "geo": geo,
                    "year": year,
                    "turnover_meur": turnover,
                    "value_added_meur": added if added is not None else "",
                    "employed": int(employed),
                    "enterprises": int(enterprises) if enterprises is not None else "",
                    "turnover_per_employed_eur": round(turnover * 1_000_000 / employed),
                    "source_url": "https://ec.europa.eu/eurostat/databrowser/view/sbs_ovw_act/default/table?lang=en",
                    "licence": "Eurostat, free reuse with attribution",
                }
            )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    eu = [r for r in rows if r["geo"] == "EU27_2020"]
    print(f"{OUT.name}: {len(rows)} rows")
    for r in eu:
        print(
            f"EU {r['year']}: turnover {r['turnover_meur']:,.0f} M EUR, "
            f"{r['employed']:,} employed, {r['turnover_per_employed_eur']:,} EUR per person"
        )


if __name__ == "__main__":
    main()
