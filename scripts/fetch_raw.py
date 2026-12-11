"""Restore and verify the raw inputs that the derived tables were built from.

The brief's MAJ-6: a clean clone could not reproduce the numbers because
`data/raw/` is gitignored and had no restore path. This script reads every
`data/derived/*.meta.json`, collects the inputs each recipe recorded, and:

* writes `data/manifests/raw-inputs.json` — one row per input, with its sha256,
  size and where it came from;
* verifies inputs that are present against the hash the recipe recorded;
* downloads inputs that are missing **and** have an http(s) URL;
* reports the rest as missing, with the exact path a reader must put back.

The gate never needs the raw data: it checks the committed derived tables by
hash. This script is how a person rebuilds them from source.

Run: python3 scripts/fetch_raw.py [--check]
  --check   verify only; do not download
"""
import argparse
import glob
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "manifests" / "raw-inputs.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify only, no downloads")
    args = ap.parse_args()

    inputs = {}
    for meta_path in glob.glob(str(ROOT / "data/derived/*.meta.json")):
        meta = json.load(open(meta_path))
        recorded = (meta.get("coverage") or {}).get("sha256") or {}
        for item in meta.get("inputs", []):
            if isinstance(item, str):
                item = {"path": item}
            path = item.get("path", "")
            if not path or path.startswith("http"):
                continue
            entry = inputs.setdefault(path, {"sources": set(), "sha256": {}, "url": item.get("url", "")})
            entry["sources"].add(meta.get("id", ""))
            name = Path(path).name
            if name in recorded:
                entry["sha256"][name] = recorded[name]

    rows = []
    missing = []
    bad = []
    for path, entry in sorted(inputs.items()):
        local = ROOT / path
        row = {
            "path": path,
            "datasets": sorted(s for s in entry["sources"] if s),
            "url": entry.get("url", ""),
            "sha256": None,
            "bytes": None,
            "status": "missing",
        }
        if local.is_dir():
            files = sorted(p for p in local.rglob("*") if p.is_file())
            row.update(
                {
                    "bytes": sum(p.stat().st_size for p in files),
                    "status": "present-directory",
                    "files": len(files),
                    "sample": [str(p.relative_to(ROOT)) for p in files[:5]],
                }
            )
            rows.append(row)
            continue
        if local.exists():
            digest = sha256(local)
            row.update({"sha256": digest, "bytes": local.stat().st_size, "status": "present"})
            expected = entry["sha256"].get(local.name)
            if expected and expected != digest:
                row["status"] = "hash_mismatch"
                bad.append((path, expected, digest))
            if not args.check and row["status"] == "hash_mismatch":
                pass
        else:
            missing.append(path)
            if entry.get("url") and not args.check:
                local.parent.mkdir(parents=True, exist_ok=True)
                try:
                    urllib.request.urlretrieve(entry["url"], local)
                    row.update({"sha256": sha256(local), "bytes": local.stat().st_size, "status": "downloaded"})
                    missing.remove(path)
                except Exception as exc:  # network is optional, not a build failure
                    row["error"] = str(exc)[:160]
        rows.append(row)

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(
        json.dumps(
            {
                "note": "Raw inputs recorded by the derived-table recipes. Rebuild with `make fetch`.",
                "count": len(rows),
                "inputs": rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"manifest: {len(rows)} input(s), {len(missing)} missing, {len(bad)} hash mismatch")
    for path in missing[:10]:
        print("  missing:", path)
    if len(missing) > 10:
        print(f"  ... and {len(missing) - 10} more")
    for path, expected, actual in bad:
        print(f"  HASH MISMATCH {path}: recipe {expected[:12]} file {actual[:12]}")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
