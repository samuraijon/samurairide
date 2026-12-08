#!/usr/bin/env python3
"""Build the brand profile table from the Kit Index extracts.

Reads the four Kit Index tables already in data/derived (DT-004/DT-006),
does not invent a founding year or a country where the index has none, and
writes one row per brand with a stated source.

Output: data/derived/brand-profiles.csv
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
OUT = DERIVED / "brand-profiles.csv"

CURRENT_YEAR = 2026
UNKNOWN = {"", "—", "-", "n/a", "unknown"}


def read(name: str) -> list[dict[str, str]]:
    with (DERIVED / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def clean(value: str | None) -> str:
    value = (value or "").strip()
    return "" if value in UNKNOWN else value


def main() -> None:
    brands = read("kit-brands.csv")
    owners = read("kit-owners.csv")
    suppliers = read("kit-team-suppliers.csv")
    prices = read("kit-prices.csv")

    owner_of: dict[str, str] = {}
    for row in owners:
        group = clean(row.get("group"))
        for name in clean(row.get("brands")).split(";"):
            name = name.strip()
            if name and group and name not in owner_of:
                owner_of[name] = group

    contracts: Counter[str] = Counter()
    for row in suppliers:
        supplier = clean(row.get("supplier"))
        if supplier:
            contracts[supplier] += 1

    price_rows: Counter[str] = Counter()
    for row in prices:
        brand = clean(row.get("brand"))
        if brand:
            price_rows[brand] += 1

    seen: set[str] = set()
    rows: list[dict[str, str | int]] = []
    for row in brands:
        brand = clean(row.get("brand"))
        if not brand or brand in seen:
            continue
        seen.add(brand)
        founded_raw = clean(row.get("founded"))
        try:
            founded: int | None = int(founded_raw)
        except ValueError:
            founded = None
        country = clean(row.get("country"))
        rows.append(
            {
                "brand": brand,
                "country": country,
                "founded": founded if founded is not None else "",
                "age_2026": CURRENT_YEAR - founded if founded is not None else "",
                "owner_group": owner_of.get(brand, ""),
                "disciplines": clean(row.get("disciplines")),
                "price_rows": price_rows.get(brand, 0),
                "team_contracts": contracts.get(brand, 0),
                "source": "Kit Index (SRC-010) via DT-004/DT-006",
            }
        )

    rows.sort(key=lambda r: str(r["brand"]).lower())
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "brand",
                "country",
                "founded",
                "age_2026",
                "owner_group",
                "disciplines",
                "price_rows",
                "team_contracts",
                "source",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    total = len(rows)
    countries = Counter(r["country"] for r in rows if r["country"])
    founded = [r for r in rows if r["founded"] != ""]
    decades = Counter((int(r["founded"]) // 10) * 10 for r in founded)
    owned = [r for r in rows if r["owner_group"]]
    groups = Counter(r["owner_group"] for r in owned)

    print(f"rows: {total}")
    print(f"country filled: {sum(countries.values())}/{total} ({sum(countries.values())/total:.1%})")
    print(f"founded filled: {len(founded)}/{total} ({len(founded)/total:.1%})")
    print(f"owner group known: {len(owned)}/{total} ({len(owned)/total:.1%}) across {len(groups)} groups")
    print(f"contracts matched: {sum(1 for r in rows if r['team_contracts'])} brands, {sum(contracts.values())} rows")
    print("top countries:")
    for name, n in countries.most_common(20):
        print(f"  {name:>18} {n:>3}")
    print("decades:")
    for decade in sorted(decades):
        print(f"  {decade}s {decades[decade]:>3}")
    print("groups:")
    for name, n in groups.most_common():
        print(f"  {name:>28} {n:>2}")


if __name__ == "__main__":
    main()
