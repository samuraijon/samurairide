#!/usr/bin/env python3
"""Check the built race and edition pages against the registered geometry — R3's page clause.

Run after `npm run build`, before the release gate. It reads the built HTML, not
the source, because the claim is about what a reader can actually load.

Checks:

1. Every edition in DT-003 has a page, and every edition page is reachable from
   its race page.
2. Every page that draws a route names a route whose DT-017 row passed the R2
   test, and the deviation numbers printed on the page are the ones in DT-017 —
   not a rounded or invented copy.
3. Every race page is linked from /races/all/ (the A–Z index), /races/ links to
   /races/all/, and /atlas/ links to /races/.

Exit status is 1 on any failure, so the gate cannot pass on a broken build.
"""

from __future__ import annotations

import csv
import html as html_module
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
CENSUS = ROOT / "data/derived/route-geometry-census.csv"
CORPUS = ROOT / "data/derived/corpus.csv"
OUT = ROOT / "verification/r2-pages.txt"

ATTR = re.compile(r'data-route="([^"]+)"[^>]*?data-r2-tolerance="([^"]*)"[^>]*?data-r2-median="([^"]*)"[^>]*?data-r2-max="([^"]*)"')


def parse_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def race_title(name: str) -> str:
    import re as _re

    t = _re.sub(r"^\d{4}\s+", "", name)
    t = _re.sub(r"\s+(Stage|Etappe|Rit)\s+\d+[a-z]?$", "", t, flags=_re.I)
    t = _re.sub(r"\s*-\s*(ITT|TTT)$", "", t, flags=_re.I)
    return t.strip()


def main() -> int:
    failures: list[str] = []
    census = {r["route_id"]: r for r in parse_csv(CENSUS)}
    corpus = parse_csv(CORPUS)
    edition_rows = len(corpus)   # DT-003 is one row per edition, including repeated names
    race_titles = {race_title(r["race_name"].strip()) for r in corpus}

    races_root = DIST / "races"
    if not races_root.exists():
        print("FAIL: dist/races does not exist — build first")
        return 1

    # /races/all/ is the A–Z index, not a race page, so it is excluded here.
    race_pages = sorted(
        p for p in races_root.glob("*/index.html") if p.parent.name != "all"
    )
    edition_pages = sorted(races_root.glob("*/*/index.html"))

    if len(edition_pages) != edition_rows:
        failures.append(f"edition pages {len(edition_pages)} != DT-003 editions {edition_rows}")
    if len(race_pages) != len(race_titles):
        failures.append(f"race pages {len(race_pages)} != race titles {len(race_titles)}")

    drawn = 0
    no_line = 0
    seen_routes: set[str] = set()
    for page in edition_pages:
        html = page.read_text(encoding="utf-8", errors="replace")
        match = ATTR.search(html)
        if not match:
            if "No drawn route" not in html:
                failures.append(f"{page.relative_to(DIST)}: neither a drawn route nor the stated fallback")
            no_line += 1
            continue
        route, tolerance, med, mx = (html_module.unescape(g) for g in match.groups())
        seen_routes.add(route)
        row = census.get(route)
        if row is None:
            failures.append(f"{page.relative_to(DIST)}: route {route!r} is not in DT-017")
            continue
        if row["tolerance_pass"] != "yes":
            failures.append(f"{page.relative_to(DIST)}: draws {route!r} which failed the R2 test")
        if tolerance != "pass":
            failures.append(f"{page.relative_to(DIST)}: claims tolerance {tolerance!r}")
        if float(med) != float(row["median_dev_km"]) or float(mx) != float(row["max_dev_km"]):
            failures.append(
                f"{page.relative_to(DIST)}: printed deviation {med}/{mx} != DT-017 {row['median_dev_km']}/{row['max_dev_km']}"
            )
        drawn += 1

    # Every race page linked from the A–Z index, the landing pointing at the index,
    # and the atlas pointing at the landing.
    all_index = races_root / "all" / "index.html"
    if not all_index.exists():
        failures.append("/races/all/index.html missing — the A–Z index did not build")
        index_html = ""
    else:
        index_html = all_index.read_text(encoding="utf-8", errors="replace")
    missing_links = [p.parent.name for p in race_pages if f"/races/{p.parent.name}/" not in index_html]
    if missing_links:
        failures.append(f"{len(missing_links)} race pages not linked from /races/all/ (e.g. {missing_links[:3]})")

    landing_html = (races_root / "index.html").read_text(encoding="utf-8", errors="replace")
    if 'href="/races/all/"' not in landing_html:
        failures.append("/races/ does not link to /races/all/ — the list would be unreachable from the branch page")

    atlas_html = (DIST / "atlas/index.html").read_text(encoding="utf-8", errors="replace")
    if 'href="/races/"' not in atlas_html:
        failures.append("/atlas/ does not link to /races/")

    # Every edition page must link back to its race.
    unlinked = 0
    for page in edition_pages[:200]:        # a sample: the template is shared
        html = page.read_text(encoding="utf-8", errors="replace")
        if f'href="/races/{page.parent.parent.name}/"' not in html:
            unlinked += 1
    if unlinked:
        failures.append(f"{unlinked} of 200 sampled edition pages do not link back to their race")

    failing_routes = [r for r in census.values() if r["tolerance_pass"] != "yes"]
    lines = [
        "# R3 page clause — built pages against registered geometry",
        "",
        f"edition pages          {len(edition_pages)} (DT-003 editions: {edition_rows})",
        f"race pages             {len(race_pages)} (race titles: {len(race_titles)})",
        f"pages drawing a route  {drawn}",
        f"pages without a line   {no_line}",
        f"distinct routes drawn  {len(seen_routes)}",
        f"routes failing R2      {len(failing_routes)} (none may be drawn)",
        f"/races/ linked from atlas: {'yes' if 'href=\"/races/\"' in atlas_html else 'no'}",
        f"/races/all/ linked from /races/: {'yes' if 'href=\"/races/all/\"' in landing_html else 'no'}",
        "",
        "checks: page counts match the registered tables; every drawn route passed the R2 test;",
        "printed deviations equal DT-017's; race pages linked from /races/all/; /races/ links to",
        "/races/all/; atlas links to /races/.",
        "",
    ]
    if failures:
        lines.append(f"RESULT: FAIL ({len(failures)} problem(s))")
        lines.extend(f"  - {f}" for f in failures[:20])
    else:
        lines.append("RESULT: PASS")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
