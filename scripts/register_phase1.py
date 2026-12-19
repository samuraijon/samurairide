#!/usr/bin/env python3
"""Add the Phase 1 and Phase 2 rows to data/register.csv.

Idempotent: a row whose id already exists is left alone. Hashes are read from
the derived table's meta.json, so the register cannot disagree with the file it
describes.

Run: python3 scripts/register_phase1.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "data" / "register.csv"


def meta(dt: str) -> dict:
    for p in (ROOT / "data" / "derived").glob("*.meta.json"):
        obj = json.loads(p.read_text(encoding="utf-8"))
        if obj.get("id") == dt:
            return obj
    raise SystemExit(f"no meta for {dt}")


def rows_count(path: str) -> int:
    with open(ROOT / path, encoding="utf-8") as fh:
        return sum(1 for _ in fh) - 1


def main() -> int:
    with open(REG, encoding="utf-8", newline="") as fh:
        existing = list(csv.DictReader(fh))
    fields = list(existing[0].keys())
    known = {r["id"] for r in existing}

    def add(row: dict) -> None:
        if row["id"] in known:
            return
        existing.append({k: row.get(k, "") for k in fields})
        known.add(row["id"])

    def put(row_id: str, **changes) -> None:
        for row in existing:
            if row["id"] == row_id:
                row.update(changes)

    day, due, verify = "2026-12-11", "2027-12-11", "2026-12-11"
    r2_due = "2027-03-13"

    add({
        "id": "SRC-046", "kind": "source",
        "name": "LeTourDataSet - every Tour de France rider and stage (Camminady)",
        "url": "https://github.com/thomascamminady/LeTourDataSet",
        "licence": "MIT", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "118 editions: 113 men 1903-2026, 5 women 2022-2026; four CSVs",
        "notes": "Independent compile of rider and stage results. Raw CSVs stay in data/raw/letour; derived to DT-086 and DT-087. No family name in the source is a private person.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "DS-020", "kind": "retrieval",
        "name": "LeTourDataSet four CSVs (data/raw/letour/)",
        "url": "https://raw.githubusercontent.com/thomascamminady/LeTourDataSet/master/data/men/TDF_Riders_History.csv",
        "licence": "MIT", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "men and women riders and stages; 118 editions",
        "notes": "Four files: TDF_Riders_History, TDF_Stages_History, TDFF_Riders_History, TDFF_Stages_History. Exact hashes are recomputed by scripts/ingest_tier0.py where the rows overlap.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    e = meta("DT-086")
    v = meta("DT-087")
    add({
        "id": "DT-086", "kind": "derived",
        "name": "Tour de France editions from the independent compile, 1903-2026",
        "url": "data/derived/letour-editions.csv", "licence": "MIT", "class": "A",
        "retrieved": day, "sha256": e["output_sha256"],
        "coverage": f"{e['rows']} editions: 113 men, 5 women",
        "notes": "Recipe scripts/letour_ingest.py. One row per edition; finishers counts classified riders; speed only where the result type is time. Used to cross-check DT-001, never to overwrite it.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "DT-087", "kind": "derived",
        "name": "LeTourDataSet validation against DT-001",
        "url": "data/derived/letour-validation.csv", "licence": "MIT", "class": "A",
        "retrieved": day, "sha256": v["output_sha256"],
        "coverage": f"{v['rows']} checks: ingest and cross-check rows",
        "notes": "Recipe scripts/letour_ingest.py. Ingest checks must pass; cross-check rows record a difference with DT-001, including the as-ran 2025 and 2026 routes, and are never used to overwrite it.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "SRC-044", "kind": "source",
        "name": "Wikidata Query Service - cycling races and teams",
        "url": "https://query.wikidata.org/",
        "licence": "CC0 1.0", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "Cycle races P31/P279* Q15091377 and cycling teams P31 Q1785271, with country and inception",
        "notes": "A SPARQL snapshot, not a live feed. The extract and its 12-step coverage funnel are DT-088, DT-089 and DT-092.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "DS-021", "kind": "retrieval",
        "name": "Wikidata SPARQL extract (data/raw/wikidata/)",
        "url": "https://query.wikidata.org/sparql",
        "licence": "CC0 1.0", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "racing.json and teams.json; exact row counts in DT-088 and DT-092",
        "notes": "The query text is in scripts/wikidata_cycling.py. The raw JSON is not committed; the derived tables are.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    for dt, name, label in (
        ("DT-088", "Wikidata cycling race extract", "races"),
        ("DT-092", "Wikidata cycling team extract", "teams"),
    ):
        m = meta(dt)
        add({
            "id": dt, "kind": "derived", "name": name,
            "url": m["path"], "licence": "CC0 1.0", "class": "A", "retrieved": day,
            "sha256": m["output_sha256"], "coverage": f"{m['rows']} {label}",
            "notes": "Recipe scripts/wikidata_cycling.py; direct class for teams, class plus subclasses for races. Snapshot, not a live feed.",
            "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
            "usage_basis": "open-licence",
        })
    m = meta("DT-089")
    add({
        "id": "DT-089", "kind": "derived", "name": "Wikidata coverage funnel",
        "url": m["path"], "licence": "CC0 1.0 (Wikidata); CC BY 4.0 (DT-003)", "class": "A",
        "retrieved": day, "sha256": m["output_sha256"],
        "coverage": f"{m['rows']} funnel steps",
        "notes": "Recipe scripts/wikidata_cycling.py. Exact and token matches are reported separately; an unmatched name is never guessed into a match.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "SRC-045", "kind": "source",
        "name": "DfT STATS19 per-year tables 2021-2023",
        "url": "https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data",
        "licence": "Open Government Licence v3.0", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "3 years x 3 tables: casualty, collision and vehicle",
        "notes": "Cite: Department for Transport, STATS19 road safety open data, per-year casualty, collision and vehicle tables 2021-2023 (accessed 2026-12-11). The 2019 and 2020 per-year files return 404 at this endpoint and sit in the older bundle, recorded as a gap.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    add({
        "id": "DS-019", "kind": "retrieval",
        "name": "STATS19 per-year CSVs 2021-2023 (data/raw/stats19/)",
        "url": "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2021.csv",
        "licence": "Open Government Licence v3.0", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "9 files: casualty, collision and vehicle for 2021, 2022 and 2023",
        "notes": "Cite: Department for Transport, STATS19 per-year open data, 2021-2023. Files stay gitignored; the inventory records size, hash and rows.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    for dt, name, grade, due_date in (
        ("DT-090", "Tier 0 ingest inventory", "R3", due),
        ("DT-091", "Variable audit across every derived table", "R3", due),
    ):
        m = meta(dt)
        add({
            "id": dt, "kind": "derived", "name": name,
            "url": m["path"], "licence": m["licence"], "class": "B", "retrieved": day,
            "sha256": m["output_sha256"], "coverage": m.get("rules", [""])[0],
            "notes": f"Recipe {m['recipe']}. {m['rows']} rows. Covers every held Tier 0 source or every derived table.",
            "refresh_grade": grade, "last_verified": verify, "next_due": due_date,
            "usage_basis": "open-licence",
        })

    # --- Phase 1 completion: recovered STATS19, GoldenCheetah manifest,
    # Eco-Counter and GBFS snapshot. ---------------------------------------
    put("SRC-027", notes=(
        "Per-activity peak W/kg at five durations. The 185-file Hub manifest is DT-095 with every "
        "LFS sha256; the README and athletes table are held. The 52.2 GB shard set is not downloaded."
    ))
    put("SRC-045", notes=(
        "Cite: Department for Transport, STATS19 road safety open data, per-year casualty, collision "
        "and vehicle tables 2021-2023 (accessed 2026-12-11). 2019 and 2020 come from SRC-049."
    ))
    add({
        "id": "SRC-047", "kind": "source",
        "name": "Eco-Counter bike counts via MobiData BW",
        "url": "https://mobidata-bw.de/dataset/eco-counter-fahrradzahler",
        "licence": "Datenlizenz Deutschland - Namensnennung 2.0", "class": "A",
        "retrieved": day, "sha256": "",
        "coverage": "Annual daily files 2019-2024; 624 counter-years in DT-096",
        "notes": "Official Baden-Wurttemberg redistribution of the Eco-Counter daily counts. Attribution: MobiData BW / Eco-Counter. Open bulk export, so usable under the open licence; the Eco-Visio public API returned 404 for the id tried.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "DS-023", "kind": "retrieval",
        "name": "Eco-Counter annual daily JSON 2019-2024 (data/raw/ecocounter/)",
        "url": "https://mobidata-bw.de/daten/eco-counter/v2/fahrradzaehler_tageswerten_2023.json.gz",
        "licence": "Datenlizenz Deutschland - Namensnennung 2.0", "class": "A",
        "retrieved": day, "sha256": "",
        "coverage": "Six .json.gz files, one per year 2019-2024; hashes in DT-090",
        "notes": "Each file lists every counter with IN, OUT and ALL channels. DT-096 sums ALL only, so no direction is double-counted. Files stay gitignored; the inventory records size and sha256.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    add({
        "id": "SRC-048", "kind": "source",
        "name": "GBFS public bike-share feeds (Citi Bike, Velib, Bicing)",
        "url": "https://github.com/MobilityData/gbfs",
        "licence": "GBFS public feed; operator terms", "class": "B",
        "retrieved": day, "sha256": "",
        "coverage": "Three systems, 4,594 stations at one timestamp in DT-097",
        "notes": "Cite: Citi Bike (Lyft), Velib' Metropole and Bicing official GBFS feeds, station_information, accessed 2026-12-11. A live feed, not an archive: the derived table is one snapshot and says so.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    add({
        "id": "DS-024", "kind": "retrieval",
        "name": "GBFS discovery and station snapshots (data/raw/gbfs/)",
        "url": "https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json",
        "licence": "GBFS public feed; operator terms", "class": "B",
        "retrieved": day, "sha256": "",
        "coverage": "Six JSON files: discovery and station_information for three systems",
        "notes": "Cite: official GBFS feeds, accessed 2026-12-11. Each file's sha256 is in DT-090 and DT-097. The snapshot date is in the derived table, so it is never read as a time series.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    add({
        "id": "SRC-049", "kind": "source",
        "name": "DfT STATS19 complete 1979-latest files",
        "url": "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-1979-latest-published-year.csv",
        "licence": "Open Government Licence v3.0", "class": "A",
        "retrieved": day, "sha256": "",
        "coverage": "Collision, vehicle and casualty tables; 2019 and 2020 cut out for DT-094",
        "notes": "Cite: Department for Transport, STATS19 complete casualty, collision and vehicle files, 1979 to the latest published year (accessed 2026-12-11). The per-year path does not serve 2019-2020; this complete file does. Whole-response hashes are in complete-retrieval.json.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    add({
        "id": "DS-025", "kind": "retrieval",
        "name": "STATS19 2019-2020 extracts (data/raw/stats19/)",
        "url": "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-1979-latest-published-year.csv",
        "licence": "Open Government Licence v3.0", "class": "A",
        "retrieved": day, "sha256": "",
        "coverage": "208,735 collision, 383,756 vehicle and 268,742 casualty rows kept from 4.3 GB streamed",
        "notes": "Cite: Department for Transport, STATS19 complete files, 2019-2020 rows. Three extracts held; hashes and row counts in complete-retrieval.json and DT-094.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "official-facts",
    })
    add({
        "id": "DS-022", "kind": "retrieval",
        "name": "GoldenCheetah OpenData manifest, README and athletes table",
        "url": "https://huggingface.co/api/datasets/GoldenCheetah/opendata-test/tree/main?recursive=true",
        "licence": "CC0 1.0", "class": "A", "retrieved": day, "sha256": "",
        "coverage": "185 files, 52.2 GB manifest; README and 725,712-byte athletes table held",
        "notes": "Every file's LFS sha256 is recorded in DT-095. The README, athletes, activities, raw_json and timeseries_exceptions tables are held; the 92-file timeseries table (46.95 GB) is not downloaded and is an accepted out-of-scope limit for release 1 (LIM-016) because it does not fit the 32 GB workspace (22 GB free on 2026-12-18). Release charts use the held GoldenCheetah files and no release step depends on the remaining 92 files.",
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })
    for dt, name, coverage, notes in (
        ("DT-094", "STATS19 coverage by table and year, 2019-2023",
         "15 table-year rows; 2019-2020 from the complete file",
         "Recipe scripts/stats19_series.py. One row per table and year, with row count, pedal-cycle casualties, extract hash and whole-response hash."),
        ("DT-095", "GoldenCheetah OpenData file manifest",
         "185 files, 52,200,436,938 bytes, LFS sha256 per file",
         "Recipe scripts/goldencheetah_deposit.py. The README and athletes table are held; every shard is recorded, not downloaded."),
        ("DT-096", "Eco-Counter daily counts by counter and year",
         "624 counter-years, 2019-2024",
         "Recipe scripts/ecocounter_ingest.py. Sums the ALL direction only; raw annual files stay gitignored with hashes in DT-090."),
        ("DT-097", "GBFS station snapshot",
         "3 systems, 4,594 stations, one timestamp",
         "Recipe scripts/gbfs_snapshot.py. A snapshot, not a time series; the retrieval time is a column, not an assumption."),
    ):
        m = meta(dt)
        add({
            "id": dt, "kind": "derived", "name": name,
            "url": m["path"], "licence": m["licence"], "class": "B", "retrieved": day,
            "sha256": m["output_sha256"], "coverage": coverage,
            "notes": notes,
            "refresh_grade": "R3", "last_verified": verify, "next_due": due,
            "usage_basis": "open-licence" if dt in ("DT-095", "DT-096") else "official-facts",
        })

    put("DT-094", notes=(
        "Cite: Department for Transport, STATS19 complete casualty, collision and vehicle files "
        "(accessed 2026-12-11). Recipe scripts/stats19_series.py. One row per table and year, with "
        "row count, pedal-cycle casualties, extract hash and whole-response hash."
    ))
    put("DT-097", notes=(
        "Cite: Citi Bike (Lyft), Velib' Metropole and Bicing official GBFS feeds, accessed 2026-12-11. "
        "Recipe scripts/gbfs_snapshot.py. A snapshot, not a time series; the retrieval time is a "
        "column, not an assumption."
    ))

    # GR-002 / GR-012: the kit crawl now has 147 measured images, a decision row
    # for every candidate and a scheduled workflow.
    kit = ROOT / "data" / "derived" / "kit-images.csv"
    pal = ROOT / "data" / "derived" / "kit-palettes.csv"
    kit_sha = hashlib.sha256(kit.read_bytes()).hexdigest()
    kit_rows = sum(1 for _ in kit.open(encoding="utf-8")) - 1
    pal_rows = sum(1 for _ in pal.open(encoding="utf-8")) - 1
    put("DT-005", sha256=kit_sha,
        coverage=f"{kit_rows} images and {pal_rows} palette rows (up to 8 per image)",
        notes=("Stored files in data/raw/kit-images; palettes in data/derived/kit-palettes.csv. "
               "Built by scripts/kit_archive.py / kit_fast_crawl.py; every candidate has a row in DT-098. "
               "The raw files stay gitignored, the manifest and hashes are committed."))
    m = meta("DT-098")
    add({
        "id": "DT-098", "kind": "derived",
        "name": "Kit crawl decision log",
        "url": m["path"], "licence": "Commons licence per row", "class": "B", "retrieved": day,
        "sha256": m["output_sha256"],
        "coverage": f"{m['rows']} candidate decisions; kept, refused and skipped all recorded",
        "notes": ("Recipe scripts/kit_fast_crawl.py and scripts/kit_archive.py. One row per candidate "
                  "with a reason; non-free files are refused before download; six pre-log images are "
                  "backfilled, not hidden. The scheduled run is .github/workflows/kit-crawl.yml."),
        "refresh_grade": "R2", "last_verified": verify, "next_due": r2_due,
        "usage_basis": "open-licence",
    })

    m = meta("DT-093")
    add({
        "id": "DT-093", "kind": "derived",
        "name": "Table-level descriptives across the corpus",
        "url": m["path"], "licence": m["licence"], "class": "B", "retrieved": day,
        "sha256": m["output_sha256"],
        "coverage": f"{m['rows']} derived tables: rows, variables, year range, empty share, join keys",
        "notes": "Recipe scripts/descriptives.py reads DT-091 and writes one row per table. The /about-the-data/ page renders this file at build time.",
        "refresh_grade": "R3", "last_verified": verify, "next_due": due,
        "usage_basis": "open-licence",
    })

    with open(REG, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(existing)
    print(f"register: {len(existing)} rows ({len(existing) - len(known) + len(known)}); added {len(known) - len({r['id'] for r in csv.DictReader(open(REG, encoding='utf-8'))})}")
    print(f"total rows now: {len(existing)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
