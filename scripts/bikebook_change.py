#!/usr/bin/env python3
"""bikebook_change.py - DT-053: how the modern bike changed, 2012-2026.

Source: Bike Book (bikeindex/bikebook), CC BY-SA 4.0, SRC-023. One JSON file per
model under vehicle_models/<make>/<year>/<model>.json. This recipe reads a local
checkout and writes one row per year.

Rules:
  * type is "bike" and propulsion is exactly ["foot-pedal"]; e-bikes are excluded;
  * a year is any key in the model's `years` object, 2012-2026;
  * a model's specification is counted in every year the model is listed, because
    Bike Book repeats a model's parts across its model years;
  * each share has its own denominator: the model-years where that field is
    recorded. A model with no brake record is not counted as a rim brake;
  * brake class takes one value per model, by priority: hydraulic disc, then
    mechanical disc, then rim (caliper, linear-pull, u-brake); other types are
    "other";
  * rear speeds are read from the drivetrain strings ("12-rear");
  * wheel size is read from bsd: 622 is 700c/29", 584 is 650b/27.5";
  * frame material is read from frame.material: composite, aluminum, steel, other.

Writes data/derived/bike-change.csv and .meta.json, plus verification/bike-change.txt.
Pass the vehicle_models directory as argv[1] to use another checkout.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = pathlib.Path(
    sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data/raw/bikebook/vehicle_models")
)
OUT = ROOT / "data" / "derived" / "bike-change.csv"
META = ROOT / "data" / "derived" / "bike-change.meta.json"
VERIFY = ROOT / "verification" / "bike-change.txt"

YEARS = list(range(2012, 2027))
RIM = {"caliper", "linear-pull", "u-brake"}
DISC_H = {"disc-hydraulic"}
DISC_M = {"disc-mechanical"}

# year -> counters
brake = {y: {"hydraulic": 0, "mechanical": 0, "rim": 0, "other": 0} for y in YEARS}
material = {y: {"carbon": 0, "aluminum": 0, "steel": 0, "other": 0} for y in YEARS}
gears = {y: {"twelve": 0, "eleven_plus": 0, "total": 0} for y in YEARS}
wheels = {y: {"700": 0, "650b": 0, "total": 0} for y in YEARS}
models = {y: set() for y in YEARS}
model_years = {y: 0 for y in YEARS}


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    bike_files = 0
    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if (bike.get("propulsion") or []) != ["foot-pedal"]:
            continue
        bike_files += 1
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        held = sorted(int(y) for y in years if str(y).isdigit() and 2012 <= int(y) <= 2026)
        if not held:
            continue
        bike_id = bike.get("id") or path.stem

        brake_type = None
        for item in bike.get("brakes") or []:
            btype = (item or {}).get("type") if isinstance(item, dict) else None
            if btype in DISC_H:
                brake_type = "hydraulic"
                break
            if btype in DISC_M:
                brake_type = "mechanical"
            elif btype in RIM and brake_type is None:
                brake_type = "rim"
            elif btype and btype not in DISC_H | DISC_M | RIM and brake_type is None:
                brake_type = "other"

        mat = (bike.get("frame") or {}).get("material")
        mat_class = {"composite": "carbon", "aluminum": "aluminum", "steel": "steel"}.get(
            mat, "other"
        )

        rear = None
        for part in bike.get("drivetrain") or []:
            if isinstance(part, str):
                match = re.match(r"^(\d+)-rear$", part)
                if match:
                    rear = int(match.group(1))

        bsds = set()
        for wheel in bike.get("wheels") or []:
            if isinstance(wheel, dict) and isinstance(wheel.get("bsd"), int):
                bsds.add(wheel["bsd"])

        for year in held:
            model_years[year] += 1
            models[year].add(bike_id)
            if brake_type:
                brake[year][brake_type] += 1
            material[year][mat_class] += 1
            if rear:
                gears[year]["total"] += 1
                if rear == 12:
                    gears[year]["twelve"] += 1
                if rear >= 11:
                    gears[year]["eleven_plus"] += 1
            if bsds:
                wheels[year]["total"] += 1
                if 622 in bsds:
                    wheels[year]["700"] += 1
                if 584 in bsds:
                    wheels[year]["650b"] += 1

    def pct(part: int, total: int) -> float:
        return round(part / total * 100, 1) if total else 0.0

    rows = []
    for year in YEARS:
        n = model_years[year]
        if n == 0:
            continue
        b = brake[year]
        btotal = sum(b.values())
        m = material[year]
        mtotal = sum(m.values())
        g = gears[year]
        w = wheels[year]
        rows.append(
            {
                "year": year,
                "models": len(models[year]),
                "model_years": n,
                "brake_models": btotal,
                "disc_hydraulic": b["hydraulic"],
                "disc_mechanical": b["mechanical"],
                "rim": b["rim"],
                "brake_other": b["other"],
                "disc_hydraulic_pct": pct(b["hydraulic"], btotal),
                "disc_mechanical_pct": pct(b["mechanical"], btotal),
                "rim_pct": pct(b["rim"], btotal),
                "material_models": mtotal,
                "carbon": m["carbon"],
                "aluminum": m["aluminum"],
                "steel": m["steel"],
                "material_other": m["other"],
                "carbon_pct": pct(m["carbon"], mtotal),
                "aluminum_pct": pct(m["aluminum"], mtotal),
                "steel_pct": pct(m["steel"], mtotal),
                "gear_models": g["total"],
                "twelve_speed": g["twelve"],
                "eleven_plus": g["eleven_plus"],
                "twelve_speed_pct": pct(g["twelve"], g["total"]),
                "eleven_plus_pct": pct(g["eleven_plus"], g["total"]),
                "wheel_models": w["total"],
                "wheel_700": w["700"],
                "wheel_650b": w["650b"],
                "wheel_700_pct": pct(w["700"], w["total"]),
                "wheel_650b_pct": pct(w["650b"], w["total"]),
            }
        )

    if not rows:
        raise SystemExit("no rows written")

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-053",
        "path": "data/derived/bike-change.csv",
        "recipe": "scripts/bikebook_change.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "CC BY-SA 4.0 (Bike Book)",
        "generated": "2026-12-11",
        "rules": [
            "type bike and propulsion exactly foot-pedal; e-bikes excluded",
            "a year is a key in the model years object, 2012-2026",
            "a model spec counts in every year the model is listed",
            "each share uses the model-years where that field is recorded",
            "brake class: hydraulic disc, else mechanical disc, else rim, else other",
            "rear speeds read from the drivetrain strings (12-rear); 11+ means 11 or more",
            "wheel size from bsd: 622 = 700c/29 in, 584 = 650b/27.5 in",
            "frame material from frame.material; composite = carbon",
        ],
        "coverage": {
            "bike_files": bike_files,
            "model_years": sum(model_years.values()),
            "years": len(rows),
            "first_year": rows[0]["year"],
            "last_year": rows[-1]["year"],
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "DT-053 how the modern bike changed, 2012-2026 - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"pedal-bike files {bike_files}; model-years {sum(model_years.values())}",
    ]
    for row in rows:
        lines.append(
            f"{row['year']}  models={row['models']:>5} years={row['model_years']:>6} "
            f"disc={row['disc_hydraulic_pct'] + row['disc_mechanical_pct']:>5.1f}% "
            f"rim={row['rim_pct']:>5.1f}% carbon={row['carbon_pct']:>5.1f}% "
            f"12sp={row['twelve_speed_pct']:>5.1f}% 650b={row['wheel_650b_pct']:>5.1f}%"
        )
    lines.append("RESULT: PASS" if len(rows) == 15 else "RESULT: FAIL")
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} rows, {sum(model_years.values()):,} pedal model-years, sha256 {digest[:16]}...")
    for row in rows:
        print(
            f"  {row['year']} n={row['model_years']:>6} "
            f"disc={row['disc_hydraulic_pct'] + row['disc_mechanical_pct']:>5.1f}% "
            f"rim={row['rim_pct']:>5.1f}% carbon={row['carbon_pct']:>5.1f}% "
            f"12sp={row['twelve_speed_pct']:>5.1f}% 650b={row['wheel_650b_pct']:>5.1f}%"
        )
    return 0 if len(rows) == 15 else 1


if __name__ == "__main__":
    sys.exit(main())
