#!/usr/bin/env python3
"""Verify every held retrieval against the sha256 in the register - GR-013 R1.

R1's done-when is "manifest row with sha256; n stated and published". A manifest
row that nobody re-checks is a claim; this is the check. It reads the register,
hashes the local raw file, and fails loudly on a mismatch or a missing file.

    python3 scripts/verify_deposit.py            # check, print, exit 1 on failure
    python3 scripts/verify_deposit.py --write    # also write verification/deposit-hashes.txt

The 727 MB deposit and the 402 MB zip are hashed in chunks; nothing is loaded whole.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "data/register.csv"
OUT = ROOT / "verification/deposit-hashes.txt"

# retrieval id -> local path, as recorded in the register notes
FILES = {
    "DS-001": "data/raw/tour-winners.html",
    "DS-003": "data/raw/ugent/race_results_2017_2023.csv",
    "DS-004": "data/raw/ugent/structured_course_data.csv",
    "DS-005": "data/raw/ugent/gpx_files.zip",
    "DS-006": "data/raw/uci/results_2021_10_08.csv",
}

# Retrievals that are API responses and were never archived. Listed so that the
# gap is visible in the evidence, not silently absent from it.
NOT_ARCHIVED = {
    "DS-002": "Wikidata API batch; responses not archived (recorded gap, see NC-004 candidate in the register)",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    register = {r["id"]: r for r in csv.DictReader(open(REGISTER, encoding="utf-8"))}
    lines = ["GR-013 R1 - deposit hash verification", "=" * 38, ""]
    failures = 0

    for rid, rel in FILES.items():
        row = register.get(rid)
        if row is None:
            lines.append(f"FAIL {rid}: no register row")
            failures += 1
            continue
        path = ROOT / rel
        if not path.exists():
            lines.append(f"FAIL {rid}: {rel} missing")
            failures += 1
            continue
        actual = digest(path)
        expected = row.get("sha256", "")
        ok = actual == expected
        failures += 0 if ok else 1
        lines.append(
            f"{'ok  ' if ok else 'FAIL'} {rid}  {rel}  {path.stat().st_size:,} bytes\n"
            f"     sha256 {actual}" + ("" if ok else f"\n     register {expected}")
        )

    for rid, note in NOT_ARCHIVED.items():
        lines.append(f"gap  {rid}: {note}")

    lines.append("")
    lines.append(f"{len(FILES)} file(s) checked, {failures} failure(s)")
    text = "\n".join(lines)
    print(text)

    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text + "\n", encoding="utf-8")
        print(f"\nwritten to {OUT.relative_to(ROOT)}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
