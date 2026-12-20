#!/usr/bin/env python3
"""Paced parallel crawl for the kit image archive (GR-002/GR-012).

The serial crawler waits up to 25 s on each rate-limited original. This recipe
separates the two jobs: it asks the API for metadata in batches of 50 (with a
25-title fallback and a same-day cache), then downloads permitted standard-size
Wikimedia renders with up to six paced workers (repair uses one worker) and a
429-aware retry. Every candidate still gets a decision row, and an image is
measured only after its Commons licence passes the free-licence gate. Direct
originals are never requested: when no standard render URL can be built the
candidate is skipped with a reason.

The decision log has one row per candidate. Re-running with --retry-skipped or
--retry-refused revisits those candidates instead of treating them as settled;
repeated failures update the existing row rather than appending duplicates.
--repair-missing re-downloads held images whose gitignored raw file is absent
and checks the bytes against the local_path hash stem before writing. Candidate
discovery pages each Commons search query to the end of its continuation chain
(no fixed offset ceiling). When a run changes a manifest, it runs
scripts/kit_manifest_records.py and scripts/project_figures.py itself so the
meta, register, docs, branch counts and PLAN figures stay consistent.

Run: python3 scripts/kit_fast_crawl.py --limit 120
Exhaust the collected pool: python3 scripts/kit_fast_crawl.py --all
Exhaust a recent cached pool (today or yesterday): python3 scripts/kit_fast_crawl.py --all --from-cache
Inspect the full continuation pool: python3 scripts/kit_fast_crawl.py --collect-only
Repair and retry: python3 scripts/kit_fast_crawl.py --repair-missing --retry-skipped --limit 0
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
API = "https://commons.wikimedia.org/w/api.php"
UA = "SamuraiRide/1.0 (cycling research; contact via project repo)"
FREE = ("cc0", "public domain", "pd", "cc by", "cc-by", "attribution", "no restrictions",
        "no known copyright restrictions", "gfdl", "ogl", "free art license", "free art licence")
RAW = Path("data/raw/kit-images")
IMG_CSV = Path("data/derived/kit-images.csv")
PAL_CSV = Path("data/derived/kit-palettes.csv")
LOG_CSV = Path("data/derived/kit-crawl-log.csv")
IMG_HEADER = ["local_path", "commons_title", "sha1", "width", "height", "mime", "bytes",
              "saved", "licence", "artist", "description", "retrieved"]
PAL_HEADER = ["local_path", "rank", "hex", "share", "sat", "light"]
LOG_HEADER = ["commons_title", "decision", "reason", "licence", "sha1", "local_path", "retrieved"]
RETRY = [2, 3, 5, 8, 12, 20, 30, 45, 60]
API_RETRY = [1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 6, 8, 10]
RETRYABLE_API_CODES = {
    "cirrussearch-too-busy-error", "ratelimited", "maxlag", "readonly",
    "internal_api_error_DBQueryError", "internal_api_error_DBConnectionError",
}
SEARCH_PAUSE = 0.2
META_PAUSE = 0.2
API_MIN_INTERVAL = 1.5
_next_api_at = 0.0
FETCH_SPACING = 0.15
_FETCH_LOCK = threading.Lock()
next_fetch_at = 0.0
POOL_CACHE = Path(".cache/kit-candidate-pool.json")
META_CACHE = Path(".cache/kit-metadata.json")
# Wikimedia production serves standard thumbnail steps only; direct original or
# non-standard thumbnail requests now return HTTP 429.
STEPS = (20, 40, 60, 120, 250, 330, 500, 960)


def strip(h: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()


def cache_date_ok(value: str) -> bool:
    try:
        return 0 <= (date.today() - date.fromisoformat(value or "")).days <= 1
    except ValueError:
        return False


def api(params: dict) -> dict:
    global API_MIN_INTERVAL, _next_api_at
    params = dict(params)
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    last_error = "unknown error"
    for attempt in range(len(API_RETRY)):
        delay = _next_api_at - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        _next_api_at = time.monotonic() + API_MIN_INTERVAL
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=45) as r:
                d = json.loads(r.read())
            if isinstance(d, dict) and d.get("error"):
                err = d["error"]
                code = str(err.get("code", ""))
                last_error = f"{code}: {err.get('info', '')}"
                if code in RETRYABLE_API_CODES:
                    print(f"api retry {code} (attempt {attempt + 1})", flush=True)
                    time.sleep(API_RETRY[attempt])
                    continue
                raise RuntimeError(f"Commons API error: {last_error}")
            API_MIN_INTERVAL = max(1.5, API_MIN_INTERVAL * 0.9)
            return d
        except urllib.error.HTTPError as e:
            last_error = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504):
                API_MIN_INTERVAL = min(API_MIN_INTERVAL * 1.5, 20.0)
                ra = e.headers.get("Retry-After")
                wait = float(ra) if ra and ra.isdigit() else API_RETRY[attempt]
                wait = min(max(wait, API_RETRY[attempt]), 120)
                print(f"api HTTP {e.code} (attempt {attempt + 1}, wait {wait:g}s, "
                      f"interval {API_MIN_INTERVAL:g}s)", flush=True)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last_error = f"{type(e).__name__}: {e}"
            print(f"api error {last_error[:100]} (attempt {attempt + 1})", flush=True)
            time.sleep(API_RETRY[attempt])
    raise RuntimeError(f"Commons API failed after {len(API_RETRY)} attempts: {last_error}")


def fetch(url: str) -> bytes | None:
    global next_fetch_at
    for attempt in range(15):
        with _FETCH_LOCK:
            delay = next_fetch_at - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            next_fetch_at = time.monotonic() + FETCH_SPACING
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=35) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                ra = e.headers.get("Retry-After")
                wait = float(ra) if ra and ra.replace(".", "", 1).isdigit() else 1.0
                time.sleep(min(max(wait, 0.5), 10.0))
                continue
            if e.code in (500, 502, 503, 504):
                time.sleep(RETRY[min(attempt, len(RETRY) - 1)])
                continue
            return None
        except Exception:
            time.sleep(RETRY[min(attempt, len(RETRY) - 1)])
    return None


def free(lic: str) -> bool:
    l = (lic or "").lower().strip()
    if not l or "fair use" in l or "non-free" in l:
        return False
    # CC BY-NC and CC BY-ND are not free for this archive; reject them before
    # any permissive substring (such as "cc by" or "attribution") can match.
    if ("-nc" in l or "-nd" in l or
            re.search(r"(?:^|[^a-z])(nc|nd|noncommercial|non-commercial|no derivative|no derivatives)(?:$|[^a-z])", l)):
        return False
    return any(k in l for k in FREE) or bool(re.search(r"\bfal\b", l))


def palette(img: Image.Image, n: int = 8, size: int = 360) -> list[dict]:
    im = img.convert("RGB")
    im.thumbnail((size, size))
    q = im.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    counts = sorted(q.getcolors() or [], reverse=True)
    total = sum(c for c, _ in counts) or 1
    out = []
    for cnt, idx in counts:
        r, g, b = pal[idx * 3: idx * 3 + 3]
        mx, mn = max(r, g, b) / 255, min(r, g, b) / 255
        lig = (mx + mn) / 2
        sat = 0 if mx == mn else (mx - mn) / (2 - mx - mn if lig > 0.5 else mx + mn)
        out.append({"hex": f"#{r:02x}{g:02x}{b:02x}", "share": round(cnt / total, 4),
                    "sat": round(sat, 3), "light": round(lig, 3)})
    return out


def read_rows(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def add_titles(titles: list[str], seen: set[str], items: list[dict]) -> int:
    added = 0
    for m in items:
        title = m.get("title", "")
        if title and title not in seen:
            seen.add(title)
            titles.append(title)
            added += 1
    return added


def collect() -> list[str]:
    cats = ["Category:Cycling jerseys", "Category:Cycling team jerseys", "Category:Cycling clothing"]
    searches = ["cycling jersey", "maillot cycling team", "cycling kit", "jersey cycling",
                "cycling shirt", "cycling jersey team", "vintage cycling jersey", "bike jersey"]
    titles, seen = [], set()
    stats: dict[str, dict] = {"categories": {}, "searches": {}}
    for cat in cats:
        cont = {}
        pages = total = 0
        while True:
            params = {"action": "query", "list": "categorymembers", "cmtitle": cat,
                      "cmlimit": "500", "cmtype": "file"}
            params.update(cont)
            d = api(params)
            pages += 1
            found = d.get("query", {}).get("categorymembers", [])
            total += len(found)
            add_titles(titles, seen, found)
            cont = d.get("continue") or {}
            if not cont:
                break
            time.sleep(SEARCH_PAUSE)
        stats["categories"][cat] = {"pages": pages, "returned": total, "pool": len(titles)}
        print(f"collect category {cat!r}: {pages} page(s), {total} hits, pool {len(titles)}", flush=True)
    for q in searches:
        base = {"action": "query", "list": "search",
                "srsearch": q + " filetype:bitmap|drawing", "srnamespace": "6", "srlimit": "500",
                "srprop": "size", "srinfo": "totalhits"}
        cont = {}
        pages = hits = 0
        total = None
        while True:
            params = dict(base)
            params.update(cont)
            d = api(params)
            pages += 1
            qd = d.get("query", {})
            total = qd.get("searchinfo", {}).get("totalhits", total)
            found = qd.get("search", [])
            hits += len(found)
            add_titles(titles, seen, found)
            new_cont = d.get("continue") or {}
            if not new_cont:
                break
            if new_cont == cont:
                raise RuntimeError(f"search continuation stalled for {q!r}")
            cont = new_cont
            time.sleep(SEARCH_PAUSE)
        stats["searches"][q] = {"totalhits": total, "pages": pages, "returned": hits, "pool": len(titles)}
        print(f"collect search {q!r}: totalhits {total}, pages {pages}, returned {hits}, pool {len(titles)}",
              flush=True)
        time.sleep(SEARCH_PAUSE)
    POOL_CACHE.parent.mkdir(parents=True, exist_ok=True)
    POOL_CACHE.write_text(json.dumps({"retrieved": time.strftime("%Y-%m-%d"), "count": len(titles),
                                      "sources": stats, "titles": titles}, indent=1, ensure_ascii=False) + "\n",
                          encoding="utf-8")
    print(f"collect: {len(titles)} unique candidates after full continuation; cache {POOL_CACHE}", flush=True)
    return titles


def metadata(titles: list[str]) -> dict[str, dict]:
    meta: dict[str, dict] = {}
    aliases: dict[str, str] = {}
    today = time.strftime("%Y-%m-%d")

    def save_cache() -> None:
        META_CACHE.parent.mkdir(parents=True, exist_ok=True)
        META_CACHE.write_text(json.dumps({"retrieved": today, "pages": meta, "aliases": aliases},
                                         ensure_ascii=False),
                              encoding="utf-8")

    if META_CACHE.exists():
        try:
            cached = json.loads(META_CACHE.read_text(encoding="utf-8"))
            if cache_date_ok(cached.get("retrieved", "")):
                meta.update(cached.get("pages", {}))
                aliases.update(cached.get("aliases", {}))
                print(f"metadata: {len(meta)} cached pages loaded", flush=True)
        except (json.JSONDecodeError, OSError):
            pass

    def absorb(d: dict) -> None:
        q = d.get("query", {})
        for n in q.get("normalized", []) or []:
            aliases[n.get("from", "")] = n.get("to", "")
        for n in q.get("redirects", []) or []:
            aliases[n.get("from", "")] = n.get("to", "")
        for page in (q.get("pages", {}) or {}).values():
            meta[page.get("title", "")] = page

    def resolved(title: str) -> bool:
        return bool(meta.get(title) or meta.get(aliases.get(title, "")))

    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        if all(resolved(t) for t in batch):
            continue
        try:
            d = api({"action": "query", "prop": "imageinfo", "titles": "|".join(batch),
                     "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
            absorb(d)
            time.sleep(META_PAUSE)
            if not d.get("query", {}).get("pages"):
                for title in batch:
                    if resolved(title):
                        continue
                    d1 = api({"action": "query", "prop": "imageinfo", "titles": title,
                              "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
                    absorb(d1)
                    time.sleep(META_PAUSE)
        except RuntimeError as e:
            if len(batch) <= 25 or "toomanyvalues" not in str(e).lower():
                raise
            for j in range(0, len(batch), 25):
                d1 = api({"action": "query", "prop": "imageinfo", "titles": "|".join(batch[j:j + 25]),
                          "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
                absorb(d1)
                time.sleep(META_PAUSE)
        if (i // 50 + 1) % 10 == 0:
            save_cache()
            print(f"metadata: {min(i + 50, len(titles))}/{len(titles)} titles ({len(meta)} pages)", flush=True)
    save_cache()
    out = {}
    for title in titles:
        page = meta.get(title) or meta.get(aliases.get(title, ""))
        if page:
            out[title] = page
    missing = [t for t in titles if t not in out]
    if missing:
        # Retry absent titles individually before recording a gap.
        for title in missing:
            d1 = api({"action": "query", "prop": "imageinfo", "titles": title,
                      "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
            absorb(d1)
            time.sleep(META_PAUSE)
        for title in missing:
            page = meta.get(title) or meta.get(aliases.get(title, ""))
            if page:
                out[title] = page
    return out


def standard_step(width: int) -> int:
    return min(STEPS, key=lambda s: (abs(s - width), s)) if width > 0 else 960


def download_url(ii: dict) -> tuple[str, str]:
    """Return (url, saved label) using only Wikimedia standard sizes."""
    url = ii.get("thumburl") or ""
    if "thumb.wikimedia.org" in url:
        return url, "render900"
    orig = (ii.get("url") or "").split("?")[0]
    if not orig:
        return "", "no-standard-url"
    step = standard_step(int(ii.get("width") or 0))
    parsed = urllib.parse.urlparse(orig)
    if "wikimedia.org" not in (parsed.hostname or ""):
        return "", "no-standard-url"
    parts = parsed.path.split("/")
    try:
        cidx = parts.index("commons")
        base = parts[:cidx + 1]
        hash1, hash2, fname = parts[cidx + 1], parts[cidx + 2], parts[cidx + 3]
    except (ValueError, IndexError):
        return "", "no-standard-url"
    name = f"{step}px-{fname}"
    if (ii.get("mime") or "").startswith("image/svg"):
        name += ".png"
    thumb = "/".join(base + ["thumb", hash1, hash2, fname, name])
    return "https://thumb.wikimedia.org" + thumb, f"thumb{step}"


def download(job: tuple[str, dict, str, str, dict, str]):
    title, ii, lic, url, em, saved = job
    return job, fetch(url)


def image_path_for(blob: bytes, mime: str, title: str) -> Path:
    ext = ((mime or "").split("/")[-1] or "jpg").replace("jpeg", "jpg")
    if (mime or "").startswith("image/svg"):
        ext = "png"
    return RAW / f"{hashlib.sha1(blob).hexdigest()[:16]}.{ext}"


def write_rows(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    tmp.replace(path)


def manifest_digest() -> str:
    h = hashlib.sha256()
    for p in (IMG_CSV, PAL_CSV, LOG_CSV):
        h.update(p.read_bytes() if p.exists() else b"")
    return h.hexdigest()


def refresh_records() -> None:
    print("refresh: scripts/kit_manifest_records.py", flush=True)
    subprocess.run([sys.executable, "scripts/kit_manifest_records.py"], check=True)
    print("refresh: scripts/project_figures.py", flush=True)
    subprocess.run([sys.executable, "scripts/project_figures.py"], check=True)

def repair_missing() -> tuple[int, int]:
    rows = read_rows(IMG_CSV)
    missing = [r for r in rows if r.get("local_path") and not Path(r["local_path"]).exists()]
    print(f"repair: {len(rows)} held rows; {len(missing)} raw files missing", flush=True)
    if not missing:
        return 0, 0
    RAW.mkdir(parents=True, exist_ok=True)
    meta = metadata([r["commons_title"] for r in missing])
    today = time.strftime("%Y-%m-%d")

    def job(r: dict):
        page = meta.get(r["commons_title"])
        ii = (page.get("imageinfo") or [{}])[0] if page else {}
        if not ii:
            return r, 0, "no imageinfo", None
        url, saved = download_url(ii)
        if not url:
            return r, 0, "no image url", None
        blob = fetch(url)
        if not blob:
            return r, 0, "download failed", None
        try:
            im = Image.open(io.BytesIO(blob))
            im.load()
        except Exception:
            return r, 0, "not an image", None
        expected = Path(r["local_path"]).stem
        got = hashlib.sha1(blob).hexdigest()[:16]
        if got == expected:
            Path(r["local_path"]).parent.mkdir(parents=True, exist_ok=True)
            Path(r["local_path"]).write_bytes(blob)
            return r, len(blob), "", None
        new_path = image_path_for(blob, ii.get("mime", ""), r["commons_title"])
        new_path.parent.mkdir(parents=True, exist_ok=True)
        new_path.write_bytes(blob)
        updated = dict(r)
        updated.update({
            "local_path": str(new_path), "width": str(im.width), "height": str(im.height),
            "bytes": str(len(blob)), "saved": saved, "retrieved": today,
        })
        return r, len(blob), "", (updated, im)

    ok, total, failures, changed = 0, 0, [], []
    with ThreadPoolExecutor(max_workers=1) as pool:
        futures = [pool.submit(job, r) for r in missing]
        for fut in as_completed(futures):
            r, size, err, replacement = fut.result()
            if err:
                failures.append((r["commons_title"], err))
                print(f"repair FAILED {r['commons_title']}: {err}", flush=True)
            else:
                ok += 1
                total += size
                if replacement:
                    changed.append((r, replacement[0], replacement[1]))
                if ok % 25 == 0 or ok == len(missing):
                    print(f"repair {ok}/{len(missing)} files, {total} bytes", flush=True)
    if changed:
        by_title = {old["commons_title"]: (old, new, im) for old, new, im in changed}
        new_rows = [by_title[r["commons_title"]][1] if r["commons_title"] in by_title else r for r in rows]
        write_rows(IMG_CSV, IMG_HEADER, new_rows)
        old_paths = {old["local_path"] for old, _, _ in changed}
        palettes = [p for p in read_rows(PAL_CSV) if p.get("local_path") not in old_paths]
        for old, new, im in changed:
            for rank, c in enumerate(palette(im), 1):
                palettes.append({"local_path": new["local_path"], "rank": str(rank), "hex": c["hex"],
                                 "share": str(c["share"]), "sat": str(c["sat"]), "light": str(c["light"])})
        write_rows(PAL_CSV, PAL_HEADER, palettes)
        logs = read_rows(LOG_CSV)
        log_by_title = {}
        for entry in logs:
            title = (entry.get("commons_title") or "").strip()
            if title:
                log_by_title[title] = entry
        for old, new, _ in changed:
            entry = log_by_title.get(old["commons_title"])
            if entry:
                entry["local_path"] = new["local_path"]
                entry["reason"] = new["saved"]
                entry["retrieved"] = today
        write_rows(LOG_CSV, LOG_HEADER, list(log_by_title.values()))
        print(f"repair: {len(changed)} rows re-rendered at permitted standard sizes", flush=True)
        for old, new, im in changed:
            print(f"  {old['commons_title']}: {old['saved']} -> {new['saved']} ({im.width}x{im.height}) {new['local_path']}",
                  flush=True)
    print(f"repair done: {ok} recovered, {len(failures)} failed", flush=True)
    for title, err in failures:
        print(f"  still missing: {title}: {err}", flush=True)
    return ok, len(failures)


def main() -> int:
    limit = 120
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    repair = "--repair-missing" in sys.argv
    retry_skipped = "--retry-skipped" in sys.argv
    retry_refused = "--retry-refused" in sys.argv
    all_candidates = "--all" in sys.argv
    collect_only = "--collect-only" in sys.argv
    from_cache = "--from-cache" in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)
    start_digest = manifest_digest()

    def finish(code: int) -> int:
        if manifest_digest() != start_digest:
            refresh_records()
        return code

    img_rows = read_rows(IMG_CSV)
    held = {(r.get("commons_title") or "").strip() for r in img_rows}
    held_paths = {(r.get("local_path") or "").strip(): (r.get("commons_title") or "").strip()
                  for r in img_rows if r.get("local_path")}
    log_rows = read_rows(LOG_CSV)
    log: dict[str, dict] = {}
    for r in log_rows:
        title = (r.get("commons_title") or "").strip()
        if not title:
            continue
        if title in log and log[title].get("decision") == "kept" and r.get("decision") != "kept":
            continue
        log[title] = r
    if len(log) != len(log_rows):
        print(f"audit: deduplicated crawl log {len(log_rows)} rows -> {len(log)} distinct candidates", flush=True)

    def save_log() -> None:
        with LOG_CSV.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=LOG_HEADER, extrasaction="ignore")
            writer.writeheader()
            for r in log.values():
                writer.writerow(r)

    save_log()

    if repair:
        _, failed = repair_missing()
        if failed:
            return finish(1)

    retry_titles = sorted(t for t, r in log.items()
                          if (retry_skipped and r.get("decision") == "skipped")
                          or (retry_refused and r.get("decision") == "refused"))
    new_titles: list[str] = []
    if limit > 0 or all_candidates or collect_only:
        if from_cache:
            cached = json.loads(POOL_CACHE.read_text(encoding="utf-8"))
            if not cache_date_ok(cached.get("retrieved", "")):
                raise SystemExit(f"{POOL_CACHE}: cache is stale; run without --from-cache")
            pool = cached.get("titles", [])
            print(f"pool: {len(pool)} candidates loaded from {POOL_CACHE} ({cached.get('retrieved')})", flush=True)
        else:
            pool = collect()
        known = set(log) | held | set(retry_titles)
        unseen = [t for t in pool if t not in known]
        if collect_only:
            print(f"collect-only: {len(pool)} unique candidates, {len(unseen)} unseen, "
                  f"log {len(log)}, held {len(held)}", flush=True)
            return finish(0)
        new_titles = unseen if all_candidates else unseen[:limit]
        print(f"collect: {len(pool)} candidates seen; {len(unseen)} unseen; {len(new_titles)} selected",
              flush=True)
    titles = retry_titles + new_titles
    print(f"held {len(held)}; decisions {len(log)}; retrying {len(retry_titles)}; trying {len(new_titles)}",
          flush=True)
    if not titles:
        print("nothing to do", flush=True)
        return finish(0)

    today = time.strftime("%Y-%m-%d")
    new_img = not IMG_CSV.exists() or IMG_CSV.stat().st_size == 0
    new_pal = not PAL_CSV.exists() or PAL_CSV.stat().st_size == 0
    fi = IMG_CSV.open("a", encoding="utf-8", newline="")
    wi = csv.writer(fi)
    fp = PAL_CSV.open("a", encoding="utf-8", newline="")
    wp = csv.writer(fp)
    if new_img:
        wi.writerow(IMG_HEADER)
    if new_pal:
        wp.writerow(PAL_HEADER)

    pending_updates = 0

    def log_decision(title: str, decision: str, reason: str, licence: str = "",
                     sha1: str = "", local_path: str = "") -> None:
        nonlocal pending_updates
        row = {"commons_title": title, "decision": decision, "reason": reason,
               "licence": licence, "sha1": sha1, "local_path": local_path, "retrieved": today}
        is_new = title not in log
        log[title] = row
        if is_new:
            with LOG_CSV.open("a", encoding="utf-8", newline="") as fh:
                csv.DictWriter(fh, fieldnames=LOG_HEADER, extrasaction="ignore").writerow(row)
            if len(log) % 100 == 0:
                save_log()
        else:
            pending_updates += 1
            if pending_updates % 100 == 0:
                save_log()

    meta = metadata(titles)
    jobs = []
    for title in titles:
        page = meta.get(title)
        if not page:
            log_decision(title, "skipped", "no imageinfo in API batch")
            continue
        if page.get("missing") is not None:
            log_decision(title, "skipped", "image page missing")
            continue
        ii = (page.get("imageinfo") or [{}])[0]
        if not ii:
            log_decision(title, "skipped", "no imageinfo")
            continue
        em = ii.get("extmetadata", {})
        lic = strip(em.get("LicenseShortName", {}).get("value", ""))
        if not free(lic):
            log_decision(title, "refused", "non-free or no licence", lic)
            continue
        url, saved = download_url(ii)
        if not url:
            log_decision(title, "skipped", "no image url", lic)
            continue
        jobs.append((title, ii, lic, url, em, saved))

    print(f"metadata: {len(jobs)} downloads queued; {len(titles) - len(jobs)} settled before download", flush=True)
    kept = 0
    processed = 0
    try:
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(download, j) for j in jobs]
            for fut in as_completed(futures):
                processed += 1
                if processed % 250 == 0:
                    print(f"download: {processed}/{len(jobs)} processed, {kept} kept", flush=True)
                (title, ii, lic, url, em, saved), blob = fut.result()
                if not blob:
                    log_decision(title, "skipped", "download failed", lic)
                    continue
                try:
                    im = Image.open(io.BytesIO(blob))
                    im.load()
                except Exception:
                    log_decision(title, "skipped", "not an image", lic)
                    continue
                sha1 = ii.get("sha1", "") or hashlib.sha1(blob).hexdigest()
                path = image_path_for(blob, ii.get("mime", ""), title)
                path_key = str(path)
                if path_key in held_paths:
                    log_decision(title, "skipped", f"duplicate image already held as {held_paths[path_key]}",
                                 lic, sha1, path_key)
                    continue
                path.write_bytes(blob)
                wi.writerow([path_key, title, sha1, im.width, im.height, ii.get("mime", ""),
                             len(blob), saved, lic,
                             strip(em.get("Artist", {}).get("value", "")),
                             strip(em.get("ImageDescription", {}).get("value", ""))[:300], today])
                fi.flush()
                for rank, c in enumerate(palette(im), 1):
                    wp.writerow([path_key, rank, c["hex"], c["share"], c["sat"], c["light"]])
                fp.flush()
                log_decision(title, "kept", saved, lic, sha1, path_key)
                kept += 1
                held.add(title)
                held_paths[path_key] = title
                if kept % 25 == 0:
                    print(f"kept {kept}/{len(jobs)} new downloads", flush=True)
    finally:
        fi.close()
        fp.close()
        save_log()

    remaining_skipped = sum(1 for r in log.values() if r.get("decision") == "skipped")
    remaining_refused = sum(1 for r in log.values() if r.get("decision") == "refused")
    images = len(read_rows(IMG_CSV))
    print(f"kept {kept}; images now {images}; decisions {len(log)} "
          f"({remaining_skipped} skipped, {remaining_refused} refused)", flush=True)
    return finish(0)


if __name__ == "__main__":
    raise SystemExit(main())
