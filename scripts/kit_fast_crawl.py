#!/usr/bin/env python3
"""Paced parallel crawl for the kit image archive (GR-002/GR-012).

The serial crawler waits up to 25 s on each rate-limited original. This recipe
separates the two jobs: it asks the API for metadata in batches of 50, then
downloads the 900 px renders with four workers and a short backoff. Every
candidate still gets a decision row, and an image is measured only after its
Commons licence passes the free-licence gate.

Run: python3 scripts/kit_fast_crawl.py --limit 120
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
FREE = ("cc0", "public domain", "pd", "cc by", "cc-by", "attribution")
RAW = Path("data/raw/kit-images")
IMG_CSV = Path("data/derived/kit-images.csv")
PAL_CSV = Path("data/derived/kit-palettes.csv")
LOG_CSV = Path("data/derived/kit-crawl-log.csv")


def strip(h: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()


def api(params: dict) -> dict:
    params = dict(params); params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep([2, 6, 12, 20][attempt])
                continue
            raise
    return {}


def fetch(url: str) -> bytes | None:
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep([2, 6, 12][attempt])
                continue
            return None
        except Exception:
            time.sleep(2)
    return None


def free(lic: str) -> bool:
    l = (lic or "").lower()
    return bool(l) and "fair use" not in l and "non-free" not in l and any(k in l for k in FREE)


def palette(img: Image.Image, n: int = 8, size: int = 360) -> list[dict]:
    im = img.convert("RGB"); im.thumbnail((size, size))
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


def collect(limit: int) -> list[str]:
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
                    seen.add(m["title"]); titles.append(m["title"])
            cont = d.get("continue", {}).get("cmcontinue")
            if not cont:
                break
    for q in searches:
        for offset in (0, 200):
            d = api({"action": "query", "list": "search", "srsearch": q + " filetype:bitmap|drawing",
                     "srnamespace": "6", "srlimit": "200", "sroffset": str(offset)})
            for m in d.get("query", {}).get("search", []):
                if m["title"] not in seen:
                    seen.add(m["title"]); titles.append(m["title"])
    return titles[: limit * 4]


def main() -> int:
    limit = 120
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    RAW.mkdir(parents=True, exist_ok=True)
    held = set()
    if IMG_CSV.exists():
        with IMG_CSV.open(encoding="utf-8", newline="") as fh:
            held = {(r.get("commons_title") or "").strip() for r in csv.DictReader(fh)}
    log_text = LOG_CSV.read_text(encoding="utf-8").strip() if LOG_CSV.exists() else ""
    known = {(r.get("commons_title") or "").strip() for r in csv.DictReader(io.StringIO(log_text))} if log_text else set()
    titles = [t for t in collect(limit) if t not in held and t not in known][:limit]
    print(f"held {len(held)}; decisions {len(known)}; trying {len(titles)}", flush=True)

    today = time.strftime("%Y-%m-%d")
    new_img = not IMG_CSV.exists() or IMG_CSV.stat().st_size == 0
    new_pal = not PAL_CSV.exists() or PAL_CSV.stat().st_size == 0
    new_log = not LOG_CSV.exists() or not log_text
    fi = IMG_CSV.open("a", newline=""); wi = csv.writer(fi)
    fp = PAL_CSV.open("a", newline=""); wp = csv.writer(fp)
    fl = LOG_CSV.open("a", newline=""); wl = csv.writer(fl)
    if new_img: wi.writerow(["local_path","commons_title","sha1","width","height","mime","bytes","saved","licence","artist","description","retrieved"])
    if new_pal: wp.writerow(["local_path","rank","hex","share","sat","light"])
    if new_log: wl.writerow(["commons_title","decision","reason","licence","sha1","local_path","retrieved"])

    # Metadata for all candidates in batches of 50.
    meta = {}
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        d = api({"action": "query", "prop": "imageinfo", "titles": "|".join(batch),
                 "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
        for page in (d.get("query", {}).get("pages", {}) or {}).values():
            meta[page.get("title", "")] = page

    jobs = []
    for title in titles:
        page = meta.get(title)
        if not page:
            wl.writerow([title, "skipped", "no imageinfo in API batch", "", "", "", today]); continue
        ii = (page.get("imageinfo") or [{}])[0]
        if not ii:
            wl.writerow([title, "skipped", "no imageinfo", "", "", "", today]); continue
        em = ii.get("extmetadata", {})
        lic = strip(em.get("LicenseShortName", {}).get("value", ""))
        if not free(lic):
            wl.writerow([title, "refused", "non-free or no licence", lic, "", "", today]); continue
        url = ii.get("thumburl") or ii.get("url")
        if not url:
            wl.writerow([title, "skipped", "no image url", lic, "", "", today]); continue
        jobs.append((title, ii, lic, url, em))

    def download(job):
        title, ii, lic, url, em = job
        blob = fetch(url)
        if not blob and ii.get("url") and ii.get("url") != url:
            blob = fetch(ii["url"])
        return job, blob

    kept = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(download, j) for j in jobs]
        for fut in as_completed(futures):
            (title, ii, lic, url, em), blob = fut.result()
            if not blob:
                wl.writerow([title, "skipped", "download failed", lic, "", "", today]); fl.flush(); continue
            sha1 = ii.get("sha1", "") or hashlib.sha1(blob).hexdigest()
            ext = (ii.get("mime", "").split("/")[-1] or "jpg").replace("jpeg", "jpg")
            if ii.get("mime", "").startswith("image/svg"):
                ext = "png"
            path = RAW / f"{hashlib.sha1(blob).hexdigest()[:16]}.{ext}"
            path.write_bytes(blob)
            try:
                im = Image.open(io.BytesIO(blob)); im.load()
            except Exception:
                path.unlink(missing_ok=True)
                wl.writerow([title, "skipped", "not an image", lic, "", "", today]); fl.flush(); continue
            wi.writerow([str(path), title, sha1, im.width, im.height, ii.get("mime", ""),
                         len(blob), "render900" if url == ii.get("thumburl") else "original", lic,
                         strip(em.get("Artist", {}).get("value", "")),
                         strip(em.get("ImageDescription", {}).get("value", ""))[:300], today])
            for r, c in enumerate(palette(im), 1):
                wp.writerow([str(path), r, c["hex"], c["share"], c["sat"], c["light"]])
            wl.writerow([title, "kept", "render900", lic, sha1, str(path), today])
            fi.flush(); fp.flush(); fl.flush()
            kept += 1
            print(f"kept {kept}: {title[:60]}", flush=True)

    fi.close(); fp.close(); fl.close()
    print(f"kept {kept}; images now {sum(1 for _ in IMG_CSV.open()) - 1}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
