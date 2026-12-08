#!/usr/bin/env python3
"""Refresh queue — QMS PR-008 (monitoring and source refresh).

Every register row carries a refresh grade. The grade is not a schedule for its
own sake: it is the maximum age at which a published value may still be trusted
against its upstream. When a row passes `next_due`, the chart built on it is
publishing something the source may already have changed.

    R1   31 days   live during a season — results, kit supplier lists, shop prices
    R2   92 days   quarterly — regulations, Commons category inventories, licences
                   whose terms need re-reading
    R3  366 days   annual — reference pages, statutory accounts, birth dates
    R4   none      versioned deposit or owner-authored. Watched for a new version
                   by the monthly discovery sweep, not by a clock.

Overdue blocks the release gate (qms-check rule 13) after OVERDUE_BLOCKS days of
grace, which exists so a missed day does not stop an unrelated fix from shipping.

Usage:
    python3 scripts/refresh_due.py            # the worklist
    python3 scripts/refresh_due.py --write    # the worklist and data/derived/refresh-queue.csv
    python3 scripts/refresh_due.py --check    # gate: exit 1 when a row is overdue
"""

from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

REGISTER = Path("data/register.csv")
QUEUE = Path("data/derived/refresh-queue.csv")

INTERVAL_DAYS = {"R1": 31, "R2": 92, "R3": 366, "R4": None}
OVERDUE_BLOCKS = 14


def load(today: dt.date):
    rows = list(csv.DictReader(REGISTER.open(encoding="utf-8")))
    if not rows:
        raise SystemExit("register is empty")
    for column in ("id", "refresh_grade", "last_verified", "next_due"):
        if column not in rows[0]:
            raise SystemExit(f"register has no {column} column")

    queue = []
    for r in rows:
        grade = (r.get("refresh_grade") or "").strip()
        if grade not in INTERVAL_DAYS:
            raise SystemExit(f"{r['id']}: refresh_grade {grade!r} is not one of R1-R4")

        if grade == "R4":
            queue.append({**r, "interval": "", "due": "", "days_left": "", "state": "event-driven"})
            continue

        last = (r.get("last_verified") or "").strip()
        if not last:
            raise SystemExit(f"{r['id']}: grade {grade} needs a last_verified date")
        last_date = dt.date.fromisoformat(last)

        due_text = (r.get("next_due") or "").strip()
        due = dt.date.fromisoformat(due_text) if due_text else last_date + dt.timedelta(days=INTERVAL_DAYS[grade])
        days_left = (due - today).days

        if days_left < -OVERDUE_BLOCKS:
            state = "overdue"
        elif days_left < 0:
            state = "overdue-grace"
        elif days_left <= 14:
            state = "due-soon"
        else:
            state = "current"

        queue.append({**r, "interval": INTERVAL_DAYS[grade], "due": due.isoformat(), "days_left": days_left, "state": state})
    return queue


def main(argv: list[str]) -> int:
    today = dt.date.today()
    queue = load(today)

    render = [q for q in queue if q["state"] != "event-driven"]
    render.sort(key=lambda q: (q["days_left"] if q["days_left"] != "" else 10**6))
    blocking = [q for q in queue if q["state"] == "overdue"]

    if "--check" in argv:
        if blocking:
            for q in blocking:
                print(f"{q['id']} {q['refresh_grade']} due {q['due']} ({-q['days_left']} days ago): {q['name'][:60]}")
            print(f"{len(blocking)} register row(s) overdue beyond {OVERDUE_BLOCKS} days — refresh or record why not")
            return 1
        soon = len([q for q in queue if q["state"] in ("due-soon", "overdue-grace")])
        print(f"{len(queue)} rows on cadence, 0 overdue, {soon} falling due within 14 days")
        return 0

    width = max(len(q["id"]) for q in queue)
    for q in render:
        print(f"{q['id']:<{width}}  {q['refresh_grade']}  due {q['due']}  {q['days_left']:>5}d  {q['state']:<13}  {q['name'][:52]}")
    event = [q for q in queue if q["state"] == "event-driven"]
    print(f"\n{len(queue)} rows: {len(render)} on a clock, {len(event)} event-driven (R4).")

    if "--write" in argv:
        QUEUE.parent.mkdir(parents=True, exist_ok=True)
        with QUEUE.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\r\n")
            w.writerow(["id", "name", "class", "refresh_grade", "last_verified", "interval_days", "next_due", "days_left", "state", "url"])
            for q in queue:
                w.writerow([q["id"], q["name"], q["class"], q["refresh_grade"], q["last_verified"], q["interval"], q["due"], q["days_left"], q["state"], q["url"]])
        print(f"wrote {QUEUE}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
