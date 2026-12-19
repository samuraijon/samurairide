#!/usr/bin/env python3
"""Paced parallel crawl for the kit image archive (GR-002/GR-012).

The serial crawler waits up to 25 s on each rate-limited original. This recipe
separates the two jobs: it asks the API for metadata in batches of 25, then
downloads permitted standard-size Wikimedia renders (the API rounds 900 to
960 px) with four workers and a short backoff. Every candidate still gets a
decision row, and an image is measured only after its Commons licence passes
the free-licence gate.

The decision log has one row per candidate. Re-running with --retry-skipped or
--retry-refused revisits those candidates instead of treating them as settled;
repeated failures update the existing row rather than appending duplicates.
--repair-missing re-downloads held images whose gitignored raw file is absent
and checks the bytes against the local_path hash stem before writing. After a
manifest change, run scripts/kit_manifest_records.py and
scripts/project_figures.py to refresh the records, branch counts and plan.

Run: python3 scripts/kit_fast_crawl.py --limit 120
Repair and retry: python3 scripts/kit_fast_crawl.py --repair-missing --retry-skipped --limit 0
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
API = "https://commons.wikimedia.org/w/api.php"
UA = "SamuraiRide/1.0 (cycling research; contact via project repo)"
FREE = ("cc0", "public domain", "pd", "cc by", "cc-by", "attribution", "no restrictions",
        "no known copyright restrictions")
RAW = Path("data/raw/kit-images")
IMG_CSV = Path("data/derived/kit-images.csv")
PAL_CSV = Path("data/derived/kit-palettes.csv")
LOG_CSV = Path("data/derived/kit-crawl-log.csv")
IMG_HEADER = ["local_path", "commons_title", "sha1", "width", "height", "mime", "bytes",
              "saved", "licence", "artist", "description", "retrieved"]
PAL_HEADER = ["local_path", "rank", "hex", "share", "sat", "light"]
LOG_HEADER = ["commons_title", "decision", "reason", "licence", "sha1", "local_path", "retrieved"]
RETRY = [2, 6, 12, 20, 30]
# Wikimedia production serves standard thumbnail steps only; direct original or
# non-standard thumbnail requests now return HTTP 429.
STEPS = (20, 40, 60, 120, 250, 330, 500, 960)


def strip(h: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()


def api(params: dict) -> dict:
    params = dict(params)
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(len(RETRY)):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(RETRY[attempt])
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            time.sleep(RETRY[attempt])
    return {}


def fetch(url: str) -> bytes | None:
    for attempt in range(len(RETRY)):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=35) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(RETRY[attempt])
                continue
            return None
        except Exception:
            time.sleep(RETRY[attempt])
    return None


def free(lic: str) -> bool:
    l = (lic or "").lower()
    return bool(l) and "fair use" not in l and "non-free" not in l and any(k in l for k in FREE)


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


def collect() -> list[str]:
    cats = ["Category:Cycling jerseys", "Category:Cycling team jerseys", "Category:Cycling clothing"]
    searches = ["cycling jersey", "maillot cycling team", "cycling kit", "jersey cycling",
                "cycling shirt", "cycling jersey team", "vintage cycling jersey", "bike jersey"]
    titles, seen = [], set()
    for cat in cats:
        cont = None
        while True:
            params = {"action": "query", "list": "categorymembers", "cmtitle": cat,
                      "cmlimit": "500", "cmtype": "file"}
            if cont:
                params["cmcontinue"] = cont
            d = api(params)
            for m in d.get("query", {}).get("categorymembers", []):
                if m["title"] not in seen:
                    seen.add(m["title"])
                    titles.append(m["title"])
            cont = d.get("continue", {}).get("cmcontinue")
            if not cont:
                break
    for q in searches:
        for offset in (0, 200, 400):
            d = api({"action": "query", "list": "search", "srsearch": q + " filetype:bitmap|drawing",
                     "srnamespace": "6", "srlimit": "200", "sroffset": str(offset)})
            found = d.get("query", {}).get("search", [])
            if not found:
                break
            for m in found:
                if m["title"] not in seen:
                    seen.add(m["title"])
                    titles.append(m["title"])
    return titles


def metadata(titles: list[str]) -> dict[str, dict]:
    meta: dict[str, dict] = {}
    aliases: dict[str, str] = {}
    for i in range(0, len(titles), 25):
        batch = titles[i:i + 25]
        d = api({"action": "query", "prop": "imageinfo", "titles": "|".join(batch),
                 "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
        q = d.get("query", {})
        for n in q.get("normalized", []) or []:
            aliases[n.get("from", "")] = n.get("to", "")
        for n in q.get("redirects", []) or []:
            aliases[n.get("from", "")] = n.get("to", "")
        pages = q.get("pages", {}) or {}
        for page in pages.values():
            meta[page.get("title", "")] = page
        if not pages and batch:
            # If a batch is lost, fall back to single-title queries so the
            # failure is recorded per candidate, not as a whole-batch skip.
            for title in batch:
                d1 = api({"action": "query", "prop": "imageinfo", "titles": title,
                          "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
                for page in (d1.get("query", {}).get("pages", {}) or {}).values():
                    meta[page.get("title", "")] = page
    out = {}
    for title in titles:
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
        return url, "render900"
    step = standard_step(int(ii.get("width") or 0))
    parsed = urllib.parse.urlparse(orig)
    parts = parsed.path.split("/")
    try:
        cidx = parts.index("commons")
        base = parts[:cidx + 1]
        hash1, hash2, fname = parts[cidx + 1], parts[cidx + 2], parts[cidx + 3]
    except (ValueError, IndexError):
        return orig, "original"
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
    with ThreadPoolExecutor(max_workers=4) as pool:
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
    RAW.mkdir(parents=True, exist_ok=True)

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
            return 1

    retry_titles = sorted(t for t, r in log.items()
                          if (retry_skipped and r.get("decision") == "skipped")
                          or (retry_refused and r.get("decision") == "refused"))
    new_titles: list[str] = []
    if limit > 0:
        pool = collect()
        known = set(log) | held | set(retry_titles)
        new_titles = [t for t in pool if t not in known][:limit]
        print(f"collect: {len(pool)} candidates seen; {len(new_titles)} new selected", flush=True)
    titles = retry_titles + new_titles
    print(f"held {len(held)}; decisions {len(log)}; retrying {len(retry_titles)}; trying {len(new_titles)}",
          flush=True)
    if not titles:
        print("nothing to do", flush=True)
        return 0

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

    def log_decision(title: str, decision: str, reason: str, licence: str = "",
                     sha1: str = "", local_path: str = "") -> None:
        log[title] = {"commons_title": title, "decision": decision, "reason": reason,
                      "licence": licence, "sha1": sha1, "local_path": local_path, "retrieved": today}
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
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(download, j) for j in jobs]
            for fut in as_completed(futures):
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
