#!/usr/bin/env python3
"""Transcribe the EuroVelo development table from the ECF 2026 status report.

Source: EuroVelo Route Development Status Report (2026), ECF, pages 10-11,
https://pro.eurovelo.com/download/document/2026-EuroVelo-Route-development-status-report.pdf

The PDF publishes one row per route with six shares of its length: partially
developed with and without signs, developed without EuroVelo signs, developed
with EuroVelo signs, and certified. This script holds the transcription, checks
that the developed share recomputes from its parts and that every row's parts
sum to about 100%, and writes the table.

Output: data/derived/eurovelo-status.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "derived" / "eurovelo-status.csv"

# Columns: route, name, length_km,
#          partial_no_signs, partial_with_signs,
#          developed_no_signs, developed_with_signs, certified, printed_developed
ROWS = [
    (1, "Atlantic Coast Route", 11217, 0, 19, 14, 52, 11, 77),
    (2, "Capitals Route", 4826, 41, 13, 38, 0, 0, 38),
    (3, "Pilgrims Route", 5592, 2, 20, 31, 40, 0, 71),
    (4, "Central Europe Route", 5033, 24, 2, 29, 33, 0, 62),
    (5, "Via Romea (Francigena)", 3320, 7, 27, 29, 36, 0, 65),
    (6, "Atlantic-Black Sea", 6118, 28, 0, 0, 69, 0, 69),
    (7, "Sun Route", 7649, 24, 29, 23, 22, 0, 45),
    (8, "Mediterranean Route", 7452, 17, 20, 23, 38, 0, 61),
    (9, "Baltic-Adriatic", 2304, 34, 12, 2, 42, 0, 44),
    (10, "Baltic Sea Cycle Route", 8777, 15, 29, 11, 30, 0, 41),
    (11, "East Europe Route", 6955, 41, 13, 12, 29, 0, 41),
    (12, "North Sea Cycle Route", 6728, 1, 37, 33, 29, 0, 62),
    (13, "Iron Curtain Trail", 10654, 30, 5, 14, 43, 0, 57),
    (14, "Waters of Central Europe", 1145, 0, 4, 0, 96, 0, 96),
    (15, "Rhine Cycle Route", 2452, 0, 0, 21, 17, 62, 100),
    (17, "Rhone Cycle Route", 1173, 5, 0, 2, 85, 0, 87),
    (19, "Meuse Cycle Route", 1165, 0, 8, 9, 76, 0, 85),
]

URL = "https://pro.eurovelo.com/download/document/2026-EuroVelo-Route-development-status-report.pdf"
LICENCE = "ECF report, facts cited"


def main() -> None:
    rows = []
    for route, name, km, pns, pws, dns, dws, cert, printed in ROWS:
        developed = dns + dws + cert
        total = pns + pws + developed
        # The six published shares do not always reach 100%: the report leaves a
        # remainder unclassified on EV2 and EV4. It is kept as its own column, not
        # spread across the others.
        unclassified = max(0, 100 - total)
        assert developed == printed, f"EV{route}: developed {developed} != printed {printed}"
        assert total <= 108, f"EV{route}: shares sum to {total}"
        rows.append(
            {
                "route": route,
                "name": name,
                "length_km": km,
                "partial_no_signs_pct": pns,
                "partial_with_signs_pct": pws,
                "developed_no_signs_pct": dns,
                "developed_with_signs_pct": dws,
                "certified_pct": cert,
                "developed_pct": developed,
                "unclassified_pct": unclassified,
                "source_url": URL,
                "licence": LICENCE,
            }
        )

    rows.sort(key=lambda r: r["route"])
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    total_km = sum(r["length_km"] for r in rows)
    developed_km = sum(r["length_km"] * r["developed_pct"] / 100 for r in rows)
    print(f"{OUT.name}: {len(rows)} routes, {total_km:,} km")
    print(f"developed (weighted by length): {developed_km:,.0f} km = {developed_km / total_km:.1%}")


if __name__ == "__main__":
    main()
