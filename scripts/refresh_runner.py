#!/usr/bin/env python3
"""Refresh runner - QMS PR-008 / GR-017.

Rule 13 catches a stale source at build time; this is the thing that goes and
looks. It does not silently overwrite the register: a re-fetched file whose bytes
differ from the recorded sha256 is recorded as DRIFT and left for a person, because
a changed page is not automatically the same fact.

Usage
    python3 scripts/refresh_runner.py --plan          # what is due, and how it would be fetched
    python3 scripts/refresh_runner.py --run           # fetch every due HTTP source, pace 1.5 s
    python3 scripts/refresh_runner.py --run --limit 1 # one fetch, for a smoke test
    python3 scripts/refresh_runner.py --run --apply   # also move last_verified/next_due on a match

Every run appends to qms/records/refresh-runs.csv. Nothing is written to the
register unless --apply is passed AND the bytes match the recorded hash: updating
a verification date for a file that changed would be a lie with a timestamp.

Re-derivation (GR-017, second half). Detection is not repair: when a fetched byte
stream differs, every derived table built from that input is stale. `--rederive`
walks the `.meta.json` manifests, finds the tables whose `inputs` contain a
drifted id, re-runs their recipes and records whether the output hash changed.
`--rederive-all` forces the whole chain, which is what the monthly job runs and
what a local smoke test uses. A changed output is recorded as `changed`, never
written back into the register: a new hash is a reviewed decision.

Strategies
    http    re-fetch the URL, hash the body, compare with the register row's sha256
    manual  a human re-runs the ingestion script (a 727 MB deposit, an API batch,
            a Commons category walk); listed in --plan so it cannot be forgotten
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "data/register.csv"
RUNS = ROOT / "qms/records/refresh-runs.csv"
PACE_SECONDS = 1.5
UA = "samurai-ride-refresh/1.0 (QMS PR-008; +https://github.com/samuraijon/samurairide)"

# Only sources whose *bytes* are the artefact can be compared by hash. A Wikipedia
# page is fetched to detect drift, not to prove the old bytes were wrong.
HTTP_SOURCES = {
    "SRC-001": "Wikipedia list of Tour winners - the page behind DS-001",
    "SRC-003": "Wikipedia 2025 Tour de France - the as-ran distance source",
    "SRC-004": "Wikipedia 2026 Tour de France - the as-ran distance source",
}

MANUAL_NOTES = {
    "SRC-002": "Wikidata API batch; re-run scripts/build_tour_data.py",
    "SRC-005": "Companies House filing; read in the browser",
    "SRC-006": "NBB consultation; read in the browser",
    "SRC-007": "UCI regulation PDF; re-download and re-read the cited articles",
    "SRC-008": "Wikimedia Commons categories; paced crawl, GR-012",
    "SRC-009": "owner-authored artefact; ask the owner",
    "SRC-010": "owner-authored artefact; ask the owner",
    "SRC-011": "journal article; check for correction or retraction",
    "SRC-012": "727 MB deposit; re-fetch by doi and re-run scripts/uci_placements.py",
}


def load_register() -> list[dict]:
    with open(REGISTER, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def due_rows(today: dt.date) -> list[dict]:
    INTERVALS = {"R1": 31, "R2": 92, "R3": 366}
    out = []
    for row in load_register():
        grade = (row.get("refresh_grade") or "").strip()
        if grade == "R4" or row.get("kind") == "derived":
            continue
        last = (row.get("last_verified") or "").strip()
        if not last:
            continue
        due = (row.get("next_due") or "").strip()
        due_date = dt.date.fromisoformat(due) if due else (
            dt.date.fromisoformat(last) + dt.timedelta(days=INTERVALS[grade])
        )
        if due_date <= today:
            out.append({**row, "due": due_date.isoformat()})
    return out


def strategy(source_id: str) -> tuple[str, str]:
    if source_id in HTTP_SOURCES:
        return "http", HTTP_SOURCES[source_id]
    return "manual", MANUAL_NOTES.get(source_id, "no fetch route registered")


def fetch(url: str) -> tuple[int, int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as res:
        body = res.read()
        return res.status, len(body), hashlib.sha256(body).hexdigest()


def append_run(rows: list[dict]) -> None:
    new = not RUNS.exists()
    RUNS.parent.mkdir(parents=True, exist_ok=True)
    with open(RUNS, "a", encoding="utf-8", newline="") as fh:
        fields = ["run_at", "id", "url", "strategy", "http_status", "bytes", "sha256", "register_sha256", "result", "note"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        if new:
            writer.writeheader()
        writer.writerows(rows)


def parents_of(meta: dict) -> set[str]:
    """Input ids, accepting both the dict form and the older string form."""
    out: set[str] = set()
    for item in meta.get("inputs", []):
        out.add(item.get("id", "") if isinstance(item, dict) else str(item))
    return {p for p in out if p}


def derived_manifests() -> list[dict]:
    """Every registered derived table, ordered so a table runs after its parents."""
    metas = []
    for path in sorted((ROOT / "data/derived").glob("*.meta.json")):
        try:
            meta = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if {"id", "recipe", "inputs"} <= meta.keys():
            metas.append(meta)
    metas.sort(key=lambda m: m["id"])
    ordered: list[dict] = []
    pending = list(metas)
    while pending:
        progressed = False
        for meta in list(pending):
            parents = parents_of(meta)
            if parents <= {m["id"] for m in ordered}:
                ordered.append(meta)
                pending.remove(meta)
                progressed = True
        if not progressed:          # a cycle: keep the rest in id order rather than looping
            ordered.extend(pending)
            break
    return ordered


def rederive(metas: list[dict], affected: set[str] | None) -> list[dict]:
    """Re-run the recipes whose inputs were affected; record whether the bytes moved."""
    runs: list[dict] = []
    for meta in metas:
        parents = parents_of(meta)
        if affected is not None and not (parents & affected):
            continue
        started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        try:
            proc = subprocess.run(
                [sys.executable, str(ROOT / meta["recipe"])],
                cwd=ROOT, capture_output=True, text=True, timeout=900,
            )
            out_path = ROOT / meta["path"]
            digest = hashlib.sha256(out_path.read_bytes()).hexdigest() if out_path.exists() else ""
            same = digest == meta.get("output_sha256")
            result = "unchanged" if same and proc.returncode == 0 else ("changed" if proc.returncode == 0 else "error")
            note = f"exit {proc.returncode}; output {'' if same else 'differs from'} the registered hash"
            print(f"  {meta['id']}: {result} ({meta['recipe']})")
        except Exception as exc:
            digest, result, note = "", "error", str(exc)[:180]
            print(f"  {meta['id']}: error {exc}")
        runs.append({
            "run_at": started, "id": meta["id"], "url": meta["recipe"], "strategy": "rederive",
            "http_status": "", "bytes": "", "sha256": digest,
            "register_sha256": meta.get("output_sha256", ""), "result": result, "note": note,
        })
    return runs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--all", action="store_true", help="treat every non-R4 row as due (audit/smoke test)")
    ap.add_argument("--rederive", action="store_true", help="re-run recipes of tables built from a drifted input")
    ap.add_argument("--rederive-all", action="store_true", help="re-run every registered derived-table recipe")
    args = ap.parse_args()

    today = dt.date.today()
    due = due_rows(today)
    if args.all:
        due = [{**r, "due": r.get("next_due") or r.get("last_verified", "")}
               for r in load_register()
               if (r.get("refresh_grade") or "") != "R4" and r.get("kind") != "derived"]

    # A source row often carries no hash of its own: the bytes belong to the
    # retrieval it produced. Compare against that row rather than calling it unhashed.
    by_id = {r["id"]: r for r in load_register()}
    HASH_FALLBACK = {"SRC-001": "DS-001"}

    def expected_hash(row: dict) -> str:
        own = (row.get("sha256") or "").strip()
        if own:
            return own
        return (by_id.get(HASH_FALLBACK.get(row["id"], ""), {}).get("sha256") or "").strip()

    if args.plan or not (args.run or args.rederive_all):
        print(f"refresh runner - {today.isoformat()} - {len(due)} row(s) due\n")
        for row in due:
            kind, note = strategy(row["id"])
            print(f"  {row['id']:8s} {row['refresh_grade']}  due {row['due']}  {kind:6s} {note}")
        if not due:
            print("  nothing due")
        metas = derived_manifests()
        print(f"\nderived tables: {len(metas)} registered")
        for meta in metas:
            print(f"  {meta['id']:8s} <- {', '.join(sorted(parents_of(meta))):24s} {meta['recipe']}")
        return 0

    runs = []
    fetched = 0
    drift = 0
    for row in due:
        kind, note = strategy(row["id"])
        if kind != "http":
            runs.append({
                "run_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "id": row["id"], "url": row["url"], "strategy": kind, "http_status": "",
                "bytes": "", "sha256": "", "register_sha256": row.get("sha256", ""),
                "result": "manual", "note": note,
            })
            continue
        if args.limit and fetched >= args.limit:
            continue
        try:
            status, size, digest = fetch(row["url"])
            want = expected_hash(row)
            match = bool(want) and digest == want
            result = "match" if match else ("drift" if want else "unhashed")
            if result == "drift":
                drift += 1
            runs.append({
                "run_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "id": row["id"], "url": row["url"], "strategy": kind, "http_status": status,
                "bytes": size, "sha256": digest, "register_sha256": want,
                "result": result, "note": note,
            })
            fetched += 1
            print(f"  {row['id']}: HTTP {status}, {size} bytes, {result}")
        except Exception as exc:  # network failure is a recorded result, not a crash
            runs.append({
                "run_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "id": row["id"], "url": row["url"], "strategy": kind, "http_status": "",
                "bytes": "", "sha256": "", "register_sha256": row.get("sha256", ""),
                "result": "error", "note": str(exc)[:180],
            })
            print(f"  {row['id']}: error {exc}")
        time.sleep(PACE_SECONDS)

    metas = derived_manifests()
    if args.rederive_all:
        runs.extend(rederive(metas, affected=None))
    elif args.rederive:
        affected = {r["id"] for r in runs if r["result"] in {"drift", "unhashed", "error"}}
        if affected:
            print(f"\nre-deriving tables built from {', '.join(sorted(affected))}")
            runs.extend(rederive(metas, affected=affected))
        else:
            print("\nno drift: nothing to re-derive")

    append_run(runs)
    print(f"\n{len(runs)} row(s) recorded in {RUNS.relative_to(ROOT)}; {fetched} fetched, {drift} drifted")
    if any(r["result"] == "changed" for r in runs):
        print("CHANGED: a derived table no longer matches its registered hash. Re-read the source, then approve a new hash.")
    if drift:
        print("DRIFT: a hash changed. Re-derive the affected tables and let a person approve the new hash.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
