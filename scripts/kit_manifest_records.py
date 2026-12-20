#!/usr/bin/env python3
"""Refresh the kit manifest records after a crawl.

The crawl appends to three CSVs. This script keeps the QMS records and the
reader-facing counts in step with those files:

  SRC-008, DT-005 and DT-098 register rows, crawl meta.json and refresh-queue.csv
  PLAN §27 figures (via project_figures.py, called by the crawler and workflow)
  the kit archive, colour and source notes
  the GR-002 and GR-012 status rows

It is safe to run more than once. Run it only after the crawl has changed one of
the three manifests; the workflow checks that first.

Run: python3 scripts/kit_manifest_records.py
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "data/derived/kit-images.csv"
PAL = ROOT / "data/derived/kit-palettes.csv"
LOG = ROOT / "data/derived/kit-crawl-log.csv"
REGISTER = ROOT / "data/register.csv"
META = ROOT / "data/derived/kit-crawl-log.meta.json"
QUEUE = ROOT / "data/derived/refresh-queue.csv"
BRANCHES = ROOT / "src/lib/branches.ts"
CATEGORIES = ["Cycling jerseys", "Cycling team jerseys", "Cycling clothing"]
SEARCHES = [
    "cycling jersey", "jersey cycling", "cycling jersey team", "cycling kit",
    "bike jersey", "cycling shirt", "maillot cycling team", "vintage cycling jersey",
]


def count(path: Path) -> int:
    with path.open(encoding="utf-8", newline="") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_preserve(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def set_register_row(path: Path, row_id: str, updates: dict[str, str]) -> None:
    with path.open(encoding="utf-8", newline="") as fh:
        text = fh.read()
    lines = text.splitlines(keepends=True)
    header = next(csv.reader([lines[0].rstrip("\r\n")]))
    for i, line in enumerate(lines[1:], 1):
        cells = next(csv.reader([line.rstrip("\r\n")]))
        if cells and cells[0] == row_id:
            for key, value in updates.items():
                cells[header.index(key)] = value
            out = io.StringIO()
            csv.writer(out, lineterminator="").writerow(cells)
            lines[i] = out.getvalue() + ("\r\n" if line.endswith("\r\n") else "\n")
            write_preserve(path, "".join(lines))
            return
    raise SystemExit(f"{path}: no row {row_id}")


def rewrite(path: Path, pattern: str, replacement: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    new, n = re.subn(pattern, replacement, text, count=1, flags=re.M)
    if n != 1:
        raise SystemExit(f"{path}: {label} not found")
    write_preserve(path, new)


def main() -> int:
    images = count(IMG)
    palettes = count(PAL)
    decisions = count(LOG)
    with LOG.open(encoding="utf-8", newline="") as fh:
        log_rows = list(csv.DictReader(fh))
    kept = sum(1 for r in log_rows if r.get("decision") == "kept")
    refused = sum(1 for r in log_rows if r.get("decision") == "refused")
    skipped = sum(1 for r in log_rows if r.get("decision") == "skipped")
    today = date.today().isoformat()
    next_due = (date.today() + timedelta(days=90)).isoformat()
    queue_next_due = (date.today() + timedelta(days=92)).isoformat()
    image_sha = digest(IMG)
    log_sha = digest(LOG)

    meta = json.loads(META.read_text(encoding="utf-8"))
    meta["output_sha256"] = log_sha
    meta["rows"] = decisions
    meta["generated"] = today
    meta["licence"] = "Commons licence per row; free only accepted"
    meta["inputs"] = ([{"id": "SRC-008", "path": f"https://commons.wikimedia.org/wiki/Category:{c.replace(' ', '_')}"}
                       for c in CATEGORIES] +
                      [{"id": "SRC-008", "path": "https://commons.wikimedia.org/w/index.php?search=" +
                        s.replace(" ", "+") + "&ns6=1"} for s in SEARCHES])
    meta["rules"] = [
        "one row per candidate with a decision and a reason",
        "non-free files are refused before download; NC/ND licences are never accepted",
        "accepted free licences: CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free Art Licence, No restrictions",
        "collected from three Commons categories and eight searches, each followed to the end of its continuation chain",
        "candidates are deduplicated by Commons title",
        "a held image with no earlier decision is backfilled, not hidden",
        "the active recipe refreshes register hashes, meta, branch counts, docs and PLAN figures when a manifest changes",
    ]
    META.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    set_register_row(REGISTER, "SRC-008", {
        "name": "Wikimedia Commons - cycling kit and jersey images",
        "licence": "CC0 / Public domain / CC BY / CC BY-SA / GFDL / OGL / Free Art Licence / No restrictions (per file)",
        "coverage": f"{images:,} measured images; {palettes:,} palette rows; 0 non-free",
        "notes": "Free-licensed cycling jerseys, kit graphics and event photographs; licence recorded per row from extmetadata. API and thumbnail host rate-limits (429); crawler paces requests and retries.",
        "last_verified": today,
        "next_due": next_due,
    })
    set_register_row(REGISTER, "DT-005", {
        "licence": "Commons licences per row (CC0/PD/CC BY/CC BY-SA/GFDL/OGL/FAL/No restrictions)",
        "sha256": image_sha,
        "coverage": f"{images:,} images and {palettes:,} palette rows (up to 8 per image)",
        "notes": "Stored files in data/raw/kit-images; palettes in data/derived/kit-palettes.csv. Built by the active scripts/kit_fast_crawl.py (legacy pilot scripts/kit_archive.py); every candidate has a row in DT-098. The raw files stay gitignored, the manifest and hashes are committed.",
        "retrieved": today,
        "last_verified": today,
        "next_due": next_due,
    })
    set_register_row(REGISTER, "DT-098", {
        "licence": "Commons licence per row; free only accepted",
        "sha256": log_sha,
        "coverage": f"{decisions:,} candidate decisions; kept, refused and skipped all recorded",
        "notes": "Active recipe scripts/kit_fast_crawl.py (legacy pilot scripts/kit_archive.py). One row per candidate with a reason; non-free files are refused before download; six pre-log images are backfilled, not hidden. The scheduled run is .github/workflows/kit-crawl.yml.",
        "retrieved": today,
        "last_verified": today,
        "next_due": next_due,
    })
    set_register_row(QUEUE, "DT-005", {
        "last_verified": today,
        "next_due": queue_next_due,
        "days_left": "92",
        "state": "current",
    })

    archive = ROOT / "docs/data/kit-archive.md"
    rewrite(archive, r"^## Status at \d{4}-\d{2}-\d{2}: \d+ images, automated$",
            f"## Status at {today}: {images} images, automated", "status heading")
    rewrite(archive, r"^Measured state: \*\*\d+ images, [\d,]+ palette rows, \d+ crawl decisions\*\*\.",
            f"Measured state: **{images} images, {palettes:,} palette rows, {decisions} crawl decisions**.",
            "measured state")
    rewrite(archive, r"^The crawl is paced and parallel.*$",
            "The crawl is paced and parallel (`scripts/kit_fast_crawl.py`). "
            "It pages each Commons search to the end of its continuation chain and refreshes records, "
            "branch counts and PLAN figures itself after a manifest change. "
            "`.github/workflows/kit-crawl.yml` runs it monthly, on dispatch and when the crawler changes. "
            "A run that changes a manifest refreshes the register, meta and plan figures, then commits "
            "the CSVs and records directly to `handbook/main`; a run with no real diff creates no commit. "
            "An earlier workflow run [48994591641](https://github.com/samuraijon/samurairide/actions/runs/48994591641) "
            "completed green and produced commit `7ac50afbf98d8c5534661d039caa2e5aa0c09b21` "
            "(21 new images, 168 palette rows, 21 decisions); later full-pool runs refresh the same records.",
            "workflow paragraph")

    rewrite(ROOT / "docs/data/kit-colours.md", r"holds \d+ images",
            f"holds {images} images", "kit-colours image count")
    rewrite(ROOT / "docs/data/jersey-colour-sources.md",
            r"`SRC-008` now holds \*\*\d+ measured images\*\* and [\d,]+ palette rows\.",
            f"`SRC-008` now holds **{images} measured images** and {palettes:,} palette rows.",
            "source image count")
    rewrite(ROOT / "docs/data/jersey-colour-sources.md",
            r"a dispatch run commits any real change (?:to a run-id branch|directly to `handbook/main`)",
            "a dispatch run commits any real change directly to `handbook/main`",
            "source workflow wording")

    rewrite(BRANCHES,
            r"note: '\d+ archived images with [\d,]+ palette measurements",
            f"note: '{images} archived images with {palettes:,} palette measurements",
            "branch DT-005 count")
    rewrite(BRANCHES,
            r"'The image archive holds \d+ measured images against",
            f"'The image archive holds {images} measured images against",
            "branch gap count")

    rewrite(ROOT / "STATUS.md",
            r"^\| GR-002 kit image crawl \| closed \|.*$",
            f"| GR-002 kit image crawl | closed | `kit-images.csv` {images} images, "
            f"`kit-palettes.csv` {palettes:,} rows, `kit-crawl-log.csv` {decisions} decisions; "
            "DT-005/DT-098 registered and hashes refreshed |",
            "GR-002 row")
    rewrite(ROOT / "STATUS.md",
            r"^\| GR-012 crawl automation \| closed, fully automated \|.*$",
            f"| GR-012 crawl automation | closed, fully automated | full continuation pass consumed the "
            f"{decisions:,}-title pool: {kept:,} kept, {refused} refused, {skipped} skipped, 0 unseen; "
            "a manifest change refreshes register hashes, meta, branch counts, docs and PLAN figures; "
            "earlier workflow run [`48994591641`](https://github.com/samuraijon/samurairide/actions/runs/48994591641) "
            "green and committed `7ac50afbf98d8c5534661d039caa2e5aa0c09b21` directly to `handbook/main`; "
            "the workflow skips a no-op and retries a rejected push; gate R27 |",
            "GR-012 row")
    rewrite(ROOT / "PLAN-V4.md", r"\*\*\d+\*\* images and \*\*[\d,]+\*\* palette rows",
            f"**{images}** images and **{palettes:,}** palette rows", "GR-002 counts")
    rewrite(ROOT / "PLAN-V4.md",
            r"`DT-098` \([^)]*\)",
            f"`DT-098` ({decisions:,} rows: {kept:,} kept, {refused:,} refused, {skipped:,} skipped, "
            "each with a reason)", "GR-012 decision breakdown")

    print(f"{images} images, {palettes} palette rows, {decisions} decisions")
    print(f"DT-005 sha256 {image_sha}")
    print(f"DT-098 sha256 {log_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
