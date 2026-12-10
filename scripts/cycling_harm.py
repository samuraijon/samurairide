#!/usr/bin/env python3
"""Transcribe the DfT pedal cycle casualty table and compute rates.

Source: Reported road casualties Great Britain: pedal cycle factsheet, 2025,
Department for Transport, Table 1 (2004-2025), OGL v3.
https://www.gov.uk/government/statistics/reported-road-casualties-great-britain-vulnerable-road-user-factsheets/reported-road-casualties-great-britain-pedal-cycle-factsheet-2025

The factsheet publishes reported casualties by severity and pedal cycle traffic in
billion vehicle miles. The rate is the count divided by that denominator; the
factsheet's own definition of traffic is cycling on public highways and adjacent
paths, so traffic-free paths are outside both the count and the denominator.

Output: data/derived/cycling-harm.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "derived" / "cycling-harm.csv"
URL = (
    "https://www.gov.uk/government/statistics/reported-road-casualties-great-britain-"
    "vulnerable-road-user-factsheets/reported-road-casualties-great-britain-pedal-cycle-factsheet-2025"
)
LICENCE = "OGL v3 (DfT)"

# year, killed, serious, slight, traffic (billion vehicle miles)
ROWS = [
    (2004, 134, 3206, 13308, 2.59),
    (2005, 148, 3224, 13189, 2.73),
    (2006, 146, 3273, 12777, 2.86),
    (2007, 136, 3384, 12675, 2.62),
    (2008, 115, 3406, 12776, 2.93),
    (2009, 104, 3649, 13311, 3.06),
    (2010, 111, 3719, 13355, 3.10),
    (2011, 107, 4252, 14856, 3.17),
    (2012, 118, 4406, 14567, 3.35),
    (2013, 109, 4369, 14960, 3.24),
    (2014, 113, 4782, 16392, 3.59),
    (2015, 100, 4402, 14342, 3.37),
    (2016, 102, 4200, 14175, 3.36),
    (2017, 101, 4203, 14017, 3.46),
    (2018, 99, 4202, 13249, 3.52),
    (2019, 100, 4062, 12721, 3.63),
    (2020, 141, 4152, 12001, 5.30),
    (2021, 111, 4176, 12171, 4.20),
    (2022, 91, 3940, 11662, 3.90),
    (2023, 87, 3843, 11069, 3.61),
    (2024, 82, 3753, 10714, 3.52),
    (2025, 79, 4311, 11652, 3.67),
]


def main() -> None:
    rows = []
    for year, killed, serious, slight, traffic in ROWS:
        total = killed + serious + slight
        rows.append(
            {
                "year": year,
                "killed": killed,
                "serious": serious,
                "slight": slight,
                "all_casualties": total,
                "traffic_bn_vehicle_miles": traffic,
                "casualties_per_bn_miles": round(total / traffic, 1),
                "ksi_per_bn_miles": round((killed + serious) / traffic, 1),
                "casualties_per_bn_km": round(total / (traffic * 1.609344), 1),
                "ksi_per_bn_km": round((killed + serious) / (traffic * 1.609344), 1),
                "source_url": URL,
                "licence": LICENCE,
            }
        )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    first, last = rows[0], rows[-1]
    print(f"{OUT.name}: {len(rows)} years, {first['year']}-{last['year']}")
    print(f"all casualties per bn km: {first['casualties_per_bn_km']} -> {last['casualties_per_bn_km']}")
    print(f"KSI per bn km: {first['ksi_per_bn_km']} -> {last['ksi_per_bn_km']}")
    print(f"traffic: {first['traffic_bn_vehicle_miles']} -> {last['traffic_bn_vehicle_miles']} bn miles")


if __name__ == "__main__":
    main()
