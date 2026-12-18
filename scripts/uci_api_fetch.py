#!/usr/bin/env python3
"""Fetch UCI road results 2024-2026 from the official UCI Competition API.

The public front end at https://uci-competition.tech.uci.ch/ reads a JSON API
under /api. This recipe walks the road (ROA) calendar for the 2024, 2025 and
2026 seasons, saves every competition detail and results-availability response,
and then saves the result table of every event that has results.

Raw output (gitignored, data/raw/uci/api/):
  competitions_<season>.json   competition list for the season
  details_<season>.jsonl.gz    one competition detail per line
  availability_<season>.jsonl.gz  one results-availability response per line
  results_<season>.jsonl.gz    one event result table per line
  errors_<season>.jsonl        any request that failed after retries
  summary.json                 counts and timestamps

Run: python3 scripts/uci_api_fetch.py [--seasons 2024,2025,2026] [--limit N]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import json
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "uci" / "api"
BASE = "https://uci-competition.tech.uci.ch/api"
HEADERS = {
    "Accept": "application/json",
    "User-Agent": "samurairide-data/1.0 (research; contact via github.com/samuraijon/samurairide)",
}
WORKERS = 12
RETRIES = 3


def get_json(path: str) -> dict:
    last = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(BASE + path, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except Exception as exc:  # noqa: BLE001 - retry every transport error
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{path}: {last}")


def fetch_list(season: int) -> list[dict]:
    items: list[dict] = []
    offset = 0
    while True:
        page = get_json(
            f"/competitions?seasonYear={season}&disciplineCode=ROA&limit=100&offset={offset}"
        )
        batch = page.get("items", [])
        items.extend(batch)
        offset += len(batch)
        if not batch or offset >= int(page.get("count", 0)):
            break
    return items


def fetch_competition(cid: str) -> tuple[str, dict | None, dict | None, str | None]:
    try:
        detail = get_json(f"/competitions/{cid}")
        availability = get_json(f"/competitions/{cid}/results-availability")
        return cid, detail, availability, None
    except Exception as exc:  # noqa: BLE001
        return cid, None, None, str(exc)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seasons", default="2024,2025,2026")
    ap.add_argument("--limit", type=int, default=0, help="test only: first N competitions per season")
    args = ap.parse_args()
    seasons = [int(s) for s in args.seasons.split(",") if s.strip()]
    OUT.mkdir(parents=True, exist_ok=True)
    summary: dict = {"generated": datetime.now(timezone.utc).isoformat(), "seasons": {}}

    for season in seasons:
        t0 = time.time()
        comps = fetch_list(season)
        if args.limit:
            comps = comps[: args.limit]
        (OUT / f"competitions_{season}.json").write_text(
            json.dumps({"season": season, "count": len(comps), "items": comps}, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"[{season}] competitions: {len(comps)}", flush=True)

        details: dict[str, dict] = {}
        availability: dict[str, dict] = {}
        errors: list[dict] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            for cid, detail, avail, err in ex.map(fetch_competition, [c["id"] for c in comps]):
                if err:
                    errors.append({"competition_id": cid, "error": err})
                    continue
                details[cid] = detail
                availability[cid] = avail
        with gzip.open(OUT / f"details_{season}.jsonl.gz", "wt", encoding="utf-8") as fh:
            for c in comps:
                cid = c["id"]
                if cid in details:
                    fh.write(json.dumps({"competition_id": cid, "response": details[cid]}, ensure_ascii=False) + "\n")
        with gzip.open(OUT / f"availability_{season}.jsonl.gz", "wt", encoding="utf-8") as fh:
            for c in comps:
                cid = c["id"]
                if cid in availability:
                    fh.write(json.dumps({"competition_id": cid, "response": availability[cid]}, ensure_ascii=False) + "\n")
        print(f"[{season}] details/availability: {len(details)} ok, {len(errors)} errors ({time.time()-t0:.1f}s)", flush=True)

        # Build the event list from the detail races and the availability counts.
        events: list[tuple[str, str, str]] = []
        for c in comps:
            cid = c["id"]
            detail = details.get(cid)
            avail = availability.get(cid)
            if not detail or not avail:
                continue
            counts = avail.get("resultCounts", {}) or {}
            for race in detail.get("races", []) or []:
                rid = race.get("id", "")
                for ev in race.get("events", []) or []:
                    eid = ev.get("id", "")
                    if int(counts.get(eid, 0) or 0) > 0:
                        events.append((cid, rid, eid))
        print(f"[{season}] events with results: {len(events)}", flush=True)

        lock = threading.Lock()
        done = 0
        result_errors: list[dict] = []

        def fetch_event(item: tuple[str, str, str]):
            cid, rid, eid = item
            try:
                resp = get_json(f"/competitions/{cid}/events/{eid}/results")
                return cid, rid, eid, resp, None
            except Exception as exc:  # noqa: BLE001
                return cid, rid, eid, None, str(exc)

        with gzip.open(OUT / f"results_{season}.jsonl.gz", "wt", encoding="utf-8") as fh:
            with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
                for cid, rid, eid, resp, err in ex.map(fetch_event, events):
                    if err:
                        result_errors.append({"competition_id": cid, "event_id": eid, "error": err})
                    else:
                        line = json.dumps(
                            {"competition_id": cid, "race_id": rid, "event_id": eid, "response": resp},
                            ensure_ascii=False,
                        )
                        with lock:
                            fh.write(line + "\n")
                    done += 1
                    if done % 500 == 0:
                        print(f"[{season}] results {done}/{len(events)} ({time.time()-t0:.1f}s)", flush=True)
        errors.extend(result_errors)
        if errors:
            with open(OUT / f"errors_{season}.jsonl", "w", encoding="utf-8") as fh:
                for e in errors:
                    fh.write(json.dumps(e, ensure_ascii=False) + "\n")
        summary["seasons"][str(season)] = {
            "competitions": len(comps),
            "details": len(details),
            "events_with_results": len(events),
            "result_errors": len(result_errors),
            "errors": len(errors),
            "seconds": round(time.time() - t0, 1),
        }
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        print(f"[{season}] done in {time.time()-t0:.1f}s, errors {len(errors)}", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
