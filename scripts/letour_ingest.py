#!/usr/bin/env python3
"""Ingest and validate LeTourDataSet (Camminady, MIT).

Four CSVs: every men's Tour de France rider result 1903-2026 and every
Tour de France Femmes result 2022-2026, plus one row per stage. The raw files
stay in data/raw/letour (gitignored); this recipe commits two small tables:

  data/derived/letour-editions.csv    one row per edition, both genders
  data/derived/letour-validation.csv  every check, with expected and actual

Validation is the point. The set is an independent compile, so its distances
and times are compared with `DT-001` (the Tour winners table the site already
publishes). A difference is recorded, not overwritten: 2025 and 2026 have
as-ran distances, and the dataset may carry the planned route.

Run: python3 scripts/letour_ingest.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "letour"
BASE = "https://raw.githubusercontent.com/thomascamminady/LeTourDataSet/master/data"
FILES = {
    "men_riders": "men/TDF_Riders_History.csv",
    "men_stages": "men/TDF_Stages_History.csv",
    "women_riders": "women/TDFF_Riders_History.csv",
    "women_stages": "women/TDFF_Stages_History.csv",
}
EDITIONS = ROOT / "data" / "derived" / "letour-editions.csv"
VALIDATION = ROOT / "data" / "derived" / "letour-validation.csv"
UA = "cycling-measured/1.0 (handbook data build)"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(rel: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 1000:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(f"{BASE}/{rel}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as fh:
        fh.write(r.read())


def num(value: str) -> float | None:
    text = (value or "").strip().replace(",", "")
    try:
        return float(text)
    except ValueError:
        return None


def main() -> int:
    for key, rel in FILES.items():
        fetch(rel, RAW / f"{key}.csv")

    editions: list[dict] = []
    for gender, key, label in (("men", "men_riders", "Men's Tour de France"),
                               ("women", "women_riders", "Tour de France Femmes")):
        with open(RAW / f"{key}.csv", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        by_year: dict[str, list[dict]] = {}
        for r in rows:
            by_year.setdefault((r.get("Year") or "").strip(), []).append(r)
        for year, group in sorted(by_year.items()):
            if not year.isdigit():
                continue
            ranked = [r for r in group if (r.get("Rank") or "").strip() == "1"]
            first = ranked[0] if ranked else {}
            runner = next((r for r in group if (r.get("Rank") or "").strip() == "2"), {})
            secs = num(first.get("TotalSeconds", ""))
            run_secs = num(runner.get("TotalSeconds", ""))
            distance = num(first.get("Distance (km)", ""))
            stages = int(num(first.get("Number of stages", "")) or 0)
            result_type = (first.get("ResultType") or "").strip().lower()
            editions.append({
                "gender": gender,
                "label": label,
                "year": int(year),
                "finishers": len(group),
                "distance_km": "" if distance is None else f"{distance:.0f}",
                "stages": stages,
                "result_type": result_type,
                "winner": (first.get("Rider") or "").strip().title(),
                "winner_team": (first.get("Team") or "").strip(),
                "winner_seconds": "" if secs is None else int(secs),
                "runner_up": (runner.get("Rider") or "").strip().title(),
                "runner_up_seconds": "" if run_secs is None else int(run_secs),
                "margin_seconds": "" if secs is None or run_secs is None else int(run_secs - secs),
                "speed_kmh": ("" if distance is None or not secs or result_type != "time"
                              else f"{distance / (secs / 3600):.2f}"),
                "source_id": "DS-020",
                "licence": "MIT",
            })

    EDITIONS.parent.mkdir(parents=True, exist_ok=True)
    fields = list(editions[0].keys())
    with open(EDITIONS, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(editions)

    checks: list[dict] = []

    def check(name: str, expected, actual, test, note: str = "") -> None:
        ok = test(expected, actual)
        checks.append({"check": name, "kind": "ingest", "expected": expected,
                       "actual": actual, "pass": "yes" if ok else "no", "note": note})

    men = [e for e in editions if e["gender"] == "men"]
    women = [e for e in editions if e["gender"] == "women"]
    check("men's editions", 113, len(men), lambda e, a: e == a,
          "The repository README says every men's edition, 1903-2026")
    check("women's editions", 5, len(women), lambda e, a: e == a,
          "Tour de France Femmes since the 2022 relaunch")
    no_winner = [str(e["year"]) for e in editions if not e["winner"]]
    known_gap = {str(y) for y in range(1999, 2006)}  # DT-001 records no winner in these years
    unexpected_winner = [y for y in no_winner if y not in known_gap]
    check("editions without a rank-1 row are the known 1999-2005 gap", 0,
          len(unexpected_winner), lambda e, a: e == a,
          "no rank-1 row for: " + (", ".join(no_winner) if no_winner else "none"))
    no_distance = [str(e["year"]) for e in editions if not e["distance_km"]]
    unexpected_distance = [y for y in no_distance if y not in known_gap]
    check("editions without a distance are the known 1999-2005 gap", 0,
          len(unexpected_distance), lambda e, a: e == a,
          "no distance for: " + (", ".join(no_distance) if no_distance else "none"))
    timed = [e for e in editions if e["result_type"] == "time"]
    check("a positive time on every timed edition", len(timed),
          sum(1 for e in timed if e["winner_seconds"]), lambda e, a: e == a)

    duplicate = 0
    seen = set()
    for e in editions:
        key = (e["gender"], e["year"])
        if key in seen:
            duplicate += 1
        seen.add(key)
    check("no duplicate gender-year", 0, duplicate, lambda e, a: e == a)

    # The independent compile against DT-001. This is a cross-check, not an
    # ingest test: a difference is recorded as such, because 2025 and 2026 are
    # as-ran on DT-001 while the dataset may carry the planned route.
    with open(ROOT / "data" / "derived" / "tour-winners.csv", encoding="utf-8", newline="") as fh:
        tour = {int(r["year"]): r for r in csv.DictReader(fh)}
    distance_match = time_match = 0
    for e in men:
        ref = tour.get(e["year"])
        if not ref:
            continue
        ours = float(ref["distance_km"])
        theirs = float(e["distance_km"] or 0)
        same = abs(ours - theirs) <= 0.5
        distance_match += 1 if same else 0
        checks.append({
            "check": f"distance {e['year']} vs DT-001", "kind": "crosscheck",
            "expected": f"{ours:.1f}", "actual": f"{theirs:.1f}",
            "pass": "same" if same else "differs",
            "note": "" if same else "as-ran distance differs from the dataset's edition distance",
        })
        if ref["time_s"] and e["winner_seconds"]:
            same_t = abs(int(ref["time_s"]) - int(e["winner_seconds"])) <= 1
            time_match += 1 if same_t else 0
            checks.append({
                "check": f"time {e['year']} vs DT-001", "kind": "crosscheck",
                "expected": ref["time_s"], "actual": e["winner_seconds"],
                "pass": "same" if same_t else "differs",
                "note": "" if same_t else "winning time differs by more than one second",
            })

    paired = [e for e in men if e["year"] in tour]
    checks.append({"check": "distance agrees with DT-001 (0.5 km)", "kind": "crosscheck",
                   "expected": len(paired), "actual": distance_match,
                   "pass": "same" if distance_match == len(paired) else "differs",
                   "note": "a planned-route row differs by design; the per-year rows name every case"})
    timed_men = [e for e in paired if e["winner_seconds"]]
    checks.append({"check": "winning time agrees with DT-001 (1 s)", "kind": "crosscheck",
                   "expected": len(timed_men), "actual": time_match,
                   "pass": "same" if time_match == len(timed_men) else "differs",
                   "note": "a difference is recorded in the per-year cross-check rows"})

    with open(VALIDATION, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["check", "kind", "expected", "actual", "pass", "note"],
                           lineterminator="\r\n")
        w.writeheader()
        w.writerows(checks)

    generated = "2026-12-11"
    e_digest = sha256(EDITIONS)
    v_digest = sha256(VALIDATION)
    inputs = [{"id": "DS-020", "path": f"data/raw/letour/{k}.csv",
               "url": f"{BASE}/{v}"} for k, v in FILES.items()]
    (ROOT / "data" / "derived" / "letour-editions.meta.json").write_text(json.dumps({
        "id": "DT-086",
        "path": "data/derived/letour-editions.csv",
        "recipe": "scripts/letour_ingest.py",
        "inputs": inputs,
        "output_sha256": e_digest,
        "rows": len(editions),
        "generated": generated,
        "licence": "MIT",
        "rules": [
            "one row per edition, men 1903-2026 and women 2022-2026",
            "finishers counts classified riders in the riders file",
            "speed only where the result type is time and the time is positive",
            "source is an independent compile; DT-001 remains the published winners table",
        ],
    }, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data" / "derived" / "letour-validation.meta.json").write_text(json.dumps({
        "id": "DT-087",
        "path": "data/derived/letour-validation.csv",
        "recipe": "scripts/letour_ingest.py",
        "inputs": inputs + [{"id": "DT-001", "path": "data/derived/tour-winners.csv"}],
        "output_sha256": v_digest,
        "rows": len(checks),
        "generated": generated,
        "licence": "MIT (dataset) and CC BY-SA 4.0 (DT-001 comparison)",
        "rules": [
            "every check carries expected and actual",
            "a difference is recorded, not corrected",
            "the cross-check compares the independent compile with DT-001",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    ingest = [c for c in checks if c["kind"] == "ingest"]
    cross = [c for c in checks if c["kind"] == "crosscheck"]
    passed = sum(1 for c in ingest if c["pass"] == "yes")
    same = sum(1 for c in cross if c["pass"] == "same")
    print(f"editions: {len(editions)} ({len(men)} men, {len(women)} women)")
    print(f"ingest checks: {passed}/{len(ingest)} pass")
    print(f"cross-check: {same}/{len(cross)} agree, {len(cross) - same} differ (recorded, not overwritten)")
    for c in ingest:
        if c["pass"] == "no":
            print(f"  INGEST {c['check']}: expected {c['expected']}, got {c['actual']} ({c['note']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
