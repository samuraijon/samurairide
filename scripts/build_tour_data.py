#!/usr/bin/env python3
"""Build the Tour de France winners table used by the first release.

Source: Wikipedia, "List of Tour de France general classification winners"
(text CC BY-SA 4.0). Birth dates: Wikidata P569.

Speed is computed, not copied: distance (km) / finishing time (h).
Editions decided on points (1905-1911) have no finishing time and are excluded.
"""

import csv
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/tour-winners.html"
OUT = ROOT / "data/derived/tour-winners.csv"
UA = "samurai-ride/0.1 (open data build; contact: site)"

# As-ran distance overrides.
#
# The summary table reports the *planned* route for some editions while the
# finishing time is as-ran. A speed built from a planned denominator and a
# raced clock is incoherent, and the gap is large enough to reorder the record.
# The source of truth is the edition's own article, which records mid-race
# route modifications.
DISTANCE_AS_RAN = {
    2025: (
        3301.9,
        "https://en.wikipedia.org/wiki/2025_Tour_de_France",
        "stage 19 route modified the day before the stage",
    ),
    2026: (
        3245.0,
        "https://en.wikipedia.org/wiki/2026_Tour_de_France",
        "planned 3320.7 km; stage 9 shortened 30.9 km (heatwave), stage 21 shortened 43.8 km (wildfires)",
    ),
}
DISTANCE_FALLBACK = (
    "https://en.wikipedia.org/wiki/List_of_Tour_de_France_general_classification_winners"
)


def strip_tags(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def parse_distance(text: str) -> float | None:
    match = re.search(r"([\d,]+(?:\.\d+)?)\s*km", text)
    if not match:
        return None
    return float(match.group(1).replace(",", ""))


def parse_time(text: str) -> int | None:
    # 94h 33′ 14″  /  82h 56′ 36″
    match = re.search(r"(\d+)\s*h\s*(\d+)\s*[′']\s*(\d+)\s*[″\"]", text)
    if not match:
        return None
    hours, minutes, seconds = (int(part) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def api_json(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start : start + size]


def main():
    page = RAW.read_text(encoding="utf-8")
    table = re.findall(r"<table.*?</table>", page, re.S)[2]
    rows = re.findall(r"<tr.*?</tr>", table, re.S)

    editions = []
    for row in rows:
        cells = re.findall(r"<t[dh].*?</t[dh]>", row, re.S)
        if len(cells) != 8:
            continue
        year_text = strip_tags(cells[0])
        if not re.fullmatch(r"\d{4}", year_text):
            continue
        year = int(year_text)
        rider_cell = cells[2]
        rider_match = re.search(r'title="([^"]+)"', rider_cell)
        rider = html.unescape(rider_match.group(1)) if rider_match else strip_tags(rider_cell)
        title = rider
        distance = parse_distance(strip_tags(cells[4]))
        seconds = parse_time(strip_tags(cells[5]))
        editions.append(
            {
                "year": year,
                "rider": rider,
                "wiki_title": title,
                "country": strip_tags(cells[1]),
                "team": strip_tags(cells[3]),
                "distance_km": distance,
                "time_s": seconds,
            }
        )

    usable = [e for e in editions if e["distance_km"] and e["time_s"]]
    print(f"editions parsed: {len(editions)}; with distance + time: {len(usable)}")
    missing = [e["year"] for e in editions if not (e["distance_km"] and e["time_s"])]
    print("excluded (points/ no time):", missing)

    # Distance basis: keep the denominator consistent with the clock.
    for edition in usable:
        override = DISTANCE_AS_RAN.get(edition["year"])
        if override:
            edition["distance_km"], edition["distance_source"], edition["distance_note"] = override
            edition["distance_basis"] = "as_ran"
        else:
            edition["distance_source"] = DISTANCE_FALLBACK
            edition["distance_note"] = ""
            edition["distance_basis"] = "as_reported"

    # Wikidata QIDs for each rider page.
    titles = sorted({e["wiki_title"] for e in usable})
    qids = {}
    for batch in chunks(titles, 45):
        url = (
            "https://en.wikipedia.org/w/api.php?action=query&format=json&prop=pageprops"
            "&ppprop=wikibase_item&redirects=1&titles="
            + urllib.parse.quote("|".join(batch))
        )
        payload = api_json(url)
        for page_info in payload.get("query", {}).get("pages", {}).values():
            qid = page_info.get("pageprops", {}).get("wikibase_item")
            if qid:
                qids[page_info["title"]] = qid
        time.sleep(0.4)

    # Birth dates (P569) from Wikidata.
    births = {}
    for batch in chunks(sorted(set(qids.values())), 45):
        url = (
            "https://www.wikidata.org/w/api.php?action=wbgetentities&format=json"
            "&props=claims&ids=" + "|".join(batch)
        )
        payload = api_json(url)
        for qid, entity in payload.get("entities", {}).items():
            claims = entity.get("claims", {}).get("P569", [])
            if not claims:
                continue
            value = claims[0].get("mainsnak", {}).get("datavalue", {}).get("value", {})
            stamp = value.get("time")
            if stamp:
                births[qid] = stamp.lstrip("+")[:10]
        time.sleep(0.4)

    for edition in usable:
        qid = qids.get(edition["wiki_title"])
        birth = births.get(qid) if qid else None
        edition["birth_date"] = birth or ""
        if birth:
            year, month, day = (int(part) for part in birth.split("-"))
            # The Tour finishes in July; age is taken at 1 July of the race year.
            age = edition["year"] - year - (1 if (month, day) > (7, 1) else 0)
            edition["age"] = age
        else:
            edition["age"] = ""
        edition["speed_kmh"] = round(edition["distance_km"] / (edition["time_s"] / 3600), 2)

    usable.sort(key=lambda e: e["year"])
    fields = [
        "year",
        "rider",
        "country",
        "team",
        "distance_km",
        "time_s",
        "speed_kmh",
        "birth_date",
        "age",
        "distance_basis",
        "distance_source",
        "distance_note",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for edition in usable:
            writer.writerow({key: edition.get(key, "") for key in fields})

    json_out = OUT.with_suffix(".json")
    json_out.write_text(
        json.dumps(
            [{key: edition.get(key, "") for key in fields} for edition in usable],
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    missing_age = [e["year"] for e in usable if not e["age"]]
    print(f"wrote {len(usable)} rows to {OUT}")
    print("missing birth dates:", missing_age)
    print("year range:", usable[0]["year"], "-", usable[-1]["year"])
    print("speed range:", min(e["speed_kmh"] for e in usable), "-", max(e["speed_kmh"] for e in usable))


if __name__ == "__main__":
    main()
