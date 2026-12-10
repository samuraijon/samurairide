#!/usr/bin/env python3
"""Fetch monthly English Wikipedia pageviews for three grand-tour pages.

Source: Wikimedia REST pageviews API, per-article, user agents only.
https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{article}/monthly/{start}/{end}

The API is open and returns its data under CC0. Only the three race pages
are fetched; no reader is identified, and no other article is needed.

Output: data/derived/pageviews.csv
"""
from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "derived" / "pageviews.csv"
ARTICLES = [
    ("Tour de France", "Tour_de_France"),
    ("Giro d'Italia", "Giro_d'Italia"),
    ("Vuelta a España", "Vuelta_a_España"),
]
START = "2021010100"
END = "2026113000"
BASE = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
    "en.wikipedia/all-access/user/{article}/monthly/{start}/{end}"
)
UA = "cycling-measured/1.0 (open-data research; one-off fetch)"


def fetch(article: str) -> list[dict]:
    url = BASE.format(article=urllib.parse.quote(article, safe=""), start=START, end=END)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)["items"]


def main() -> None:
    rows = []
    for label, article in ARTICLES:
        items = fetch(article)
        for item in items:
            stamp = item["timestamp"]
            rows.append(
                {
                    "month": f"{stamp[:4]}-{stamp[4:6]}",
                    "article": label,
                    "views": item["views"],
                    "source_url": "https://wikimedia.org/api/rest_v1/",
                    "licence": "CC0 (Wikimedia pageview data)",
                }
            )
        print(f"{label}: {len(items)} months")
        time.sleep(0.5)

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{OUT.name}: {len(rows)} rows, {rows[0]['month']} to {rows[-1]['month']}")


if __name__ == "__main__":
    main()
