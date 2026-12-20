#!/usr/bin/env python3
"""LEGACY pilot: do not use for new crawls or repairs.

The active crawler and repair path is `scripts/kit_fast_crawl.py`, which follows
Commons continuation tokens, uses the strict free-licence gate and standard
render sizes, and refreshes derived records. This file is kept only as the
historical 103-SVG pilot recipe.

Archive freely licensed cycling kit graphics, with full palettes.

The point of keeping the file -- not just its dominant hex -- is that a jersey has
a primary and a secondary colour, and sometimes trim. Storing the image lets a
second pass re-measure with a different palette size, colour space or crop.
Every image written here is free-licensed; non-free and fair-use files are refused,
not downloaded.

Every candidate gets a row in `data/derived/kit-crawl-log.csv`, including the ones
that were refused or failed. That is GR-012: a crawl with an unrecorded skip is a
crawl that cannot say what it missed.

Usage:
  python3 scripts/kit_archive.py --limit 40
  python3 scripts/kit_archive.py --limit 120 --category "Category:Cycling team jerseys"
  python3 scripts/kit_archive.py --plan     # candidate count only, no download
"""
import argparse, csv, hashlib, io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
UA = "SamuraiRide/1.0 (cycling research; contact via project repo)"
FREE = ("cc0", "public domain", "pd", "cc by", "cc-by", "attribution")
RAW = "data/raw/kit-images"
IMG_CSV = "data/derived/kit-images.csv"
PAL_CSV = "data/derived/kit-palettes.csv"
LOG_CSV = "data/derived/kit-crawl-log.csv"

def get(url, tries=3):
    """Return bytes, or None. 429 is expected: upload.wikimedia.org rate-limits
    original-file fetches well below what a crawl wants, and asks for Retry-After
    to be honoured rather than hammered."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                if tries <= 1:
                    return None
                wait = e.headers.get("Retry-After")
                try:
                    wait = float(wait) if wait else [3, 8, 20, 40][min(i, 3)]
                except ValueError:
                    wait = 8
                time.sleep(min(wait, 15))
                continue
            if e.code in (404, 403):
                return None
            raise
        except Exception:
            time.sleep(3)
    return None

def api(params):
    params = dict(params); params["format"] = "json"
    raw = get(API + "?" + urllib.parse.urlencode(params))
    return json.loads(raw) if raw else {}

def strip(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or "")).strip()

def collect(cats, searches, limit):
    titles, seen = [], set()
    for cat in cats:
        d = api({"action": "query", "list": "categorymembers", "cmtitle": cat,
                 "cmlimit": "500", "cmtype": "file"})
        for m in d.get("query", {}).get("categorymembers", []):
            t = m["title"]
            if t not in seen:
                seen.add(t); titles.append(t)
    for q in searches:
        d = api({"action": "query", "list": "search", "srsearch": q + " filetype:bitmap|drawing",
                 "srnamespace": "6", "srlimit": "200"})
        for m in d.get("query", {}).get("search", []):
            t = m["title"]
            if t not in seen:
                seen.add(t); titles.append(t)
    return titles[:limit]

def free(lic):
    l = (lic or "").lower()
    if not l or "fair use" in l or "non-free" in l:
        return False
    return any(k in l for k in FREE)

def palette(img, n=8, size=360):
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

def held_titles():
    if not os.path.exists(IMG_CSV):
        return set()
    with open(IMG_CSV, encoding="utf-8", newline="") as f:
        return {(r.get("commons_title") or "").strip() for r in csv.DictReader(f)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--category", action="append", default=[])
    ap.add_argument("--search", action="append", default=[])
    ap.add_argument("--colors", type=int, default=8)
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    cats = a.category or ["Category:Cycling jerseys", "Category:Cycling team jerseys",
                          "Category:Cycling clothing"]
    searches = a.search or ["cycling jersey", "maillot cycling team"]
    os.makedirs(RAW, exist_ok=True)
    held = held_titles()
    titles = collect(cats, searches, a.limit + len(held))
    fresh = [t for t in titles if t not in held]
    if a.plan:
        print(f"held {len(held)}; candidates {len(titles)}; new {len(fresh)}")
        return
    titles = fresh[: a.limit]
    print(f"held {len(held)}; candidates {len(titles)} new", file=sys.stderr)

    def empty(path):
        return not os.path.exists(path) or os.path.getsize(path) == 0

    new_img = empty(IMG_CSV)
    new_pal = empty(PAL_CSV)
    new_log = empty(LOG_CSV)
    fi = open(IMG_CSV, "a", newline=""); wi = csv.writer(fi)
    fp = open(PAL_CSV, "a", newline=""); wp = csv.writer(fp)
    fl = open(LOG_CSV, "a", newline=""); wl = csv.writer(fl)
    if new_img: wi.writerow(["local_path","commons_title","sha1","width","height","mime","bytes","saved","licence","artist","description","retrieved"])
    if new_pal: wp.writerow(["local_path","rank","hex","share","sat","light"])
    if new_log: wl.writerow(["commons_title","decision","reason","licence","sha1","local_path","retrieved"])

    kept = refused = 0
    skips = {k: 0 for k in ("free licence refused", "no image url", "download failed",
                            "not an image", "already held")}
    today = time.strftime("%Y-%m-%d")
    for i in range(0, len(titles), 20):
        batch = titles[i:i + 20]
        d = api({"action": "query", "prop": "imageinfo", "titles": "|".join(batch),
                 "iiprop": "url|size|mime|sha1|extmetadata", "iiurlwidth": "900"})
        pages = d.get("query", {}).get("pages", {})
        seen = set()
        for _, page in pages.items():
            title = page.get("title", "")
            seen.add(title)
            if title in held:
                skips["already held"] += 1
                wl.writerow([title, "skipped", "already held", "", "", "", today])
                continue
            ii = (page.get("imageinfo") or [{}])[0]
            if not ii:
                skips["no image url"] += 1
                wl.writerow([title, "skipped", "no image url", "", "", "", today])
                continue
            meta = ii.get("extmetadata", {})
            lic = strip(meta.get("LicenseShortName", {}).get("value", ""))
            if not free(lic):
                refused += 1; skips["free licence refused"] += 1
                wl.writerow([title, "refused", "non-free or no licence", lic, "", "", today])
                continue
            mime = ii.get("mime", "")
            ext = mime.split("/")[-1].replace("jpeg", "jpg")
            if mime.startswith("image/svg") or mime in ("image/tiff",):
                url, ext, saved = ii.get("thumburl"), "png", "render1400"
            elif ii.get("size", 0) > 900_000:
                url, saved = ii.get("thumburl"), "render900"
            else:
                url, saved = ii.get("url"), "original"
            if not url:
                skips["no image url"] += 1
                wl.writerow([title, "skipped", "no image url", lic, "", "", today])
                continue
            # one attempt at the original: retrying a 429 costs minutes
            blob = get(url, tries=1) if saved == "original" else get(url)
            # original refused by the rate limiter -> take the 1400px render and say so
            if not blob and saved == "original" and ii.get("thumburl"):
                blob = get(ii["thumburl"]); saved = "render1400 (original rate-limited)"
            if not blob:
                skips["download failed"] += 1
                wl.writerow([title, "skipped", "download failed", lic, "", "", today])
                continue
            name = hashlib.sha1(blob).hexdigest()[:16]
            path = os.path.join(RAW, f"{name}.{ext}")
            with open(path, "wb") as f: f.write(blob)
            try:
                im = Image.open(io.BytesIO(blob)); im.load()
            except Exception:
                os.remove(path)
                skips["not an image"] += 1
                wl.writerow([title, "skipped", "not an image", lic, "", "", today])
                continue
            wi.writerow([path, title, ii.get("sha1",""), im.width, im.height,
                         mime, len(blob), saved, lic, strip(meta.get("Artist",{}).get("value","")),
                         strip(meta.get("ImageDescription",{}).get("value",""))[:300], today])
            for r, c in enumerate(palette(im, a.colors), 1):
                wp.writerow([path, r, c["hex"], c["share"], c["sat"], c["light"]])
            wl.writerow([title, "kept", saved, lic, ii.get("sha1", ""), path, today])
            kept += 1
            fi.flush(); fp.flush(); fl.flush()
            print(f"kept {kept}: {title[:60]}", file=sys.stderr, flush=True)
            time.sleep(0.5)
        # A batch can omit a title the API normalised; log it rather than drop it.
        for title in batch:
            if title not in seen:
                skips["no image url"] += 1
                wl.writerow([title, "skipped", "no imageinfo in API batch", "", "", "", today])
    fi.close(); fp.close(); fl.close()
    print(f"kept {kept}, refused {refused} (non-free), skipped {skips} -> {IMG_CSV}, {PAL_CSV}, {LOG_CSV}")
    if refused + sum(skips.values()) == 0 and kept == 0:
        print("no candidates; nothing to do", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
